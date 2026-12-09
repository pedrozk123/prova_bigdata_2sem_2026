import argparse

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F


def executar(entrada: str, saida: str) -> None:
    spark = (
        SparkSession.builder
        .appName("MercadoFacil-ETL")
        .config("spark.sql.shuffle.partitions", "8")
        .config("spark.sql.ansi.enabled", "false")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    entrada = entrada.rstrip("/")
    saida = saida.rstrip("/")

    try:
        # RAW: leitura dos arquivos originais.
        eventos_raw = spark.read.text(
            f"{entrada}/events.jsonl"
        )

        schema = """
            event_id STRING,
            user_id LONG,
            product_id LONG,
            event_type STRING,
            price DECIMAL(20,2),
            ts LONG,
            _corrupt_record STRING
        """

        eventos = eventos_raw.select(
            F.col("value").alias("registro_original"),
            F.from_json(
                "value",
                schema,
                {
                    "mode": "PERMISSIVE",
                    "columnNameOfCorruptRecord": "_corrupt_record",
                },
            ).alias("dados"),
        ).select("registro_original", "dados.*")

        produtos = (
            spark.read.parquet(f"{entrada}/products.parquet")
            .select(
                F.col("product_id").cast("long"),
                F.col("category").cast("string"),
                F.col("brand").cast("string"),
                F.col("price").cast("decimal(20,2)"),
                F.col("title").cast("string"),
            )
            .dropDuplicates(["product_id"])
        )

        # SILVER: validacao dos eventos.
        eventos = eventos.join(
            produtos.select(
                F.col("product_id").alias("produto_catalogo")
            ),
            eventos.product_id == F.col("produto_catalogo"),
            "left",
        )

        eventos = eventos.withColumn(
            "motivo",
            F.when(
                F.col("_corrupt_record").isNotNull(),
                "registro_malformado_ou_tipo_invalido",
            )
            .when(
                F.col("event_id").isNull()
                | (F.trim(F.col("event_id")) == ""),
                "event_id_invalido",
            )
            .when(
                F.col("user_id").isNull()
                | F.col("product_id").isNull()
                | F.col("ts").isNull(),
                "campo_obrigatorio_invalido",
            )
            .when(
                F.col("event_type").isNull()
                | ~F.col("event_type").isin(
                    "view", "add_to_cart", "purchase"
                ),
                "event_type_invalido",
            )
            .when(
                F.col("price").isNull()
                | (F.col("price") < 0),
                "preco_invalido",
            )
            .when(
                F.col("produto_catalogo").isNull(),
                "produto_inexistente",
            ),
        ).drop("produto_catalogo", "_corrupt_record")

        invalidos = eventos.filter(
            F.col("motivo").isNotNull()
        )

        validos = eventos.filter(
            F.col("motivo").isNull()
        )

        # Identificacao deterministica de duplicatas.
        janela = Window.partitionBy("event_id").orderBy(
            "ts", "registro_original"
        )

        validos = validos.withColumn(
            "ordem", F.row_number().over(janela)
        )

        duplicados = (
            validos.filter(F.col("ordem") > 1)
            .withColumn(
                "motivo", F.lit("event_id_duplicado")
            )
            .drop("ordem")
        )

        quarentena = invalidos.unionByName(duplicados)

        silver = (
            validos.filter(F.col("ordem") == 1)
            .drop("ordem", "motivo", "registro_original")
        )

        silver.write.mode("overwrite").parquet(
            f"{saida}/silver/events"
        )

        produtos.write.mode("overwrite").parquet(
            f"{saida}/silver/products"
        )

        quarentena.write.mode("overwrite").parquet(
            f"{saida}/quarentena/events"
        )

        # GOLD: leitura dos dados tratados.
        eventos_silver = spark.read.parquet(
            f"{saida}/silver/events"
        )

        produtos_silver = spark.read.parquet(
            f"{saida}/silver/products"
        )

        compras = eventos_silver.filter(
            F.col("event_type") == "purchase"
        )

        receita_categoria = (
            compras.join(
                produtos_silver.select(
                    "product_id", "category"
                ),
                "product_id",
                "inner",
            )
            .groupBy("category")
            .agg(F.sum("price").alias("revenue"))
        )

        receita_usuario = (
            compras.groupBy("user_id")
            .agg(F.sum("price").alias("revenue"))
        )

        receita_categoria.write.mode("overwrite").parquet(
            f"{saida}/gold/revenue_by_category"
        )

        receita_usuario.write.mode("overwrite").parquet(
            f"{saida}/gold/revenue_by_user"
        )

        print("ETL CONCLUIDO COM SUCESSO")
        print(f"Eventos RAW: {eventos_raw.count()}")
        print(f"Eventos SILVER: {eventos_silver.count()}")
        print(
            "Eventos em quarentena: "
            f"{spark.read.parquet(f'{saida}/quarentena/events').count()}"
        )

        print("GOLD - Receita por categoria:")
        receita_categoria.orderBy("category").show(
            truncate=False
        )

        print("GOLD - Receita por usuario:")
        receita_usuario.orderBy("user_id").show(
            20, truncate=False
        )

    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ETL MercadoFacil - Raw, Silver e Gold"
    )

    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)

    args, _ = parser.parse_known_args()

    executar(args.input, args.output)


if __name__ == "__main__":
    main()
