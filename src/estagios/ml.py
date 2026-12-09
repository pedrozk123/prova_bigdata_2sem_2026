import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def executar(entrada: Path, saida: Path) -> None:
    dados = pd.read_parquet(entrada)

    features = [
        "price",
        "price_ratio",
        "user_bucket",
    ]

    X = dados[features]
    y = dados["converteu"]

    X_treino, X_teste, y_treino, y_teste = (
        train_test_split(
            X,
            y,
            test_size=0.3,
            random_state=42,
            shuffle=True,
        )
    )

    modelo = DecisionTreeClassifier(random_state=42)

    modelo.fit(X_treino, y_treino)

    previsoes = modelo.predict(X_teste)

    acuracia = accuracy_score(y_teste, previsoes)

    resultado = {
        "accuracy": round(float(acuracia), 4)
    }

    saida.parent.mkdir(parents=True, exist_ok=True)

    with saida.open("w", encoding="utf-8") as arquivo:
        json.dump(
            resultado,
            arquivo,
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
        arquivo.write("\n")