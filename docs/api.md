# API de consulta — MercadoFacil

## 1. Objetivo

A API disponibiliza os indicadores produzidos pelo pipeline de Big Data por meio de um serviço HTTP local.

Foi implementada em Python utilizando ThreadingHTTPServer e BaseHTTPRequestHandler, disponíveis na biblioteca padrão da linguagem.

A utilização de threads permite atender requisições concorrentes sem adicionar dependências externas.

## 2. Arquitetura

A API funciona como camada de consumo dos dados processados.

Ela realiza a leitura dos seguintes arquivos durante a inicialização:

- revenue_by_category.csv
- top_categories.csv
- dashboard_dataset.csv
- pipeline_summary.json

O serviço opera exclusivamente em modo de consulta, sem modificar os arquivos de entrada.

Não depende de serviços AWS, bancos de dados externos ou conexão com a internet.

## 3. Inicialização

A interface de execução é:

```bash
./run.sh api --input <diretorio> --port 8000
```

A porta padrão é 8000.

O servidor escuta no endereço 0.0.0.0 dentro do ambiente de execução.

### Execução com Docker

A partir da raiz do projeto, no PowerShell:

```powershell
docker build -t mercadofacil-bigdata .

docker run --rm --name mercadofacil-api -p 127.0.0.1:8000:8000 -v "${PWD}/resultados:/resultados:ro" mercadofacil-bigdata ./run.sh api --input /resultados --port 8000
```

O diretório resultados deve conter os arquivos produzidos pelos estágios anteriores.

O volume é montado em modo somente leitura, evitando alterações nos arquivos.

A publicação da porta no endereço 127.0.0.1 restringe o acesso ao computador local.

## 4. Contrato HTTP

| Método | Endpoint | Descrição |
|---|---|---|
| GET | /health | Verificação de disponibilidade |
| GET | /receita-por-categoria | Receita de todas as categorias |
| GET | /receita-por-categoria/{categoria} | Receita de uma categoria |
| GET | /top-categorias | Ranking e participação percentual |
| GET | /resumo | Indicadores consolidados do pipeline |

As respostas utilizam JSON em UTF-8, com chaves ordenadas.

Os valores monetários e percentuais dos endpoints financeiros são representados como strings com duas casas decimais.

## 5. Exemplos de utilização

Os comandos abaixo devem ser executados em outro terminal, enquanto o servidor permanece ativo.

### GET /health

Verifica se o serviço está disponível.

```powershell
curl.exe -i http://localhost:8000/health
```

Status: 200 OK.

```json
{"status": "ok"}
```

### GET /receita-por-categoria

Retorna as categorias em ordem alfabética.

```powershell
curl.exe -i http://localhost:8000/receita-por-categoria
```

Status: 200 OK.

```json
[
  {"category": "eletronicos", "revenue": "679.58"},
  {"category": "livros", "revenue": "885.52"},
  {"category": "moda", "revenue": "251.16"}
]
```

### GET /receita-por-categoria/{categoria}

Retorna a receita de uma categoria específica.

```powershell
curl.exe -i http://localhost:8000/receita-por-categoria/livros
```

Status: 200 OK.

```json
{"category": "livros", "revenue": "885.52"}
```

### GET /top-categorias

Retorna as categorias ordenadas por rank.

```powershell
curl.exe -i http://localhost:8000/top-categorias
```

Status: 200 OK.

```json
[
  {
    "category": "livros",
    "pct_share": "48