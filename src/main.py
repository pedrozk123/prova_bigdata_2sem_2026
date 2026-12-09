import argparse
import sys
from pathlib import Path

from estagios import wordcount, stream, nosql, rdd, sql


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

    if args.estagio == "wordcount":
        wordcount.executar(args.input, args.output)
        return 0

    if args.estagio == "stream":
        stream.executar(args.input, args.output)
        return 0

    if args.estagio == "nosql":
        nosql.executar(args.input, args.output)
        return 0

    if args.estagio == "rdd":
        rdd.executar(args.input, args.output)
        return 0

    if args.estagio == "sql":
        sql.executar(args.input, args.output)
        return 0

    print(
        f"Estagio ainda nao implementado: {args.estagio}",
        file=sys.stderr,
    )

    return 1


if __name__ == "__main__":
    sys.exit(main())