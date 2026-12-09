# Modelo dimensional — MercadoFacil

## 1. Objetivo

O modelo dimensional tem como objetivo organizar os dados do marketplace para facilitar consultas analíticas sobre faturamento, comportamento dos consumidores e desempenho das categorias de produtos.

Foi escolhido o modelo estrela (Star Schema), composto por uma tabela fato central e três tabelas dimensionais.

## 2. Grão

O grão da tabela fato corresponde a um evento individual realizado por um usuário sobre um produto em determinado instante.

Cada registro representa uma visualização, uma adição ao carrinho ou uma compra.

A escolha desse grão permite preservar a granularidade original dos eventos e realizar agregações por usuário, produto, categoria e período.

## 3. Estrutura do modelo

```mermaid
erDiagram
    DIM_PRODUTO ||--o{ FATO_EVENTOS : produto
    DIM_USUARIO ||--o{ FATO_EVENTOS : usuario
    DIM_TEMPO ||--o{ FATO_EVENTOS : data

    DIM_PRODUTO {
        bigint product_id PK
        varchar category
        varchar brand
        varchar title
        decimal price
    }

    DIM_USUARIO {
        bigint user_id PK
    }

    DIM_TEMPO {
        date data_id PK
        int ano
        int mes
        int dia
        int trimestre
    }

    FATO_EVENTOS {
        varchar event_id PK
        bigint user_id FK
        bigint product_id FK
        date data_id FK
        bigint ts
        varchar event_type
        decimal price
        int quantidade_eventos
    }
```

## 4. Tabelas dimensionais

### dim_produto

Armazena os atributos descritivos dos produtos comercializados.

| Campo | Descrição |
|---|---|
| product_id | Chave primária do produto |
| category | Categoria |
| brand | Marca |
| title | Título do produto |
| price | Preço de referência do catálogo |

### dim_usuario

Representa os usuários do marketplace.

| Campo | Descrição |
|---|---|
| user_id | Chave primária do usuário |

A dimensão mantém apenas o identificador disponível na base original, evitando inventar atributos pessoais não fornecidos.

### dim_tempo

Permite analisar os eventos por diferentes períodos.

| Campo | Descrição |
|---|---|
| data_id | Chave primária correspondente à data |
| ano | Ano |
| mes | Mês |
| dia | Dia |
| trimestre | Trimestre |

Os atributos são derivados do timestamp dos eventos, utilizando UTC como referência.

## 5. Tabela fato

A tabela fato_eventos armazena os eventos e suas respectivas medidas.

| Campo | Descrição |
|---|---|
| event_id | Chave primária do evento |
| user_id | Chave estrangeira da dimensão usuário |
| product_id | Chave estrangeira da dimensão produto |
| data_id | Chave estrangeira da dimensão tempo |
| ts | Timestamp original |
| event_type | Tipo de evento |
| price | Valor associado ao evento |
| quantidade_eventos | Medida de contagem, igual a 1 |

## 6. Medidas

As principais medidas analíticas são:

- Quantidade de eventos: soma de quantidade_eventos.
- Quantidade de compras: contagem dos eventos purchase.
- Receita: soma de price exclusivamente para eventos purchase.
- Ticket médio: receita dividida pela quantidade de compras.
- Proporção de eventos de compra: quantidade de compras dividida pela quantidade total de eventos.

A receita deve utilizar o preço registrado no evento, e não o preço atual do catálogo.

A proporção de eventos de compra não representa necessariamente a taxa de conversão de usuários únicos.

## 7. Pergunta de negócio

Quais categorias de produtos geram maior receita para a MercadoFacil?

A consulta analítica relaciona a tabela fato com a dimensão produto, seleciona exclusivamente os eventos de compra e agrega os valores por categoria.

Na amostra local, foram obtidos os seguintes resultados:

| Categoria | Receita |
|---|---:|
| livros | R$ 885,52 |
| eletronicos | R$ 679,58 |
| moda | R$ 251,16 |

No dataset em escala, a categoria casa apresentou a maior receita, com R$ 25.766.547,13.

Esses indicadores podem apoiar decisões relacionadas a estoque, campanhas comerciais e planejamento de vendas.

## 8. Justificativa e limitações

O modelo estrela foi escolhido por simplificar consultas analíticas e reduzir a quantidade de junções em comparação com modelos dimensionais mais normalizados.

Como alternativa, poderia ser utilizado um modelo floco de neve, separando categorias e marcas em dimensões adicionais. Entretanto, essa abordagem aumentaria a complexidade das consultas.

O modelo proposto não contempla o histórico de alterações dos atributos dos produtos. Em produção, dimensões lentamente mutáveis poderiam preservar essas mudanças.

Avaliações de produtos possuem um grão diferente dos eventos de navegação e compra. Uma evolução do modelo poderia incluir uma tabela fato específica para avaliações, evitando misturar granularidades.

O DDL e a consulta analítica estão disponíveis em [modelo-dimensional.sql](modelo-dimensional.sql).

Este modelo representa uma