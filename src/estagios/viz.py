import csv
from decimal import Decimal
from pathlib import Path


def executar(entrada: Path, saida: Path) -> None:
    categorias = []

    with entrada.open(
        "r", encoding="utf-8", newline=""
    ) as arquivo:
        leitor = csv.DictReader(arquivo)

        for linha in leitor:
            categorias.append({
                "category": linha["category"],
                "revenue": Decimal(linha["revenue"]),
                "rank": int(linha["rank"]),
            })

    categorias.sort(key=lambda item: item["rank"])

    receita_total = sum(
        (item["revenue"] for item in categorias),
        Decimal("0"),
    )

    saida.parent.mkdir(parents=True, exist_ok=True)

    with saida.open(
        "w", encoding="utf-8", newline=""
    ) as arquivo:
        escritor = csv.writer(
            arquivo, lineterminator="\n"
        )

        escritor.writerow([
            "category",
            "revenue",
            "rank",
            "pct_share",
        ])

        for item in categorias:
            if receita_total == 0:
                percentual = Decimal("0")
            else:
                percentual = (
                    item["revenue"]
                    / receita_total
                    * 100
                )

            escritor.writerow([
                item["category"],
                f"{item['revenue']:.2f}",
                item["rank"],
                f"{percentual:.2f}",
            ])