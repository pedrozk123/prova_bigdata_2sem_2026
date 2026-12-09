import argparse
import sys
from importlib import import_module
from pathlib import Path


ESTAGIOS = [
    "wordcount",
    "stream",
    "nosql",
    "rdd",
    "sql",
    "ml",
    "nlp",
    "dw",
    "viz",
    "pipeline",
    "api",
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pipeline Big Data - MercadoFacil"
    )

    parser.add_argument("estagio", choices=ESTAGIOS)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()

    if not args.input.exists():
        parser.error("O caminho de entrada nao existe.")

    if args.estagio != "api" and args.output is None:
        parser.error("O argumento --output e obrigatorio.")

    if args.estagio == "api" and args.output is not None:
        parser.error("O estagio api nao aceita --output.")

    nome_modulo = f"estagios.{args.estagio}"

    try:
        modulo = import_module(nome_modulo)
    except ModuleNotFoundError as erro:
        if erro.name != nome_modulo:
            raise

        print(
            f"Estagio ainda nao implementado: {args.estagio}",
            file=sys.stderr,
        )
        return 1

    if args.estagio == "api":
        modulo.executar(args.input, args.port)
    else:
        modulo.executar(args.input, args.output)

    return 0


if __name__ == "__main__":
    sys.exit(main())