import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from etl.etl_01_extract   import extrair_csvs
from etl.etl_02_transform import transformar, construir_dimensoes_e_fato
from etl.etl_03_load      import obter_engine, carregar_tabelas, validar_carga

DIR_RAW     = "data/raw"
CAMINHO_DB  = "data/processed/dw_cartao.db"
CAMINHO_DDL = "sql/ddl_create_tables.sql"


def run_etl():
    inicio = time.time()
    print("=" * 50)
    print("  PIPELINE ETL — DW Cartao de Credito")
    print("=" * 50)

    print("\n>>> EXTRACT")
    df_bruto = extrair_csvs(DIR_RAW)

    print("\n>>> TRANSFORM")
    df_limpo = transformar(df_bruto)
    tabelas  = construir_dimensoes_e_fato(df_limpo)

    print("\n>>> LOAD")
    engine = obter_engine(CAMINHO_DB)
    carregar_tabelas(tabelas, engine, CAMINHO_DDL)
    validar_carga(engine)

    print(f"\nConcluido em {time.time() - inicio:.1f}s")
    print(f"Banco: {os.path.abspath(CAMINHO_DB)}")
    return engine


def run_queries(engine):
    from sqlalchemy import text
    import re
    import pandas as pd

    with open("sql/queries_analiticas.sql", "r", encoding="utf-8") as f:
        conteudo = f.read()

    blocos = re.split(r"(?=-- Q\d+)", conteudo)

    with engine.connect() as conn:
        for bloco in blocos:
            if not bloco.strip():
                continue
            linhas = bloco.strip().split("\n")
            titulo = linhas[0].replace("--", "").strip()
            sql = "\n".join(l for l in linhas if not l.strip().startswith("--")).strip()
            if not sql:
                continue
            print(f"\n{'─'*50}\n  {titulo}\n{'─'*50}")
            try:
                df = pd.read_sql(text(sql), conn)
                print(df.to_string(index=False))
            except Exception as e:
                print(f"  Erro: {e}")


if __name__ == "__main__":
    engine = run_etl()
    if "--queries" in sys.argv:
        run_queries(engine)
