import csv
import json
from pathlib import Path


POSITIVOS = set(
    "excelente adorei recomendo otima rapida "
    "satisfeito perfeito funcionou bem gostei "
    "muito bastante super qualidade".split()
)

NEGATIVOS = set(
    "pessimo quebrou nao ruim defeito horrivel "
    "decepcionado fraco perda".split()
)


def analisar_sentimento(texto: str) -> tuple[int, str]:
    tokens = texto.split()

    positivos = sum(
        token in POSITIVOS for token in tokens
    )

    negativos = sum(
        token in NEGATIVOS for token in tokens
    )

    if positivos > negativos:
        sentimento = "pos"
    elif negativos > positivos:
        sentimento = "neg"
    else:
        sentimento = "neu"

    return len(tokens), sentimento


def executar(entrada: Path, saida: Path) -> None:
    resultado = []

    with entrada.open("r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            if not linha.strip():
                continue

            avaliacao = json.loads(linha)

            tokens, sentimento = analisar_sentimento(
                avaliacao["text"]
            )

            resultado.append((
                avaliacao["review_id"],
                tokens,
                sentimento,
            ))

    resultado.sort(key=lambda item: item[0])

    saida.parent.mkdir(parents=True, exist_ok=True)

    with saida.open(
        "w", encoding="utf-8", newline=""
    ) as arquivo:
        escritor = csv.writer(
            arquivo, lineterminator="\n"
        )

        escritor.writerow([
            "review_id",
            "tokens",
            "sentiment",
        ])

        escritor.writerows(resultado)