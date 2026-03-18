import os
import pandas as pd
from sqlalchemy import create_engine, text


def obter_engine(caminho_db="data/processed/dw_cartao.db"):
    os.makedirs(os.path.dirname(caminho_db), exist_ok=True)
    return create_engine(f"sqlite:///{caminho_db}", echo=False)


def _executar_ddl(engine, caminho_ddl="sql/ddl_create_tables.sql"):
    with open(caminho_ddl, "r", encoding="utf-8") as f:
        ddl = f.read()
    statements = [s.strip() for s in ddl.split(";") if s.strip()]
    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
    print("[LOAD] Tabelas criadas/verificadas")


def _limpar_tabelas(engine):
    for tabela in ["FATO_TRANSACAO", "DIM_DATA", "DIM_TITULAR", "DIM_CATEGORIA", "DIM_ESTABELECIMENTO"]:
        with engine.begin() as conn:
            conn.execute(text(f"DELETE FROM {tabela}"))
    print("[LOAD] Tabelas limpas")


def carregar_tabelas(tabelas, engine, caminho_ddl="sql/ddl_create_tables.sql"):
    _executar_ddl(engine, caminho_ddl)
    _limpar_tabelas(engine)

    for nome in ["DIM_DATA", "DIM_TITULAR", "DIM_CATEGORIA", "DIM_ESTABELECIMENTO", "FATO_TRANSACAO"]:
        df = tabelas.get(nome)
        if df is None:
            continue
        df.to_sql(nome, con=engine, if_exists="append", index=False)
        print(f"[LOAD] {nome}: {len(df)} registro(s)")

    print("[LOAD] Carga concluida")


def validar_carga(engine):
    print("\n[VALIDACAO]")
    with engine.connect() as conn:
        for tabela in ["DIM_DATA", "DIM_TITULAR", "DIM_CATEGORIA", "DIM_ESTABELECIMENTO", "FATO_TRANSACAO"]:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {tabela}")).fetchone()[0]
            print(f"  {tabela:<30} {n:>6} registro(s)")

        total = conn.execute(text("SELECT SUM(valor_brl) FROM FATO_TRANSACAO WHERE valor_brl > 0")).fetchone()[0] or 0
        estorno = conn.execute(text("SELECT SUM(valor_brl) FROM FATO_TRANSACAO WHERE valor_brl < 0")).fetchone()[0] or 0
        print(f"\n  Total gasto:    R$ {total:>10.2f}")
        print(f"  Total estornos: R$ {estorno:>10.2f}")
        print(f"  Saldo liquido:  R$ {total + estorno:>10.2f}")
