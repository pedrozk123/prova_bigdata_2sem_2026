import json
import subprocess
import sys
import time

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


@pytest.fixture(scope="module")
def api(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("dados_api")

    arquivos = {
        "revenue_by_category.csv": (
            "category,revenue\n"
            "livros,100.00\n"
        ),
        "top_categories.csv": (
            "category,revenue,rank\n"
            "livros,100.00,1\n"
        ),
        "dashboard_dataset.csv": (
            "category,revenue,rank,pct_share\n"
            "livros,100.00,1,100.00\n"
        ),
        "pipeline_summary.json": json.dumps({
            "top_category": "livros"
        }),
    }

    for nome, conteudo in arquivos.items():
        (pasta / nome).write_text(
            conteudo, encoding="utf-8"
        )

    raiz = Path(__file__).resolve().parents[1]

    processo = subprocess.Popen([
        sys.executable,
        str(raiz / "src" / "main.py"),
        "api",
        "--input",
        str(pasta),
        "--port",
        "8765",
    ])

    endereco = "http://127.0.0.1:8765"

    try:
        limite = time.monotonic() + 30

        while time.monotonic() < limite:
            try:
                with urlopen(
                    endereco + "/health", timeout=1
                ) as resposta:
                    if resposta.status == 200:
                        break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail("API nao iniciou em 30 segundos")

        yield endereco

    finally:
        processo.terminate()

        try:
            processo.wait(timeout=5)
        except subprocess.TimeoutExpired:
            processo.kill()
            processo.wait()


def consultar(api, caminho):
    with urlopen(api + caminho, timeout=5) as resposta:
        return json.load(resposta)


def test_health(api):
    assert consultar(api, "/health") == {
        "status": "ok"
    }


def test_receitas(api):
    assert consultar(api, "/receita-por-categoria") == [
        {"category": "livros", "revenue": "100.00"}
    ]


def test_categoria(api):
    assert consultar(
        api, "/receita-por-categoria/livros"
    ) == {
        "category": "livros",
        "revenue": "100.00",
    }


def test_ranking(api):
    assert consultar(api, "/top-categorias") == [
        {
            "category": "livros",
            "revenue": "100.00",
            "rank": 1,
            "pct_share": "100.00",
        }
    ]


def test_resumo(api):
    assert consultar(api, "/resumo") == {
        "top_category": "livros"
    }


@pytest.mark.parametrize("caminho", [
    "/inexistente",
    "/receita-por-categoria/inexistente",
])
def test_404(api, caminho):
    with pytest.raises(HTTPError) as erro:
        consultar(api, caminho)

    assert erro.value.code == 404
    assert "erro" in json.load(erro.value)


def test_405(api):
    requisicao = Request(
        api + "/health", method="POST"
    )

    with pytest.raises(HTTPError) as erro:
        urlopen(requisicao, timeout=5)

    assert erro.value.code == 405
    assert "erro" in json.load(erro.value)


def test_concorrencia(api):
    with ThreadPoolExecutor(max_workers=5) as executor:
        resultados = list(executor.map(
            lambda _: consultar(api, "/health"),
            range(20),
        ))

    assert resultados == [{"status": "ok"}] * 20