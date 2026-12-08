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