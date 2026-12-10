# Planejamento do Projeto — MercadoFacil

## 1. Problema de negócio
A MercadoFacil é um marketplace que gera dados a partir das interações dos usuários, compras, produtos cadastrados e avaliações dos clientes.

O problema consiste em transformar esses dados brutos em informações úteis para a tomada de decisões, como identificar categorias mais lucrativas, compreender o comportamento dos consumidores e avaliar a satisfação dos clientes.

## 2. Objetivos mensuráveis
São objetivos que podemos verificar por meio de testes e resultados concretos.

Neste projeto, temos como metas:
- Implementar os 11 estágios exigidos.
- Processar um dataset em escala de 5 milhões de eventos.
- Calcular a receita por usuário e categoria.
- Classificar o sentimento das avaliações.
- Avaliar a acurácia de um modelo de Machine Learning.
- Disponibilizar os resultados por uma API REST.
- Validar a qualidade dos dados processados.

## 3. Dados e fontes

Arquivo	Informações
events.jsonl	Interações dos usuários e compras
events.parquet	Eventos em formato colunar
products.json	Catálogo de produtos
products.parquet	Catálogo em formato colunar
reviews.jsonl	Avaliações dos clientes
titles.txt	Títulos dos produtos
features.parquet	Variáveis para treinamento do modelo de ML

## 4. Ferramentas de Big Data

Ferramenta	    Explicação
Python	            Desenvolvimento dos estágios de processamento.
Docker	            Padronização do ambiente e das dependências.
Java	            Ambiente necessário para executar o Spark.
PySpark RDD	        Processamento distribuído de baixo nível.
Spark SQL	        Consultas estruturadas e agregações distribuídas.
Pandas	            Manipulação de dados tabulares.
PyArrow	            Leitura e manipulação de arquivos Parquet.
Scikit-learn	    Treinamento e avaliação de modelos de ML.
Terraform	        Criação e remoção automatizada da infraestrutura.
Amazon S3	        Armazenamento dos dados na nuvem.
AWS Glue	        Processamento ETL distribuído.
Glue Data Catalog	Catalogação das tabelas processadas.
Amazon Athena	    Consultas SQL sobre os dados armazenados no S3.
Pytest	            Testes automatizados.
Hypothesis	        Testes baseados em propriedades.

## 5. Arquitetura
![Arquitetura](download.svg)
![Arquitetura do projeto MercadoFacil](img/arquitetura.png)
As três camadas de armazenamento possuem funções diferentes:
- Raw: armazena os dados brutos, sem alterações.
- Silver: armazena os dados limpos, tipados e validados.
- Gold: armazena informações agregadas e prontas para análise.
A quarentena recebe os registros que não atendem às regras de qualidade.

## 6. Riscos

Risco	                            Forma de prevenção
Incompatibilidade de dependências	Utilizar Docker com versões fixadas.
Consumo excessivo de créditos AWS	Testar localmente antes da implantação.
Restrições do Learner Lab	        Utilizar a LabRole e verificar as permissões.
Dados inválidos	                    Aplicar validação e quarentena.
Falhas nos testes automáticos	    Conferir formatos, ordenação e precisão decimal.
Vazamento de credenciais	        Não versionar informações sensíveis.
Prazo reduzido	                    Priorizar os requisitos de maior pontuação.

## 7. Cronograma

| Etapa | Atividade |
|---|---|---|
| 1 | Planejamento e desenho da arquitetura | 
| 2 | Configuração do ambiente Docker | 
| 3 | Desenvolvimento da interface de execução | 
| 4 | Implementação dos 11 estágios | 
| 5 | Testes e correções | 
| 6 | Desenvolvimento do Terraform e Glue Job |
| 7 | Implantação na AWS e coleta de evidências |
| 8 | Finalização da documentação e entrega | 


## 8. Revisão do planejamento


Após a implementação e validação do projeto, foram identificadas as seguintes decisões e adaptações em relação ao planejamento inicial:

| Componente | Decisão final | Justificativa |
|---|---|---|
| Ambiente local | Docker com Python 3.10 e Java 17 | Garantir compatibilidade e reprodução do ambiente exigido. |
| Streaming | Processamento incremental com Python | Consumir eventos sem carregar todo o arquivo na memória. |
| NoSQL | Modelo documental JSON em memória | Evitar dependências de serviços externos. |
| Provisionamento S3 | Terraform com AWS CLI | Adotar uma alternativa compatível com as restrições do Learner Lab. |
| Qualidade dos dados | Camada adicional de quarentena | Isolar registros inválidos e preservar os indicadores financeiros. |
| Processamento AWS | Dois workers G.1X | Equilibrar capacidade de processamento e consumo de créditos. |
| API | ThreadingHTTPServer | Permitir consultas concorrentes e execução offline. |

### Resultados alcançados

- Implementação e execução dos 11 estágios do pipeline.
- Validação do ambiente Docker sem acesso à internet.
- Aprovação dos 11 testes automatizados.
- Processamento de 5 milhões de eventos no AWS Glue.
- Validação das camadas raw, silver, gold e quarentena.
- Consulta dos indicadores financeiros pelo Amazon Athena.
- Produção dos gráficos e da documentação técnica.
- Destruição dos quatro recursos gerenciados pelo Terraform.

### Limitações identificadas

O processamento de ML e NLP foi avaliado na amostra local. O ETL financeiro foi validado com o dataset completo na AWS.

A arquitetura implementada manteve a separação entre processamento local e processamento em nuvem, conforme a proposta inicial.

A infraestrutura foi encerrada após a validação e coleta das evidências, evitando consumo desnecessário de créditos.

### Considerações finais

O desenvolvimento foi realizado incrementalmente, com commits ao longo das etapas de implementação, testes, implantação e documentação.

As adaptações realizadas buscaram manter a compatibilidade com os requisitos da avaliação, respeitando as limitações técnicas do ambiente acadêmico.