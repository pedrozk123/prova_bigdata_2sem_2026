# Regras de qualidade da camada Silver

## Objetivo

Garantir a qualidade e a integridade dos eventos utilizados nas análises de negócio do MercadoFacil.

## Regras de validação

| Regra | Critério | Motivo de rejeição |
|---|---|---|
| Estrutura | JSON malformado ou tipo incompatível | registro_malformado_ou_tipo_invalido |
| Identificador | event_id nulo ou vazio | event_id_invalido |
| Campos obrigatórios | user_id, product_id ou ts inválidos ou nulos | campo_obrigatorio_invalido |
| Domínio | Evento diferente de view, add_to_cart ou purchase | event_type_invalido |
| Preço | Valor nulo, incompatível ou negativo | preco_invalido |
| Integridade referencial | Produto ausente no catálogo | produto_inexistente |
| Unicidade | Repetição de event_id entre eventos válidos | event_id_duplicado |

## Tratamento das duplicatas

Os registros válidos são agrupados por event_id e ordenados pelo timestamp e pelo conteúdo original. O primeiro registro é mantido e os demais são enviados à quarentena.

## Quarentena

Os registros rejeitados são armazenados em Parquet, preservando o conteúdo original e o motivo da rejeição. Quando existem múltiplas irregularidades, é registrado o primeiro motivo identificado.

## Armazenamento

A camada Silver utiliza Parquet com tipos definidos explicitamente. Os valores monetários utilizam DECIMAL(20,2), evitando imprecisões comuns de ponto flutuante nas agregações financeiras.

## Limitações

A validação concentra-se nos eventos. O catálogo de produtos é utilizado como referência e recebe tipagem e deduplicação, mas não possui uma quarentena própria.

O processamento utiliza sobrescrita das saídas, sendo adequado para cargas completas. Uma solução incremental exigiria mecanismos adicionais de controle e persistência.