-- Q1: Gasto total por titular no periodo
SELECT
    t.nome_titular,
    t.final_cartao,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    ROUND(AVG(f.valor_brl), 2)  AS ticket_medio
FROM FATO_TRANSACAO f
JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
WHERE f.valor_brl > 0
GROUP BY t.nome_titular, t.final_cartao
ORDER BY total_gasto DESC;


-- Q2: Gasto mensal por titular
SELECT
    d.ano,
    d.mes,
    d.nome_mes,
    t.nome_titular,
    ROUND(SUM(f.valor_brl), 2)  AS total_mes,
    COUNT(*)                    AS qtd_transacoes
FROM FATO_TRANSACAO f
JOIN DIM_DATA    d ON f.id_data    = d.id_data
JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
WHERE f.valor_brl > 0
GROUP BY d.ano, d.mes, d.nome_mes, t.nome_titular
ORDER BY d.ano, d.mes, t.nome_titular;


-- Q3: Top 10 categorias por valor gasto
SELECT
    c.nome_categoria,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    ROUND(AVG(f.valor_brl), 2)  AS ticket_medio,
    ROUND(100.0 * SUM(f.valor_brl) /
        (SELECT SUM(valor_brl) FROM FATO_TRANSACAO WHERE valor_brl > 0), 2) AS pct_total
FROM FATO_TRANSACAO f
JOIN DIM_CATEGORIA c ON f.id_categoria = c.id_categoria
WHERE f.valor_brl > 0
GROUP BY c.nome_categoria
ORDER BY total_gasto DESC
LIMIT 10;


-- Q4: Top 15 estabelecimentos por valor gasto
SELECT
    e.nome_estabelecimento,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto
FROM FATO_TRANSACAO f
JOIN DIM_ESTABELECIMENTO e ON f.id_estabelecimento = e.id_estabelecimento
WHERE f.valor_brl > 0
GROUP BY e.nome_estabelecimento
ORDER BY total_gasto DESC
LIMIT 15;


-- Q5: Evolucao mensal do total gasto
SELECT
    d.ano,
    d.mes,
    d.nome_mes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    COUNT(*)                    AS qtd_transacoes
FROM FATO_TRANSACAO f
JOIN DIM_DATA d ON f.id_data = d.id_data
WHERE f.valor_brl > 0
GROUP BY d.ano, d.mes, d.nome_mes
ORDER BY d.ano, d.mes;


-- Q6: A vista vs parcelado
SELECT
    CASE WHEN f.total_parcelas = 1 OR f.total_parcelas IS NULL
         THEN 'A Vista' ELSE 'Parcelado' END AS tipo_compra,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    ROUND(AVG(f.valor_brl), 2)  AS ticket_medio
FROM FATO_TRANSACAO f
WHERE f.valor_brl > 0
GROUP BY tipo_compra
ORDER BY total_gasto DESC;


-- Q7: Gastos por dia da semana
SELECT
    d.dia_semana,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    ROUND(AVG(f.valor_brl), 2)  AS ticket_medio
FROM FATO_TRANSACAO f
JOIN DIM_DATA d ON f.id_data = d.id_data
WHERE f.valor_brl > 0
GROUP BY d.dia_semana
ORDER BY total_gasto DESC;


-- Q8: Estornos por titular
SELECT
    t.nome_titular,
    COUNT(*)                    AS qtd_estornos,
    ROUND(SUM(f.valor_brl), 2)  AS total_estornado
FROM FATO_TRANSACAO f
JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
WHERE f.valor_brl < 0
GROUP BY t.nome_titular
ORDER BY total_estornado;


-- Q9: Gasto por categoria e mes
SELECT
    d.ano,
    d.nome_mes,
    c.nome_categoria,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto
FROM FATO_TRANSACAO f
JOIN DIM_DATA      d ON f.id_data      = d.id_data
JOIN DIM_CATEGORIA c ON f.id_categoria = c.id_categoria
WHERE f.valor_brl > 0
GROUP BY d.ano, d.mes, d.nome_mes, c.nome_categoria
ORDER BY d.ano, d.mes, total_gasto DESC;


-- Q10: Comparativo entre titulares
SELECT
    t.nome_titular,
    t.final_cartao,
    COUNT(*)                    AS qtd_transacoes,
    ROUND(SUM(f.valor_brl), 2)  AS total_gasto,
    ROUND(AVG(f.valor_brl), 2)  AS ticket_medio,
    ROUND(MIN(f.valor_brl), 2)  AS menor_transacao,
    ROUND(MAX(f.valor_brl), 2)  AS maior_transacao,
    SUM(CASE WHEN f.valor_brl < 0 THEN 1 ELSE 0 END)           AS qtd_estornos,
    ROUND(SUM(CASE WHEN f.valor_brl < 0 THEN f.valor_brl ELSE 0 END), 2) AS total_estornos
FROM FATO_TRANSACAO f
JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
GROUP BY t.nome_titular, t.final_cartao
ORDER BY total_gasto DESC;


-- Q11: Transacoes internacionais
SELECT
    d.data,
    t.nome_titular,
    e.nome_estabelecimento,
    c.nome_categoria,
    f.valor_usd,
    f.cotacao,
    f.valor_brl
FROM FATO_TRANSACAO f
JOIN DIM_DATA            d ON f.id_data            = d.id_data
JOIN DIM_TITULAR         t ON f.id_titular         = t.id_titular
JOIN DIM_ESTABELECIMENTO e ON f.id_estabelecimento = e.id_estabelecimento
JOIN DIM_CATEGORIA       c ON f.id_categoria       = c.id_categoria
WHERE f.valor_usd IS NOT NULL AND f.valor_usd != 0
ORDER BY f.valor_brl DESC;


-- Q12: KPIs gerais
SELECT
    COUNT(*)                                                              AS total_transacoes,
    COUNT(DISTINCT f.id_titular)                                         AS total_titulares,
    COUNT(DISTINCT f.id_categoria)                                       AS categorias_distintas,
    COUNT(DISTINCT f.id_estabelecimento)                                 AS estabelecimentos_distintos,
    ROUND(SUM(CASE WHEN f.valor_brl > 0 THEN f.valor_brl ELSE 0 END), 2) AS total_gasto,
    ROUND(SUM(CASE WHEN f.valor_brl < 0 THEN f.valor_brl ELSE 0 END), 2) AS total_estornos,
    ROUND(AVG(CASE WHEN f.valor_brl > 0 THEN f.valor_brl END), 2)        AS ticket_medio,
    ROUND(MAX(f.valor_brl), 2)                                           AS maior_transacao
FROM FATO_TRANSACAO f;
