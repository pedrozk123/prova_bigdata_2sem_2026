-- Modelo dimensional da MercadoFacil
-- Dialeto SQL relacional compatível com PostgreSQL.

CREATE TABLE dim_produto (
    product_id BIGINT PRIMARY KEY,
    category VARCHAR(100) NOT NULL,
    brand VARCHAR(100),
    title VARCHAR(255),
    price DECIMAL(20, 2) CHECK (price >= 0)
);

CREATE TABLE dim_usuario (
    user_id BIGINT PRIMARY KEY
);

CREATE TABLE dim_tempo (
    data_id DATE PRIMARY KEY,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    dia INTEGER NOT NULL CHECK (dia BETWEEN 1 AND 31),
    trimestre INTEGER NOT NULL
        CHECK (trimestre BETWEEN 1 AND 4)
);

CREATE TABLE fato_eventos (
    event_id VARCHAR(100) PRIMARY KEY,
    user_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    data_id DATE NOT NULL,
    ts BIGINT NOT NULL,
    event_type VARCHAR(20) NOT NULL,
    price DECIMAL(20, 2) NOT NULL CHECK (price >= 0),
    quantidade_eventos INTEGER NOT NULL DEFAULT 1,

    FOREIGN KEY (user_id)
        REFERENCES dim_usuario(user_id),

    FOREIGN KEY (product_id)
        REFERENCES dim_produto(product_id),

    FOREIGN KEY (data_id)
        REFERENCES dim_tempo(data_id),

    CHECK (
        event_type IN ('view', 'add_to_cart', 'purchase')
    ),

    CHECK (quantidade_eventos = 1)
);

-- Pergunta de negócio:
-- Quais categorias apresentam maior receita?

SELECT
    p.category AS categoria,
    SUM(f.price) AS receita,
    COUNT(*) AS quantidade_compras,
    ROUND(AVG(f.price), 2) AS ticket_medio
FROM fato_eventos AS f
INNER JOIN dim_produto AS p
    ON f.product_id = p.product_id
WHERE f.event_type = 'purchase'
GROUP BY p.category
ORDER BY receita DESC, categoria ASC;