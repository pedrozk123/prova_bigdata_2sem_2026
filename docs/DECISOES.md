# Decisões técnicas — MercadoFacil

## 1. Ambiente de execução

**Problema:** garantir um ambiente reproduzível, independente das ferramentas instaladas no computador do desenvolvedor.

**Escolha:** Docker com imagem python:3.10-slim-bookworm, OpenJDK 17 headless, Bash, procps e dependências fixadas no requirements.txt.

**Alternativas consideradas:** instalação direta de Python, Java e Spark no Windows ou utilização de uma imagem Spark previamente configurada.

**Por que a escolha:** o ambiente local possuía Python 3.13 e não possuía Java configurado. O Docker permitiu atender às versões exigidas sem modificar o ambiente do sistema operacional. O PySpark 3.5.1 foi validado sem acesso à rede, e os 11 testes automatizados foram aprovados.

**Limitações e riscos:** o build inicial depende do acesso aos repositórios de pacotes. O processamento local também depende dos recursos disponibilizados ao Docker Desktop.

**O que mudaria em outro cenário:** em produção, utilizaria imagens versionadas por digest, builds automatizados e análise de vulnerabilidades.

## 2. Interface de execução

**Problema:** disponibilizar uma interface padronizada para executar individualmente os 11 estágios.

**Escolha:** script Bash run.sh, associado a uma CLI Python implementada com argparse e carregamento dinâmico dos módulos.

**Alternativas consideradas:** scripts independentes para cada estágio ou ferramentas externas de gerenciamento de comandos.

**Por que a escolha:** a interface centralizada permite validar argumentos, manter um contrato único e executar os estágios independentemente. A resolução do diretório do script permite sua utilização a partir de diferentes diretórios de trabalho.

**Limitações e riscos:** o script depende de Bash e Python. O carregamento dinâmico exige que os módulos respeitem a interface estabelecida.

**O que mudaria em outro cenário:** utilizaria empacotamento Python e ferramentas de observabilidade para uma aplicação distribuída maior.

## 3. Wordcount — MapReduce

**Problema:** contabilizar a frequência das palavras presentes nos títulos dos produtos.

**Escolha:** Spark RDD, utilizando flatMap para tokenização, map para associação de pares palavra e quantidade, reduceByKey para agregação e sortBy para ordenação.

**Alternativas consideradas:** collections.Counter em Python ou Hadoop MapReduce.

**Por que a escolha:** o Spark RDD permite representar explicitamente as etapas de mapeamento e redução, atendendo ao paradigma distribuído. Na amostra, foram processados 10 títulos e 30 ocorrências de palavras. A ordenação determinística garante consistência da saída.

**Limitações e riscos:** a inicialização do Spark apresenta sobrecarga para conjuntos pequenos. O collect utilizado ao final exige que o resultado agregado caiba na memória do driver.

**O que mudaria em outro cenário:** para vocabulários muito grandes, utilizaria escrita distribuída e estratégias de particionamento.

## 4. Stream — Processamento incremental

**Problema:** contabilizar eventos por tipo sem carregar todo o arquivo JSONL na memória.

**Escolha:** leitura incremental linha a linha, utilizando um gerador Python e collections.Counter.

**Alternativas consideradas:** Kafka com Spark Structured Streaming ou carregamento integral do arquivo com pandas.

**Por que a escolha:** o arquivo JSONL permite consumir registros individualmente. Na amostra, foram contabilizados 40 eventos view, 14 add_to_cart e 6 purchase. Em escala, o arquivo possui aproximadamente 654 MB. A abordagem mantém em memória apenas o registro atual e os contadores agregados.

**Limitações e riscos:** a implementação simula um fluxo finito de eventos e não oferece persistência de offsets, tolerância a falhas distribuída ou processamento contínuo de mensagens externas.

**O que mudaria em outro cenário:** para ingestão contínua de eventos reais, utilizaria Kafka e Spark Structured Streaming, com checkpoints e controle de duplicidades.

## 5. NoSQL — Catálogo documental

**Problema:** representar o catálogo de produtos e consultar a quantidade de produtos por categoria.

**Escolha:** modelo documental JSON em memória, com parser, printer e agregação por categoria.

**Alternativas consideradas:** banco documental MongoDB ou banco relacional PostgreSQL.

**Por que a escolha:** os produtos já são fornecidos como documentos JSON com atributos descritivos. A amostra possui 10 produtos distribuídos entre três categorias: quatro eletrônicos, três livros e três produtos de moda. A representação documental evita dependências externas e permite validar a normalização dos campos.

Foram implementados testes de round-trip e normalização, ambos aprovados.

**Limitações e riscos:** o catálogo é carregado integralmente na memória e não possui índices persistentes ou suporte a atualizações concorrentes.

**O que mudaria em outro cenário:** utilizaria um banco documental persistente com índices para consultas frequentes e catálogos maiores.

## 6. RDD — Receita por usuário

**Problema:** calcular o faturamento associado aos usuários que realizaram compras.

**Escolha:** Spark RDD com filtragem de eventos purchase, transformação em pares usuário e receita, agregação por reduceByKey e ordenação numérica.

**Alternativas consideradas:** pandas com groupby ou Spark DataFrames.

**Por que a escolha:** a API RDD permite explicitar as transformações distribuídas. O uso de Decimal evita erros de representação monetária comuns em operações com ponto flutuante. Na amostra, foram identificados seis usuários com receita, totalizando R$ 1.816,26.

**Limitações e riscos:** a API de baixo nível oferece menos otimizações automáticas do que Spark SQL. A coleta final dos resultados pode limitar a escalabilidade.

**O que mudaria em outro cenário:** para processamento analítico de produção, avaliaria DataFrames e escrita distribuída em Parquet.

## 7. SQL — Receita por categoria

**Problema:** relacionar os eventos de compra ao catálogo de produtos e calcular o faturamento por categoria.

**Escolha:** Spark SQL sobre arquivos Parquet, utilizando junção por product_id, filtragem de compras e agregação com SUM.

**Alternativas consideradas:** junções manuais com RDD ou processamento relacional com pandas.

**Por que a escolha:** o Parquet permite leitura colunar, enquanto o Spark SQL oferece otimizações de execução para operações estruturadas. O arquivo de eventos em Parquet possui aproximadamente 88,9 MB em escala, contra 653,9 MB da versão JSONL.

A receita total da amostra foi de R$ 1.816,26, coincidindo com o resultado obtido pelo estágio RDD.

**Limitações e riscos:** junções distribuídas podem provocar shuffle e desequilíbrio entre partições. A consistência depende da integridade dos identificadores dos produtos.

**O que mudaria em outro cenário:** avaliaria broadcast join para dimensões pequenas, particionamento e monitoramento de skew.

## 8. ML — Classificação de compras

**Problema:** avaliar a capacidade de prever a classe converteu a partir das features disponíveis.

**Escolha:** DecisionTreeClassifier do scikit-learn, com divisão de 70% para treinamento e 30% para teste, random_state=42 e as features price, price_ratio e user_bucket.

**Alternativas consideradas:** regressão logística, Random Forest e DummyClassifier.

**Por que a escolha:** a árvore de decisão e sua configuração foram exigidas pelo contrato do estágio. O modelo obteve acurácia de 94,44%, contra 88,89% da linha de base baseada na classe majoritária.

A variável event_type_idx foi excluída para evitar vazamento de informação.

**Limitações e riscos:** o conjunto de teste possui apenas 18 registros e duas compras. O modelo identificou somente uma das duas compras, apresentando recall de 50%. Árvores sem limitação de profundidade podem sofrer sobreajuste.

**O que mudaria em outro cenário:** utilizaria validação cruzada, ajuste de hiperparâmetros, conjuntos maiores e métricas específicas para classes desbalanceadas.

## 9. NLP — Análise de sentimentos

**Problema:** classificar avaliações textuais como positivas, negativas ou neutras.

**Escolha:** tokenização por espaços e classificação baseada na contagem de palavras dos léxicos definidos no enunciado.

**Alternativas consideradas:** modelos supervisionados de classificação textual ou modelos de linguagem baseados em Transformers.

**Por que a escolha:** a abordagem atende ao contrato determinístico, funciona offline e não exige treinamento adicional. Na amostra, foram identificadas 10 avaliações negativas, três neutras e duas positivas.

As médias de rating foram 1,5, 3,0 e 4,0, respectivamente.

**Limitações e riscos:** a abordagem não interpreta adequadamente sarcasmo, contexto, negações e variações linguísticas. A ordenação final mantém os resultados em memória.

**O que mudaria em outro cenário:** utilizaria normalização textual, tratamento de negações e modelos treinados com avaliações reais em português.

## 10. DW — Ranking de categorias

**Problema:** identificar as cinco categorias com maior receita.

**Escolha:** leitura do CSV de receitas, ordenação decrescente por faturamento, desempate alfabético e atribuição sequencial de rank.

**Alternativas consideradas:** funções de janela SQL ou estruturas de heap para seleção top-k.

**Por que a escolha:** a cardinalidade das categorias é reduzida. A amostra apresenta três categorias e o dataset em escala apresenta cinco. A ordenação em memória possui baixo custo nesse cenário e garante o desempate determinístico.

**Limitações e riscos:** a ordenação integral pode ser ineficiente para conjuntos com milhões de categorias.

**O que mudaria em outro cenário:** utilizaria funções de ranking distribuídas ou algoritmos top-k.

## 11. Viz — Dataset de visualização

**Problema:** preparar indicadores financeiros para consumo por ferramentas de visualização.

**Escolha:** cálculo da participação percentual de cada categoria utilizando Decimal e preservação da ordenação por rank.

**Alternativas consideradas:** cálculo diretamente em ferramentas de Business Intelligence ou agregações adicionais com Spark.

**Por que a escolha:** o estágio recebe uma tabela já agregada, contendo no máximo cinco categorias. O processamento local é suficiente e permite manter o formato de saída exigido.

Na amostra, livros representou 48,76% da receita.

**Limitações e riscos:** os percentuais representam a participação dentro do conjunto recebido, não necessariamente a participação sobre todas as categorias existentes. O arredondamento pode resultar em uma soma ligeiramente diferente de 100%.

**O que mudaria em outro cenário:** disponibilizaria indicadores calculados sobre diferentes períodos e dimensões, com filtros interativos.

## 12. Pipeline integrado

**Problema:** executar os estágios em sequência e consolidar os indicadores produzidos.

**Escolha:** orquestração Python com importação direta dos módulos e utilização de diretório temporário para os arquivos intermediários.

**Alternativas consideradas:** Apache Airflow, scripts Bash encadeados ou execução de subprocessos.

**Por que a escolha:** os estágios possuem dependências bem definidas e podem ser executados localmente sem serviços adicionais. A execução integrada sobre a amostra produziu os sete campos exigidos, incluindo receita por usuário, ranking, métricas de ML e sentimentos.

**Limitações e riscos:** a execução é sequencial e não possui retomada automática a partir de etapas intermediárias após uma falha.

**O que mudaria em outro cenário:** utilizaria um orquestrador com DAGs, monitoramento, tentativas automáticas e execução paralela de estágios independentes.

## 13. API

**Problema:** disponibilizar os indicadores consolidados por meio de um serviço HTTP real.

**Escolha:** ThreadingHTTPServer e BaseHTTPRequestHandler da biblioteca padrão Python, com carregamento dos resultados na inicialização.

**Alternativas consideradas:** Flask ou FastAPI.

**Por que a escolha:** os dados consultados são agregados e possuem volume reduzido. A biblioteca padrão evita dependências adicionais, permite execução offline e oferece atendimento concorrente por threads.

Foram realizados testes de endpoints, tratamento de erros e concorrência. A suíte completa apresentou 11 testes aprovados.

**Limitações e riscos:** os dados permanecem em memória até a reinicialização do serviço. A implementação não oferece autenticação, TLS ou gerenciamento avançado de requisições. Métodos HTTP não convencionais não foram testados individualmente.

**O que mudaria em outro cenário:** utilizaria FastAPI, servidor de produção, autenticação, HTTPS e monitoramento.

## 14. Nuvem — Infraestrutura como código

**Problema:** provisionar recursos AWS de forma reproduzível e compatível com as restrições do Learner Lab.

**Escolha:** Terraform com provider AWS 5.31.0, região us-east-1 e utilização da LabRole existente.

**Alternativas consideradas:** criação manual pelo console ou AWS CloudFormation.

**Por que a escolha:** o Terraform permite validar, planejar, provisionar e remover a infraestrutura por comandos padronizados. O apply e o destroy dos quatro recursos gerenciados foram concluídos com sucesso.

**Limitações e riscos:** o ambiente utiliza credenciais temporárias e possui restrições de permissões. O estado local do Terraform precisa ser protegido.

**O que mudaria em outro cenário:** utilizaria backend remoto protegido, controle de concorrência, integração contínua e roles específicas.

## 15. Nuvem — Provisionamento do S3

**Problema:** criar um bucket privado compatível com as restrições do ambiente acadêmico.

**Escolha:** terraform_data com provisionadores local-exec, executando comandos AWS CLI pelo PowerShell.

**Alternativas consideradas:** recurso nativo aws_s3_bucket ou criação manual do bucket.

**Por que a escolha:** a alternativa permite integrar a criação e a remoção do bucket ao ciclo de vida do Terraform, contornando possíveis restrições do Learner Lab relacionadas ao provisionamento nativo.

O bloqueio de acesso público foi configurado durante a criação. O destroy confirmou a remoção dos objetos e do bucket.

**Limitações e riscos:** o Terraform não controla diretamente todas as propriedades do bucket. Alterações externas podem não ser detectadas, e a implementação depende de PowerShell e AWS CLI.

**O que mudaria em outro cenário:** utilizaria o recurso nativo aws_s3_bucket, com gerenciamento declarativo de criptografia, versionamento e políticas de ciclo de vida.

## 16. Nuvem — Arquitetura de dados

**Problema:** separar os dados originais, os registros validados e os indicadores analíticos.

**Escolha:** arquitetura raw, silver e gold no Amazon S3, com área adicional de quarentena.

**Alternativas consideradas:** armazenamento em banco relacional ou manutenção de uma única camada de arquivos.

**Por que a escolha:** a separação permite preservar os dados originais, aplicar regras de qualidade e disponibilizar tabelas agregadas para consulta.

O dataset completo ocupa aproximadamente 984 MB e contém sete arquivos. O formato Parquet reduz significativamente o armazenamento da representação dos eventos em comparação com JSONL.

**Limitações e riscos:** a manutenção de múltiplas camadas aumenta a ocupação de armazenamento. A ausência de políticas automáticas de retenção pode aumentar custos.

**O que mudaria em outro cenário:** utilizaria particionamento temporal, políticas de retenção, versionamento controlado e formatos de tabela como Apache Iceberg.

## 17. Nuvem — ETL e qualidade

**Problema:** validar os eventos, remover duplicidades e produzir indicadores financeiros confiáveis.

**Escolha:** AWS Glue 4.0 com Spark, dois workers G.1X, esquemas explícitos, validação de campos e deduplicação por event_id.

**Alternativas consideradas:** processamento em AWS Lambda, Amazon EMR ou scripts locais.

**Por que a escolha:** o Glue oferece execução gerenciada de Spark e integração com S3. O job foi validado localmente e executado com sucesso na nuvem.

O processamento de 10 mil eventos levou 76 segundos, enquanto o processamento de 5 milhões de eventos levou 142 segundos.

Em um teste local com sete registros inválidos, todos foram encaminhados à quarentena, preservando os 60 registros válidos.

**Limitações e riscos:** a deduplicação pode exigir shuffle. O processamento utiliza sobrescrita integral das camadas de saída. O ambiente local utiliza Spark 3.5.1, enquanto o Glue 4.0 utiliza Spark 3.3.

O ETL financeiro processa eventos e produtos. Reviews e features são utilizados nos estágios locais e permanecem na camada raw da nuvem.

**O que mudaria em outro cenário:** adotaria processamento incremental, particionamento, monitoramento de qualidade e validação de compatibilidade entre versões.

## 18. Nuvem — Catálogo e consultas

**Problema:** disponibilizar os indicadores armazenados no S3 para consultas analíticas.

**Escolha:** AWS Glue Data Catalog, crawler da camada gold e Amazon Athena.

**Alternativas consideradas:** criação manual de tabelas externas ou utilização de um Data Warehouse dedicado.

**Por que a escolha:** o crawler permite descobrir os esquemas das tabelas Parquet, e o Athena realiza consultas SQL sem provisionamento de servidores dedicados.

A consulta sobre o dataset em escala retornou receita total de R$ 127.579.287,65.

Na comparação física, o Parquet apresentou tempo de 429 ms e 0,42 KB escaneados. O CSV comprimido apresentou 439 ms e 0,37 KB escaneados.

**Limitações e riscos:** consultas sobre arquivos pequenos podem sofrer influência de metadados e custos fixos de execução. Uma única comparação não permite concluir superioridade geral de um formato.

**O que mudaria em outro cenário:** utilizaria tabelas particionadas, compactação de arquivos e testes repetidos com volumes representativos.

## 19. Nuvem — Segurança e custos

**Problema:** proteger os recursos e controlar o consumo de créditos do ambiente acadêmico.

**Escolha:** bucket privado, credenciais temporárias, LabRole existente, execução com capacidade limitada e destruição da infraestrutura após os testes.

**Alternativas consideradas:** infraestrutura permanente ou utilização de permissões administrativas mais amplas.

**Por que a escolha:** o ambiente acadêmico possui orçamento limitado. Os testes foram concluídos com dois workers G.1X, e os quatro recursos gerenciados foram destruídos após a coleta das evidências.

Arquivos de credenciais, estados Terraform e dados gerados em escala foram mantidos fora do versionamento.

**Limitações e riscos:** a LabRole não permite implementar uma separação completa de permissões específicas para cada serviço. Logs criados automaticamente podem permanecer fora do gerenciamento do Terraform.

**O que mudaria em outro cenário:** utilizaria roles de menor privilégio, alertas de orçamento, criptografia gerenciada, auditoria e políticas de retenção.

## 20. Visualização e modelo dimensional

**Problema:** transformar os resultados em informações interpretáveis e propor uma estrutura analítica.

**Escolha:** gráficos de barras horizontais e rosca, produzidos com Matplotlib, e proposta de modelo dimensional estrela.

**Alternativas consideradas:** dashboards interativos com ferramentas de BI e modelo dimensional floco de neve.

**Por que a escolha:** a amostra possui três categorias de produtos e três tipos de eventos. Gráficos simples permitem comparar faturamento e participação relativa sem introduzir complexidade desnecessária.

O modelo estrela preserva o grão de um evento individual e facilita agregações por produto, usuário e período.

**Limitações e riscos:** os gráficos são estáticos e representam dados sintéticos. O modelo dimensional é uma proposta conceitual e não foi implantado em um banco relacional.

**O que mudaria em outro cenário:** utilizaria dashboards interativos, filtros temporais, dimensões lentamente mutáveis e tabelas fato adicionais.