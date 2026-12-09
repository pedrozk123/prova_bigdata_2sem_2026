import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[1]
RESULTADOS = RAIZ / "resultados"
IMAGENS = RAIZ / "docs" / "img"

IMAGENS.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 12,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
})

# Gráfico 1: receita por categoria
with (RESULTADOS / "dashboard_dataset.csv").open(
    encoding="utf-8"
) as arquivo:
    dados = list(csv.DictReader(arquivo))

dados.sort(key=lambda item: int(item["rank"]))

categorias = [item["category"] for item in dados]
receitas = [float(item["revenue"]) for item in dados]

fig, ax = plt.subplots(figsize=(10, 5))

barras = ax.barh(
    categorias,
    receitas,
    color=["#2563eb", "#60a5fa", "#93c5fd"],
)

ax.invert_yaxis()
ax.set_title("Receita por categoria — MercadoFacil", pad=20)
ax.set_xlabel("Receita (R$)")
ax.set_xlim(0, max(receitas) * 1.25)
ax.grid(axis="x", alpha=0.2)
ax.set_axisbelow(True)

ax.bar_label(
    barras,
    labels=[
        f"R$ {valor:.2f}".replace(".", ",")
        for valor in receitas
    ],
    padding=5,
)

fig.tight_layout()
fig.savefig(
    IMAGENS / "grafico-receita.png",
    dpi=180,
    bbox_inches="tight",
)
plt.close(fig)

# Gráfico 2: distribuição dos eventos
with (RESULTADOS / "event_counts.csv").open(
    encoding="utf-8"
) as arquivo:
    eventos = {
        item["event_type"]: int(item["count"])
        for item in csv.DictReader(arquivo)
    }

tipos = ["view", "add_to_cart", "purchase"]
rotulos = ["Visualizações", "Adições ao carrinho", "Compras"]
quantidades = [eventos[tipo] for tipo in tipos]

fig, ax = plt.subplots(figsize=(9, 6))

ax.pie(
    quantidades,
    labels=rotulos,
    autopct="%1.1f%%",
    startangle=90,
    colors=["#2563eb", "#f59e0b", "#16a34a"],
    wedgeprops={"width": 0.42, "edgecolor": "white"},
)

ax.text(
    0, 0,
    f"{sum(quantidades)}\neventos",
    ha="center",
    va="center",
    fontsize=16,
    fontweight="bold",
)

ax.set_title("Distribuição dos eventos — MercadoFacil", pad=20)

fig.tight_layout()
fig.savefig(
    IMAGENS / "grafico-eventos.png",
    dpi=180,
    bbox_inches="tight",
)
plt.close(fig)

print("Gráficos gerados com sucesso!")