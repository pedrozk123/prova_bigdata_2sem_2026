import csv
import json
from collections import Counter
from pathlib import Path
from typing import Iterator


def fluxo_eventos(entrada: Path) -> Iterator[dict]:
    """Consome os eventos individualmente."""
    with entrada.open("r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.strip():
                yield json.loads(linha)


def executar(entrada: Path, saida: Path) -> None:
    contagem = Counter()

    # Atualiza a contagem conforme cada evento chega.
    for evento in fluxo_eventos(entrada):
        contagem[evento["event_type"]] += 1

    saida.parent.mkdir(parents=True, exist_ok=True)

    with saida.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(["event_type", "count"])
        escritor.writerows(sorted(contagem.items()))