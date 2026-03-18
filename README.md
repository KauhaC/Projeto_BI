# Data Warehouse — Transações de Cartão de Crédito

## Estrutura

```
projeto_dw/
├── data/
│   ├── raw/               <- Coloque os arquivos Fatura_*.csv aqui
│   └── processed/         <- Banco gerado automaticamente
├── etl/
│   ├── etl_01_extract.py
│   ├── etl_02_transform.py
│   ├── etl_03_load.py
│   └── run_etl.py
├── sql/
│   ├── ddl_create_tables.sql
│   └── queries_analiticas.sql
├── docs/
│   └── modelagem.md
└── requirements.txt
```

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
python etl/run_etl.py
```

Para rodar o ETL e exibir os resultados das consultas analíticas:

```bash
python etl/run_etl.py --queries
```

O banco de dados será gerado em `data/processed/dw_cartao.db`.

## Visualização

O arquivo `data/processed/dw_cartao.db` pode ser aberto com:
- **DBeaver** (gratuito)
- **SQLiteOnline** (sqliteonline.com, sem instalação)
- **DB Browser for SQLite** (gratuito)
- **Power BI / Metabase** para dashboard (Fase 4)
