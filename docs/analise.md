# Análise dos resultados — MercadoFacil

## 1. Resultados da amostra

O pipeline integrado foi executado sobre os dados sintéticos gerados com seed 42.

| Indicador | Resultado |
|---|---:|
| Eventos | 60 |
| Visualizações | 40 |
| Adições ao carrinho | 14 |
| Compras | 6 |
| Produtos | 10 |
| Avaliações | 15 |
| Usuários com receita | 6 |
| Receita total | R$ 1.816,26 |
| Ticket médio | R$ 302,71 |

Os eventos de compra representam 10% das interações registradas. Essa proporção não deve ser confundida com a taxa de conversão de usuários únicos.

### Receita por categoria

| Categoria | Receita | Participação |
|---|---:|---:|
| livros | R$ 885,52 | 48,76% |
| eletronicos | R$ 679,58 | 37,42% |
| moda | R$ 251,16 | 13,83% |

A categoria livros apresentou o maior faturamento da amostra.

A soma dos percentuais corresponde a 100,01% devido ao arredondamento individual para duas casas decimais.

A receita total calculada pelo Spark RDD foi igual à receita calculada pelo Spark SQL, demonstrando consistência entre as agregações por usuário e categoria.

## 2. Resultados em escala

O dataset em escala contém 5 milhões de eventos, 250 mil produtos e 1,25 milhão de avaliações.

O processamento distribuído foi realizado no AWS Glue com dois workers G.1X.

| Categoria | Receita |
|---|---:|
| casa | R$ 25.766.547,13 |
| eletronicos | R$ 25.745.953,17 |
| moda | R$ 25.674.345,26 |
| livros | R$ 25.315.759,77 |
| esporte | R$ 25.076.682,32 |
| Total | R$ 127.579.287,65 |

A categoria casa apresentou a maior receita no dataset em escala.

Diferentemente da amostra, os resultados em escala apresentaram uma distribuição mais equilibrada entre as categorias.

### Desempenho do ETL

| Volume de eventos | Tempo | Resultado |
|---|---:|---|
| 10.000 | 76 segundos | SUCCEEDED |
| 5.000.000 | 142 segundos | SUCCEEDED |

O aumento de 500 vezes no número de eventos resultou em um aumento de aproximadamente 1,87 vez no tempo de execução.

Entretanto, os custos fixos de inicialização do Glue influenciam os resultados. Não é possível concluir que o comportamento observado será mantido para volumes arbitrariamente maiores.

A execução em escala validou o ETL financeiro na nuvem. Os estágios de ML e NLP foram avaliados na amostra local, não sendo possível afirmar que suas métricas permanecem iguais no dataset completo.

## 3. Avaliação do modelo de Machine Learning

Foi utilizado um DecisionTreeClassifier com random_state=42.

As variáveis utilizadas foram:

- price;
- price_ratio;
- user_bucket.

A variável alvo foi converteu.

O conjunto de dados foi dividido em 70% para treinamento e 30% para teste.

### Distribuição das classes

| Classe | Treinamento | Teste |
|---|---:|---:|
| Não compra (0) | 38 | 16 |
| Compra (1) | 4 | 2 |
| Total | 42 | 18 |

Existe um desbalanceamento significativo entre as classes, com predominância de eventos que não representam compras.

### Linha de base

Foi utilizado um DummyClassifier com a estratégia most_frequent, que prevê sempre a classe majoritária observada no treinamento.

Essa linha de base foi escolhida porque permite avaliar se o modelo apresenta desempenho superior a uma classificação trivial, especialmente diante do desbalanceamento das classes.

| Modelo | Acurácia | Acertos |
|---|---:|---:|
| DummyClassifier | 88,89% | 16 de 18 |
| DecisionTreeClassifier | 94,44% | 17 de 18 |

A árvore de decisão apresentou uma melhoria de aproximadamente 5,56 pontos percentuais sobre a linha de base.

Entretanto, essa melhoria corresponde a apenas uma previsão correta adicional.

### Matriz de confusão

| Classe real | Previsto: não compra | Previsto: compra |
|---|---:|---:|
| Não compra | 16 | 0 |
| Compra | 1 | 1 |

A partir da matriz de confusão, foram calculadas as seguintes métricas para a classe compra:

| Métrica | Resultado |
|---|---:|
| Acurácia geral | 94,44% |
| Precisão | 100% |
| Recall | 50% |
| F1-score | 66,67% |

Apesar da acurácia elevada, o modelo identificou apenas metade dos eventos de compra presentes no conjunto de teste.

A precisão de 100% deve ser interpretada com cautela, pois houve apenas uma previsão positiva.

Portanto, os resultados não são suficientes para afirmar que o modelo apresenta boa capacidade de generalização.

### Vazamento de informação

A variável event_type_idx foi excluída das features porque representa uma codificação do tipo de evento.

Como a variável alvo converteu indica se o evento corresponde a uma compra, utilizar event_type_idx permitiria ao modelo acessar diretamente uma informação relacionada à resposta esperada.

Esse problema é conhecido como data leakage, ou vazamento de informação.

Sua utilização poderia produzir métricas artificialmente elevadas, sem representar a capacidade real de prever uma compra antes que ela aconteça.

### Melhorias propostas

- Aumentar o volume de dados utilizados na avaliação.
- Utilizar validação cruzada estratificada.
- Avaliar precisão, recall, F1-score e PR-AUC.
- Ajustar a profundidade da árvore para reduzir sobreajuste.
- Comparar diferentes algoritmos de classificação.
- Avaliar estratégias de tratamento do desbalanceamento.
- Garantir que todas as features estejam disponíveis antes da ocorrência do evento que se deseja prever.
- Utilizar divisões temporais ou por usuário quando apropriado.

## 4. Análise de sentimentos

O estágio NLP utiliza uma abordagem baseada em léxico, contabilizando palavras positivas e negativas presentes nas avaliações.

### Distribuição dos sentimentos

| Sentimento | Quantidade | Participação |
|---|---:|---:|
| Negativo | 10 | 66,67% |
| Neutro | 3 | 20,00% |
| Positivo | 2 | 13,33% |

### Relação entre sentimento e rating

| Rating | Negativo | Neutro | Positivo |
|---|---:|---:|---:|
| 1 | 5 | 0 | 0 |
| 2 | 5 | 0 | 0 |
| 3 | 0 | 3 | 0 |
| 4 | 0 | 0 | 2 |
| 5 | 0 | 0 | 0 |

### Média das avaliações por sentimento

| Sentimento | Rating médio |
|---|---:|
| Negativo | 1,5 |
| Neutro | 3,0 |
| Positivo | 4,0 |

Os resultados apresentam uma relação coerente entre o sentimento calculado e as notas atribuídas aos produtos.

Todas as avaliações com notas 1 e 2 foram classificadas como negativas. As avaliações com nota 3 foram classificadas como neutras e aquelas com nota 4 foram classificadas como positivas.

Não houve avaliações com nota 5 na amostra.

Essa correspondência demonstra consistência no conjunto sintético analisado, mas não comprova a mesma qualidade de classificação em textos reais.

### Limitações da abordagem

A classificação baseada em léxico apresenta limitações importantes:

- Não interpreta adequadamente sarcasmo ou ironia.
- Não considera o contexto completo das frases.
- Pode interpretar incorretamente expressões de negação.
- Depende da cobertura das palavras presentes no dicionário.
- É sensível a variações de escrita, pontuação e flexões.
- Não considera diferentes intensidades emocionais.

Como melhoria, seria possível utilizar normalização textual, tratamento de negações, ampliação do léxico e modelos de linguagem treinados para português.

Também seria necessário avaliar o desempenho em um conjunto de avaliações reais, rotuladas por pessoas.

## 5. Qualidade dos dados

A camada silver foi validada com um teste controlado contendo sete registros inválidos adicionados à amostra original.

| Indicador | Quantidade |
|---|---:|
| Registros recebidos | 67 |
| Registros válidos | 60 |
| Registros em quarentena | 7 |

Os registros inválidos foram corretamente encaminhados para a quarentena, preservando os resultados financeiros dos registros válidos.

Essa validação demonstra a importância do tratamento de dados antes da geração de indicadores comerciais.

## 6. Evidências

![Métricas complementares de ML e NLP](img/analise-metricas.png)

As métricas foram calculadas utilizando o ambiente Docker do projeto, mantendo a configuração de treinamento definida no enunciado.

## 7. Conclusão

O projeto demonstrou a integração de técnicas de processamento incremental, computação distribuída, aprendizado de máquina, processamento de linguagem natural, armazenamento analítico e disponibilização de indicadores por API.

A implantação no AWS Academy Learner Lab demonstrou a viabilidade do processamento de milhões de eventos utilizando infraestrutura provisionada por Terraform.

Os resultados financeiros apresentaram consistência entre diferentes métodos de agregação.

As principais limitações estão relacionadas à natureza sintética dos dados, ao pequeno conjunto de teste do modelo de classificação e à simplicidade da abordagem de análise de sentimentos.

Em um ambiente de produção, seriam necessários testes adicionais de desempenho, qualidade, segurança e generalização antes da utilização dos indicadores em decisões comerciais reais.