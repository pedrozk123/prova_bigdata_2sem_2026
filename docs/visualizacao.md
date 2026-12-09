# Visualização de dados — MercadoFacil

## 1. Objetivo

A visualização dos dados transforma os resultados do pipeline em informações de fácil interpretação, apoiando decisões comerciais e a análise do comportamento dos consumidores.

Os gráficos foram gerados pelo script `scripts/gerar_graficos.py`, utilizando Matplotlib e os arquivos produzidos pelos estágios stream e viz sobre a amostra local.

## 2. Receita por categoria

**Pergunta de negócio:** quais categorias apresentam maior faturamento?

![Receita por categoria](img/grafico-receita.png)

**Leitura:** a categoria livros lidera o faturamento da amostra, com R$ 885,52, representando 48,76% da receita total.

**Justificativa:** o gráfico de barras horizontais facilita a comparação de valores absolutos entre categorias e evidencia a ordenação por faturamento.

Os resultados podem auxiliar na definição de prioridades comerciais, campanhas e planejamento de estoque.

## 3. Distribuição dos eventos

**Pergunta de negócio:** como estão distribuídas as interações dos consumidores com o marketplace?

![Distribuição dos eventos](img/grafico-eventos.png)

**Leitura:** dos 60 eventos registrados, 66,7% correspondem a visualizações, 23,3% a adições ao carrinho e 10% a compras.

**Justificativa:** o gráfico de rosca permite visualizar a participação de cada tipo de evento no total, sendo adequado neste caso por existirem apenas três categorias.

A proporção de compras não deve ser interpretada como taxa de conversão de usuários únicos, pois os eventos não representam necessariamente etapas consecutivas de uma mesma jornada.

## 4. Reprodução

A partir da raiz do projeto, com os resultados dos estágios stream e viz disponíveis na pasta resultados:

```bash
python -m pip install matplotlib
python scripts/gerar_graficos.py
```

As imagens são gravadas em `docs/img/`.

## 5. Limitações

Os gráficos utilizam a amostra sintética de 60 eventos e não representam o comportamento de consumidores reais.

Em produção, seria recomendável incluir filtros temporais, indicadores por usuário e análises de conversão por sessão.