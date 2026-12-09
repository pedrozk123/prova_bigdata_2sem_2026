# Fundamentos de Big Data — MercadoFacil

## 1. Características de Big Data

A MercadoFacil é um marketplace fictício que utiliza dados de navegação, compras, produtos e avaliações para apoiar decisões de negócio.

O projeto considera cinco características de Big Data: volume, variedade, velocidade, veracidade e valor.

### Volume

O conjunto de dados em escala apresenta:

| Base | Quantidade de registros |
|---|---:|
| Eventos | 5.000.000 |
| Produtos | 250.000 |
| Avaliações | 1.250.000 |
| Features | 5.000.000 |

Os sete arquivos gerados ocupam aproximadamente 984 MB.

O arquivo events.jsonl possui 653.947.457 bytes, enquanto sua representação em Parquet possui 88.883.519 bytes, representando uma redução de aproximadamente 86,4% no armazenamento.

Embora esse volume ainda possa ser processado em uma máquina convencional, o cenário permite avaliar técnicas distribuídas aplicáveis a volumes maiores.

### Variedade

O projeto utiliza quatro formatos de entrada:

- JSONL: eventos e avaliações.
- JSON: catálogo de produtos.
- Parquet: eventos, produtos e features.
- TXT: títulos de produtos.

Esses dados incluem identificadores, valores monetários, categorias, timestamps e textos de linguagem natural.

A variedade exige diferentes técnicas de leitura, transformação, agregação e análise.

### Velocidade

O estágio stream consome os eventos incrementalmente, sem carregar todo o arquivo na memória.

No AWS Glue, foram observados os seguintes resultados:

| Volume de eventos | Tempo de execução |
|---|---:|
| 10.000 | 76 segundos |
| 5.000.000 | 142 segundos |

A execução completa corresponde a uma taxa média aproximada de 35.211 eventos de entrada por segundo.

Essa métrica representa o processamento em lote observado, incluindo as demais operações do ETL. Não representa a taxa real de chegada de eventos ao marketplace.

Em produção, eventos de navegação e compras poderiam chegar continuamente, exigindo mecanismos de ingestão e processamento incremental.

### Veracidade

A qualidade dos dados é tratada na camada silver, que valida tipos, campos obrigatórios, preços, identificadores duplicados e tipos de eventos.

Em um teste controlado, foram acrescentados sete registros inválidos à amostra original.

| Indicador | Quantidade |
|---|---:|
| Registros recebidos | 67 |
| Registros válidos | 60 |
| Registros rejeitados | 7 |

Todos os registros inválidos inseridos foram encaminhados para a quarentena, sem alterar os resultados financeiros da amostra válida.

### Valor

Os dados processados permitem identificar categorias com maior faturamento, analisar o comportamento dos usuários e avaliar a satisfação dos consumidores.

Na amostra local, a receita total foi de R$ 1.816,26.

No dataset em escala, a receita total foi de R$ 127.579.287,65, com a categoria casa liderando o faturamento em R$ 25.766.547,13.

Esses resultados demonstram como dados brutos podem ser transformados em indicadores úteis para decisões comerciais.

Os valores são provenientes de dados sintéticos e não representam transações financeiras reais.

## 2. Estratégia de escalabilidade

A estratégia adotada combina escalabilidade horizontal, processamento distribuído e armazenamento desacoplado.

O Apache Spark permite distribuir operações de leitura, transformação e agregação entre diferentes executores.

Na nuvem, o Amazon S3 armazena os dados independentemente da capacidade computacional do AWS Glue.

A arquitetura utiliza três camadas:

- Raw: preservação dos dados originais.
- Silver: validação, padronização e armazenamento em Parquet.
- Gold: indicadores agregados para consumo analítico.

O processamento em escala foi realizado com dois workers G.1X, totalizando 2 DPUs.

Em um ambiente de produção, seria possível aumentar a quantidade de workers conforme o volume de dados e os requisitos de desempenho.

Também seriam adotados:

- Particionamento temporal dos eventos.
- Processamento incremental.
- Compactação de arquivos pequenos.
- Monitoramento de memória, shuffle e tempo de execução.
- Políticas de retenção e ciclo de vida no armazenamento.

### Trade-offs

A escalabilidade horizontal aumenta a capacidade de processamento, mas também pode aumentar os custos e a complexidade operacional.

Operações distribuídas possuem custos de comunicação, serialização e movimentação de dados entre executores.

Para volumes pequenos, uma solução local pode apresentar menor custo e complexidade.

Para volumes maiores, a distribuição permite ampliar a capacidade sem depender exclusivamente de uma única máquina.

O aumento de capacidade deve ser orientado por medições, pois dobrar a quantidade de workers não garante reduzir o tempo de processamento pela metade.

## 3. Ética e privacidade

O tratamento de dados em marketplaces deve considerar a Lei Geral de Proteção de Dados Pessoais (LGPD), Lei nº 13.709/2018.

Embora os dados deste projeto sejam sintéticos, um ambiente real poderia conter informações associadas a pessoas identificadas ou identificáveis.

### Dados que exigem cuidado

- Identificadores de usuários.
- Histórico de navegação e compras.
- Horários de interação.
- Avaliações textuais.
- Perfis comportamentais utilizados em modelos preditivos.

A combinação dessas informações pode permitir a identificação indireta de consumidores ou a inferência de características pessoais.

### Riscos éticos

- Exposição indevida de informações.
- Reidentificação de usuários.
- Uso de dados para finalidades diferentes das informadas.
- Discriminação por modelos de classificação.
- Interpretação incorreta de avaliações automatizadas.

### Medidas de proteção

Em produção, seriam adotadas as seguintes medidas:

- Definição de finalidade e base legal adequada para o tratamento.
- Minimização dos dados coletados.
- Pseudonimização dos identificadores.
- Anonimização quando tecnicamente viável.
- Criptografia em trânsito e em repouso.
- Controle de acesso baseado no menor privilégio.
- Políticas de retenção e descarte.
- Auditoria de acessos e operações.
- Avaliação de vieses nos modelos de aprendizado de máquina.
- Revisão humana de decisões automatizadas relevantes.

Essas medidas estão relacionadas aos princípios de finalidade, necessidade, segurança, prevenção e não discriminação previstos no artigo 6º da LGPD.

O artigo 46 também estabelece a adoção de medidas técnicas e administrativas para proteger os dados pessoais.

Referência: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm

## 4. HDFS

O Hadoop Distributed File System divide arquivos em blocos e distribui suas réplicas entre os nós do cluster.

Para calcular o armazenamento do arquivo events.jsonl em escala, foram considerados os seguintes parâmetros:

- Tamanho real do arquivo: 653.947.457 bytes.
- Tamanho do bloco: 128 MiB.
- Fator de replicação: 3.

### Quantidade de blocos

Considerando a convenção binária utilizada para o tamanho dos blocos:

128 × 1024 × 1024 = 134.217.728 bytes.

Quantidade de blocos:

653.947.457 / 134.217.728 = aproximadamente 4,87.

Arredondando para cima, são necessários 5 blocos lógicos.

Os quatro primeiros blocos possuem 134.217.728 bytes cada. O último possui 117.076.545 bytes.

### Replicação

Com fator de replicação igual a 3:

5 blocos × 3 = 15 réplicas de blocos.

### Espaço bruto ocupado

O HDFS não exige que o último bloco incompleto ocupe todo o tamanho máximo configurado.

Desconsiderando metadados e checksums:

653.947.457 × 3 = 1.961.842.371 bytes.

Isso corresponde a aproximadamente 1,96 GB ou 1,83 GiB de armazenamento bruto.

| Indicador | Resultado |
|---|---:|
| Blocos lógicos | 5 |
| Réplicas de blocos | 15 |
| Espaço bruto | 1.961.842.371 bytes |

O tamanho de bloco de 128 MiB favorece leituras sequenciais e reduz a quantidade de metadados necessários para arquivos grandes.

O fator de replicação 3 aumenta a disponibilidade e a tolerância a falhas, mantendo múltiplas cópias dos blocos em diferentes nós, ao custo de triplicar o armazenamento dos dados.

Neste projeto, o HDFS foi estudado conceitualmente. A infraestrutura efetivamente implantada utiliza Amazon S3 e AWS Glue.