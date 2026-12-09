import csv
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from . import wordcount, stream, nosql, rdd
from . import sql, ml, nlp, dw, viz


def ler_csv(caminho: Path) -> list[dict]:
    with caminho.open(
        "r", encoding="utf-8", newline=""
    ) as arquivo:
        return list(csv.DictReader(arquivo))


def ler_json(caminho: Path) -> dict:
    with caminho.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def executar(entrada: Path, saida: Path) -> None:
    with TemporaryDirectory() as diretorio:
        pasta = Path(diretorio)

        wordcount.executar(
            entrada / "titles.txt",
            pasta / "wordcount.csv",
        )

        stream.executar(
            entrada / "events.jsonl",
            pasta / "event_counts.csv",
        )

        nosql.executar(
            entrada / "products.json",
            pasta / "catalog_query.json",
        )

        rdd.executar(
            entrada / "events.jsonl",
            pasta / "revenue_by_user.csv",
        )

        sql.executar(
            entrada,
            pasta / "revenue_by_category.csv",
        )

        ml.executar(
            entrada / "features.parquet",
            pasta / "ml_metrics.json",
        )

        nlp.executar(
            entrada / "reviews.jsonl",
            pasta / "sentiment.csv",
        )

        dw.executar(
            pasta / "revenue_by_category.csv",
            pasta / "top_categories.csv",
        )

        viz.executar(
            pasta / "top_categories.csv",
            pasta / "dashboard_dataset.csv",
        )

        eventos = ler_csv(pasta / "event_counts.csv")

        produtos = ler_json(
            pasta / "catalog_query.json"
        )

        usuarios = ler_csv(
            pasta / "revenue_by_user.csv"
        )

        ranking = ler_csv(
            pasta / "top_categories.csv"
        )

        metricas = ler_json(
            pasta / "ml_metrics.json"
        )

        sentimentos = ler_csv(
            pasta / "sentiment.csv"
        )

        contagem_sentimentos = Counter(
            linha["sentiment"]
            for linha in sentimentos
        )

        categorias = [
            linha["category"] for linha in ranking
        ]

        resumo = {
            "event_counts": {
                linha["event_type"]: int(linha["count"])
                for linha in eventos
            },
            "products_por_categoria": produtos,
            "usuarios_com_receita": len(usuarios),
            "categorias_ranqueadas": categorias,
            "top_category": (
                categorias[0] if categorias else None
            ),
            "ml_accuracy": metricas["accuracy"],
            "sentiment_counts": {
                sentimento: contagem_sentimentos[sentimento]
                for sentimento in ("neg", "neu", "pos")
            },
        }

        saida.parent.mkdir(
            parents=True, exist_ok=True
        )

        with saida.open(
            "w", encoding="utf-8"
        ) as arquivo:
            json.dump(
                resumo,
                arquivo,
                ensure_ascii=False,
                sort_keys=True,
                indent=2,
            )
            arquivo.write("\n")