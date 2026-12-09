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
            categorias.append((
                linha["category"],
                Decimal(linha["revenue"]),
            ))

    categorias.sort(
        key=lambda item: (-item[1], item[0])
    )

    top_categorias = categorias[:5]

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
        ])

        for rank, (categoria, receita) in enumerate(
            top_categorias, start=1
        ):
            escritor.writerow([
                categoria,
                f"{receita:.2f}",
                rank,
            ])