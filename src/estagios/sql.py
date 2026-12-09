import csv
from pathlib import Path

from pyspark.sql import SparkSession


def executar(entrada: Path, saida: Path) -> None:
    spark = (
        SparkSession.builder
        .appName("MercadoFacil-SQL")
        .master("local[2]")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "4")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    try:
        eventos = spark.read.parquet(
            str(entrada / "events.parquet")
        )

        produtos = spark.read.parquet(
            str(entrada / "products.parquet")
        )

        eventos.createOrReplaceTempView("eventos")
        produtos.createOrReplaceTempView("produtos")

        resultado = spark.sql("""
            SELECT
                p.category AS category,
                SUM(
                    CAST(e.price AS DECIMAL(20, 2))
                ) AS revenue
            FROM eventos e
            INNER JOIN produtos p
                ON e.product_id = p.product_id
            WHERE e.event_type = 'purchase'
            GROUP BY p.category
            ORDER BY p.category ASC
        """)

        saida.parent.mkdir(parents=True, exist_ok=True)

        with saida.open(
            "w", encoding="utf-8", newline=""
        ) as arquivo:
            escritor = csv.writer(
                arquivo, lineterminator="\n"
            )

            escritor.writerow(["category", "revenue"])

            for linha in resultado.toLocalIterator():
                escritor.writerow([
                    linha["category"],
                    f"{linha['revenue']:.2f}",
                ])

    finally:
        spark.stop()