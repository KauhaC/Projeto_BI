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
│   ├── exportar_para_sheets.py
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

### 1. Rodar o ETL completo

```bash
python etl/run_etl.py
```

O banco de dados será gerado em `data/processed/dw_cartao.db`.

### 2. Rodar o ETL e exibir as consultas analíticas

```bash
python etl/run_etl.py --queries
```

### 3. Exportar os dados para o Google Sheets

```bash
python etl/exportar_para_sheets.py
```

Os arquivos CSV serão gerados em `data/sheets/`, prontos para importar no Google Sheets.

## Dashboard — Fase 4

O dashboard interativo foi desenvolvido no **Looker Studio** com conexão direta ao Google Sheets alimentado pelo ETL.

🔗 **[Acessar Dashboard](https://lookerstudio.google.com/reporting/f26942a8-de0f-4ff7-8aa3-d03a4e10d924)**

O painel contém:
- KPIs: total gasto, total de transações e ticket médio
- Evolução mensal de gastos
- Gasto por titular
- Top categorias
- Top 10 estabelecimentos
- Gastos por dia da semana
- Proporção à vista vs parcelado
- Filtros interativos por titular, período e categoria

## Visualização do banco

O arquivo `data/processed/dw_cartao.db` pode ser aberto com:
- **DBeaver** (gratuito)
- **SQLiteOnline** (sqliteonline.com, sem instalação)
- **DB Browser for SQLite** (gratuito)