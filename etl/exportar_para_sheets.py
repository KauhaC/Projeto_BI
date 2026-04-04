import sqlite3
import pandas as pd
import os

CAMINHO_DB  = "data/processed/dw_cartao.db"
CAMINHO_OUT = "data/sheets"

os.makedirs(CAMINHO_OUT, exist_ok=True)

conn = sqlite3.connect(CAMINHO_DB)

print("[EXPORT] Conectado ao banco:", CAMINHO_DB)

fato = pd.read_sql_query("""
    SELECT
        d.data, d.dia, d.mes, d.nome_mes, d.trimestre, d.ano, d.dia_semana,
        t.nome_titular AS titular, t.final_cartao,
        c.nome_categoria AS categoria,
        e.nome_estabelecimento AS estabelecimento,
        f.valor_brl, f.valor_usd, f.cotacao,
        f.parcela_texto AS parcela, f.num_parcela, f.total_parcelas,
        CASE WHEN f.total_parcelas = 1 OR f.total_parcelas IS NULL THEN 'A Vista' ELSE 'Parcelado' END AS tipo_compra,
        CASE WHEN f.valor_brl > 0 THEN 'Compra' ELSE 'Estorno' END AS tipo_lancamento,
        CASE WHEN f.valor_usd > 0 THEN 'Internacional' ELSE 'Nacional' END AS origem,
        f.arquivo_origem AS fatura_origem
    FROM FATO_TRANSACAO f
    JOIN DIM_DATA            d ON f.id_data            = d.id_data
    JOIN DIM_TITULAR         t ON f.id_titular         = t.id_titular
    JOIN DIM_CATEGORIA       c ON f.id_categoria       = c.id_categoria
    JOIN DIM_ESTABELECIMENTO e ON f.id_estabelecimento = e.id_estabelecimento
    ORDER BY d.data, t.nome_titular
""", conn)
fato.to_csv(f"{CAMINHO_OUT}/sheets_fato_completo.csv", index=False, encoding="utf-8-sig")
print(f"[EXPORT] sheets_fato_completo.csv  — {len(fato)} linhas")

mensal = pd.read_sql_query("""
    SELECT
        d.ano, d.mes, d.nome_mes,
        d.ano || '-' || printf('%02d', d.mes) AS ano_mes,
        t.nome_titular AS titular,
        ROUND(SUM(CASE WHEN f.valor_brl > 0 THEN f.valor_brl ELSE 0 END), 2) AS total_gasto,
        ROUND(SUM(CASE WHEN f.valor_brl < 0 THEN f.valor_brl ELSE 0 END), 2) AS total_estorno,
        COUNT(CASE WHEN f.valor_brl > 0 THEN 1 END) AS qtd_compras
    FROM FATO_TRANSACAO f
    JOIN DIM_DATA    d ON f.id_data    = d.id_data
    JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
    GROUP BY d.ano, d.mes, t.nome_titular
    ORDER BY d.ano, d.mes, t.nome_titular
""", conn)
mensal.to_csv(f"{CAMINHO_OUT}/sheets_mensal.csv", index=False, encoding="utf-8-sig")
print(f"[EXPORT] sheets_mensal.csv         — {len(mensal)} linhas")

categorias = pd.read_sql_query("""
    SELECT
        c.nome_categoria AS categoria,
        ROUND(SUM(f.valor_brl), 2) AS total_gasto,
        COUNT(*) AS qtd_transacoes,
        ROUND(AVG(f.valor_brl), 2) AS ticket_medio
    FROM FATO_TRANSACAO f
    JOIN DIM_CATEGORIA c ON f.id_categoria = c.id_categoria
    WHERE f.valor_brl > 0
    GROUP BY c.nome_categoria
    ORDER BY total_gasto DESC
""", conn)
categorias.to_csv(f"{CAMINHO_OUT}/sheets_categorias.csv", index=False, encoding="utf-8-sig")
print(f"[EXPORT] sheets_categorias.csv     — {len(categorias)} linhas")

titulares = pd.read_sql_query("""
    SELECT
        t.nome_titular AS titular, t.final_cartao AS cartao,
        ROUND(SUM(CASE WHEN f.valor_brl > 0 THEN f.valor_brl ELSE 0 END), 2) AS total_gasto,
        ROUND(SUM(CASE WHEN f.valor_brl < 0 THEN f.valor_brl ELSE 0 END), 2) AS total_estorno,
        COUNT(CASE WHEN f.valor_brl > 0 THEN 1 END) AS qtd_compras,
        ROUND(AVG(CASE WHEN f.valor_brl > 0 THEN f.valor_brl END), 2) AS ticket_medio
    FROM FATO_TRANSACAO f
    JOIN DIM_TITULAR t ON f.id_titular = t.id_titular
    GROUP BY t.nome_titular, t.final_cartao
    ORDER BY total_gasto DESC
""", conn)
titulares.to_csv(f"{CAMINHO_OUT}/sheets_titulares.csv", index=False, encoding="utf-8-sig")
print(f"[EXPORT] sheets_titulares.csv      — {len(titulares)} linhas")

conn.close()
print(f"\n[EXPORT] Arquivos em: data/sheets/")