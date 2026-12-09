import json
from pathlib import Path

from src.estagios.nosql import parse, printer


def test_round_trip() -> None:
    caminho = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "amostra"
        / "products.json"
    )

    original = parse(caminho.read_text(encoding="utf-8"))

    assert parse(printer(original)) == original


def test_normalizacao() -> None:
    entrada = json.dumps([
        {
            "product_id": "2000",
            "category": "eletronicos",
            "brand": "acme",
            "price": "373.36",
            "title": "produto teste",
        }
    ])

    produto = parse(entrada)[0]

    assert isinstance(produto["product_id"], int)
    assert isinstance(produto["price"], float)

    assert list(produto.keys()) == [
        "product_id",
        "category",
        "brand",
        "price",
        "title",
    ]