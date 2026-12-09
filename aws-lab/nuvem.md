# Infraestrutura em nuvem — MercadoFacil

## 1. Reprodução

A infraestrutura foi implantada no AWS Academy Learner Lab, na região us-east-1, utilizando Terraform, AWS CLI, Amazon S3, AWS Glue e Amazon Athena.

### Preparação do ambiente

Iniciar o Learner Lab, configurar as credenciais temporárias da AWS e executar os comandos abaixo a partir da raiz do projeto, no PowerShell.

```powershell
aws configure set region us-east-1
aws sts get-caller-identity
docker build -t mercadofacil-bigdata .
```

### Geração dos dados

```powershell
New-Item -ItemType Directory -Force aws-lab/data/pequeno
New-Item -ItemType Directory -Force aws-lab/data/escala

docker run --rm --network none -v "${PWD}/aws-lab/data:/dados" mercadofacil-bigdata python gerar_dados.py --modo escala --seed 42 --volume 10000 --saida /dados/pequeno

docker run --rm --network none -v "${PWD}/aws-lab/data:/dados" mercadofacil-bigdata python gerar_dados.py --modo escala --seed 42 --volume 5000000 --saida /dados/escala
```

### Provisionamento

Copiar terraform.tfvars.example para terraform.tfvars e configurar um nome de bucket disponível e o ARN da LabRole.

```powershell
terraform -chdir=aws-lab/infra init
terraform -chdir=aws-lab/infra fmt -check
terraform -chdir=aws-lab/infra validate
terraform -chdir=aws-lab/infra plan -out=tfplan
terraform -chdir=aws-lab/infra apply tfplan
```

O bucket foi provisionado por meio de terraform_data e AWS CLI, como alternativa à restrição do recurso nativo aws_s3_bucket no Learner Lab.

O bloqueio de acesso público foi configurado durante a criação. A remoção do bucket e dos objetos também foi integrada ao Terraform.

### Ingestão e processamento

```powershell
$bucket = terraform -chdir=aws-lab/infra output -raw bucket_name
$job = terraform -chdir=aws-lab/infra output -raw glue_job_name
$crawler = terraform -chdir=aws-lab/infra output -raw glue_crawler_name

aws s3 cp aws-lab/job/etl.py "s3://$bucket/scripts/etl.py"
aws s3 sync aws-lab/data/pequeno "s3://$bucket/raw/"

$runId = aws glue start-job-run --job-name $job --query JobRunId --output text

aws glue get-job-run --job-name $job --run-id $runId
```

Após confirmar o estado SUCCEEDED, repetir o processamento com o volume completo.

```powershell
aws s3 sync aws-lab/data/escala "s3://$bucket/raw/"
aws s3 ls "s3://$bucket/raw/" --recursive --summarize

$runId = aws glue start-job-run --job-name $job --query JobRunId --output text

aws glue get-job-run --job-name $job --run-id $runId
```

Aguardar o término do job antes de executar o crawler.

```powershell
aws glue start-crawler --name $crawler
aws glue get-crawler --name $crawler
```

Após a conclusão, consultar a camada gold pelo Athena, configurando o diretório athena-results/ do bucket como destino dos resultados.

```sql
SELECT category, revenue
FROM mercadofacil_catalogo.revenue_by_category
ORDER BY revenue DESC;
```

### Encerramento

```powershell
terraform -chdir=aws-lab/infra destroy
terraform -chdir=aws-lab/infra state list
aws s3 ls
```

O provisionamento e a destruição dos quatro recursos gerenciados foram concluídos com sucesso em 09/12/2026.

## 2. Custo e dimensionamento

### Configuração utilizada

- AWS Glue 4.0.
- Dois workers G.1X.
- Capacidade total de 2 DPUs.
- Capacidade nominal agregada de 8 vCPUs e 32 GB de memória.
- Região us-east-1.

A configuração foi escolhida para limitar o consumo de créditos e permitir o processamento distribuído com Spark.

### Resultados experimentais

| Volume | Tempo | Estado |
|---|---:|---|
| 10.000 eventos | 76 segundos | SUCCEEDED |
| 5.000.000 eventos | 142 segundos | SUCCEEDED |

O volume de eventos aumentou 500 vezes, enquanto o tempo aumentou aproximadamente 1,87 vez. A inicialização do ambiente e os custos fixos de execução influenciam essa comparação.

O custo teórico da execução completa foi:

2 DPUs × (142 / 3600) horas × US$ 0,44 = US$ 0,0347.

### Cenário de produção

Premissas adotadas:

- Eventos: 1 TB.
- Produtos: 1 TB.
- Reviews: 1 TB.
- Features: 1 TB.
- Armazenamento raw total: 4 TB.
- Silver: estimativa de 1 TB.
- Gold, quarentena e resultados: estimativa de 0,1 TB.
- Retenção de 30 dias, mantendo uma versão do conjunto de dados.
- Uma execução completa do ETL por mês.
- Quatro execuções mensais do crawler.
- 100 consultas mensais no Athena, escaneando 10 GB por consulta.
- Unidades decimais simplificadas: 1 TB = 1.000 GB.

O ETL implementado processa eventos e produtos. Reviews e features permanecem na camada raw e são utilizados pelos estágios locais de NLP e ML. O custo abaixo representa o pipeline de nuvem implementado, não uma implantação distribuída adicional de treinamento de ML ou NLP.

### Extrapolação do processamento

O job em escala processou aproximadamente 0,656 GB de entrada, considerando events.jsonl e products.parquet, em 142 segundos.

Uma extrapolação linear simplificada para 2.000 GB resulta em:

142 × (2.000 / 0,656) / 3600 = aproximadamente 120,3 horas com 2 DPUs.

Para produção, considera-se uma configuração hipotética de 20 DPUs, com tempo estimado de 12,03 horas, supondo ganho proporcional de paralelismo.

Essa hipótese precisa ser validada por testes de carga, pois operações de shuffle, joins, memória e leitura podem impedir escalabilidade linear. O timeout do job também precisaria ser ampliado.

### Estimativa mensal

| Componente | Preço unitário de referência | Cálculo | Custo em USD |
|---|---|---|---:|
| S3 Standard | US$ 0,023/GB-mês | 5.100 × 0,023 | 117,30 |
| S3 PUT | US$ 0,005/1.000 requisições | 100.000 / 1.000 × 0,005 | 0,50 |
| S3 GET | US$ 0,0004/1.000 requisições | 1.000.000 / 1.000 × 0,0004 | 0,40 |
| Glue ETL | US$ 0,44/DPU-hora | 20 × 12,03 × 0,44 | 105,86 |
| Glue Crawler | US$ 0,44/DPU-hora | 4 × 2 × 0,5 × 0,44 | 1,76 |
| Glue Data Catalog | Faixa gratuita inicial | Menos de 1 milhão de objetos e acessos | 0,00 |
| Athena | US$ 5/TB escaneado | 100 × 0,01 × 5 | 5,00 |
| **Total estimado** | | | **230,82** |

Os valores são estimativas teóricas em dólares. Não incluem impostos, transferência externa de dados ou custos adicionais de monitoramento e logs.

Os principais componentes são armazenamento e processamento ETL.

Para reduzir os custos, seriam utilizadas políticas de ciclo de vida no S3, processamento incremental, compactação, particionamento e seleção apenas das colunas necessárias nas consultas.

### Fontes de preços

Data de referência: 09/12/2026. Região: us-east-1.

- Amazon S3: https://aws.amazon.com/s3/pricing/
- AWS Glue: https://aws.amazon.com/glue/pricing/
- Amazon Athena: https://aws.amazon.com/athena/pricing/

Os preços do S3 são valores de referência adotados na estimativa e devem ser confirmados na tabela regional antes de uma implantação comercial.

## 3. Organização física dos dados

A tabela revenue_by_user foi comparada em dois formatos físicos: Parquet com compressão Snappy e TEXTFILE delimitado por vírgulas, comprimido em GZIP pelo Athena.

A versão alternativa foi criada por CTAS:

```sql
CREATE TABLE mercadofacil_catalogo.revenue_by_user_csv
WITH (
    format = 'TEXTFILE',
    field_delimiter = ',',
    external_location = 's3://mercadofacil-pedro-bigdata-2026/comparacao/revenue_by_user_csv/'
)
AS
SELECT user_id, revenue
FROM mercadofacil_catalogo.revenue_by_user;
```

Foram executadas consultas equivalentes de soma da receita sobre as duas tabelas.

| Métrica | Parquet | CSV comprimido |
|---|---:|---:|
| Receita total | 127579287.65 | 127579287.65 |
| Tempo | 429 ms | 439 ms |
| Dados escaneados | 0,42 KB | 0,37 KB |

O Parquet apresentou tempo aproximadamente 2,28% menor. O CSV comprimido apresentou volume escaneado aproximadamente 11,90% menor.

O resultado pode ser explicado pelo pequeno tamanho da tabela agregada, pela compressão GZIP e pela sobrecarga dos metadados do Parquet.

A diferença de tempo foi pequena e uma única execução não permite afirmar superioridade consistente de um formato.

Em tabelas maiores, o Parquet tende a oferecer vantagens por seu armazenamento colunar, compressão e possibilidade de leitura seletiva de colunas.

Ambas as consultas retornaram a mesma receita, demonstrando consistência entre as representações. Como os volumes escaneados ficaram abaixo do mínimo faturável de 10 MB por consulta do Athena, a diferença observada não implica necessariamente economia financeira nessas consultas específicas.

## 4. IAM de menor privilégio

No Learner Lab foi utilizada a LabRole disponibilizada pelo ambiente, sem criação de novas roles ou políticas IAM.

Em produção, seriam utilizadas roles distintas para processamento, catalogação, consultas e provisionamento.

### Role de processamento ETL

- s3:ListBucket, limitado aos prefixos necessários.
- s3:GetObject em raw/, scripts/ e silver/.
- s3:PutObject em silver/, gold/, quarentena/ e temp/.
- s3:DeleteObject nos prefixos de saída, para permitir sobrescrita.
- logs:CreateLogGroup, logs:CreateLogStream e logs:PutLogEvents, limitados aos logs do Glue.
- cloudwatch:PutMetricData para publicação de métricas.

### Role do crawler

- Leitura dos objetos da camada gold.
- Consulta e atualização das tabelas do catálogo específico do projeto.
- Escrita dos logs de execução.

### Role de consulta

- Leitura da camada gold.
- Leitura dos metadados do Glue Data Catalog.
- Execução de consultas no workgroup autorizado do Athena.
- Escrita e leitura dos resultados em athena-results/.

### Role de provisionamento

Permissões específicas para criação e remoção dos recursos S3 e Glue do projeto, incluindo iam:PassRole restrito às roles autorizadas.

A separação reduz a superfície de ataque e evita que serviços de consulta modifiquem dados brutos ou recursos de infraestrutura.

As credenciais devem ser temporárias, mantidas fora do repositório e substituídas periodicamente. Em produção, também seriam adotados criptografia, auditoria e políticas de retenção.