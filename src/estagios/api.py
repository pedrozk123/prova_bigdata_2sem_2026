import csv
import json
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


def ler_csv(caminho: Path) -> list[dict]:
    with caminho.open(
        "r", encoding="utf-8", newline=""
    ) as arquivo:
        return list(csv.DictReader(arquivo))


def formatar_decimal(valor: str) -> str:
    return f"{Decimal(valor):.2f}"


def executar(entrada: Path, porta: int = 8000) -> None:
    receitas = [
        {
            "category": linha["category"],
            "revenue": formatar_decimal(linha["revenue"]),
        }
        for linha in ler_csv(
            entrada / "revenue_by_category.csv"
        )
    ]

    receitas.sort(key=lambda item: item["category"])

    receitas_por_categoria = {
        item["category"]: item
        for item in receitas
    }

    ranking = ler_csv(
        entrada / "top_categories.csv"
    )

    top_categorias = [
        {
            "category": linha["category"],
            "revenue": formatar_decimal(linha["revenue"]),
            "rank": int(linha["rank"]),
            "pct_share": formatar_decimal(linha["pct_share"]),
        }
        for linha in ler_csv(
            entrada / "dashboard_dataset.csv"
        )
    ]

    top_categorias.sort(key=lambda item: item["rank"])

    with (entrada / "pipeline_summary.json").open(
        "r", encoding="utf-8"
    ) as arquivo:
        resumo = json.load(arquivo)

    class ConsultaHandler(BaseHTTPRequestHandler):

        def responder(self, status: int, dados: object) -> None:
            corpo = json.dumps(
                dados,
                ensure_ascii=False,
                sort_keys=True,
            ).encode("utf-8")

            self.send_response(status)

            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8",
            )

            self.send_header(
                "Content-Length",
                str(len(corpo)),
            )

            if status == 405:
                self.send_header("Allow", "GET")

            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(corpo)

        def do_GET(self) -> None:
            caminho = unquote(
                urlsplit(self.path).path
            )

            if caminho == "/health":
                self.responder(
                    200, {"status": "ok"}
                )

            elif caminho == "/receita-por-categoria":
                self.responder(200, receitas)

            elif caminho.startswith(
                "/receita-por-categoria/"
            ):
                categoria = caminho.removeprefix(
                    "/receita-por-categoria/"
                )

                resultado = receitas_por_categoria.get(
                    categoria
                )

                if resultado is None:
                    self.responder(
                        404,
                        {"erro": "Categoria nao encontrada"},
                    )
                else:
                    self.responder(200, resultado)

            elif caminho == "/top-categorias":
                self.responder(200, top_categorias)

            elif caminho == "/resumo":
                self.responder(200, resumo)

            else:
                self.responder(
                    404,
                    {"erro": "Caminho nao encontrado"},
                )

        def metodo_nao_permitido(self) -> None:
            self.responder(
                405,
                {"erro": "Metodo nao permitido"},
            )

        do_POST = metodo_nao_permitido
        do_PUT = metodo_nao_permitido
        do_DELETE = metodo_nao_permitido
        do_PATCH = metodo_nao_permitido
        do_OPTIONS = metodo_nao_permitido
        do_HEAD = metodo_nao_permitido
        do_TRACE = metodo_nao_permitido
        do_CONNECT = metodo_nao_permitido

    servidor = ThreadingHTTPServer(
        ("0.0.0.0", porta),
        ConsultaHandler,
    )

    print(
        f"API MercadoFacil disponivel na porta {porta}",
        flush=True,
    )

    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("Encerrando API.")
    finally:
        servidor.server_close()