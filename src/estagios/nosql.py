import json
from collections import Counter
from pathlib import Path


def parse(conteudo: str) -> list[dict]:
    produtos = json.loads(conteudo)

    return [
        {
            "product_id": int(produto["product_id"]),
            "category": produto["category"],
            "brand": produto["brand"],
            "price": float(produto["price"]),
            "title": produto["title"],
        }
        for produto in produtos
    ]


def printer(produtos: list[dict]) -> str:
    return json.dumps(
        produtos,
        ensure_ascii=False,
        indent=2,
    )


def consultar_categorias(produtos: list[dict]) -> dict:
    return dict(
        Counter(produto["category"] for produto in produtos)
    )


def executar(entrada: Path, saida: Path) -> None:
    produtos = parse(entrada.read_text(encoding="utf-8"))

    resultado = consultar_categorias(produtos)

    saida.parent.mkdir(parents=True, exist_ok=True)

    with saida.open("w", encoding="utf-8") as arquivo:
        json.dump(
            resultado,
            arquivo,
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
        arquivo.write("\n")