import csv
from operator import add
from pathlib import Path

from pyspark import SparkConf, SparkContext


def executar(entrada: Path, saida: Path) -> None:
    configuracao = (
        SparkConf()
        .setAppName("MercadoFacil-Wordcount")
        .setMaster("local[2]")
        .set("spark.ui.enabled", "false")
    )

    contexto = SparkContext.getOrCreate(configuracao)
    contexto.setLogLevel("ERROR")

    try:
        linhas = contexto.textFile(str(entrada.resolve()))

        # Map: transforma cada palavra em um par (palavra, 1).
        palavras = linhas.flatMap(lambda linha: linha.split())
        pares = palavras.map(lambda palavra: (palavra, 1))

        # Reduce: soma as ocorrencias de cada palavra.
        contagem = pares.reduceByKey(add)

        # Ordena por quantidade decrescente e palavra crescente.
        resultado = contagem.sortBy(
            lambda item: (-item[1], item[0])
        ).collect()

        saida.parent.mkdir(parents=True, exist_ok=True)

        with saida.open("w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(["word", "count"])
            escritor.writerows(resultado)

    finally:
        contexto.stop()