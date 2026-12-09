import csv
import json
from decimal import Decimal
from operator import add
from pathlib import Path

from pyspark import SparkConf, SparkContext


def executar(entrada: Path, saida: Path) -> None:
    configuracao = (
        SparkConf()
        .setAppName("MercadoFacil-RDD")
        .setMaster("local[2]")
        .set("spark.ui.enabled", "false")
    )

    contexto = SparkContext.getOrCreate(configuracao)
    contexto.setLogLevel("ERROR")

    try:
        linhas = contexto.textFile(str(entrada.resolve()))

        eventos = linhas.filter(
            lambda linha: bool(linha.strip())
        ).map(json.loads)

        compras = eventos.filter(
            lambda evento: evento["event_type"] == "purchase"
        )

        receitas = compras.map(
            lambda evento: (
                int(evento["user_id"]),
                Decimal(str(evento["price"])),
            )
        )

        resultado = (
            receitas.reduceByKey(add)
            .sortByKey()
            .collect()
        )

        saida.parent.mkdir(parents=True, exist_ok=True)

        with saida.open(
            "w", encoding="utf-8", newline=""
        ) as arquivo:
            escritor = csv.writer(
                arquivo, lineterminator="\n"
            )

            escritor.writerow(["user_id", "revenue"])

            for usuario, receita in resultado:
                escritor.writerow(
                    [usuario, f"{receita:.2f}"]
                )

    finally:
        contexto.stop()