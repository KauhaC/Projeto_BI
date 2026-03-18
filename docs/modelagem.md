# Fase 1 — Modelagem do Data Warehouse

## 1. Contexto

Os dados são provenientes de extratos mensais de cartão de crédito, no formato CSV, cobrindo o período de março de 2025 a fevereiro de 2026. Cada arquivo representa uma fatura mensal e contém transações de um ou mais titulares. O objetivo do DW é centralizar essas informações para permitir análises de gastos por período, titular, categoria e estabelecimento.

---

## 2. Modelo Dimensional — Star Schema

```
               DIM_TITULAR
               ───────────────────
               PK id_titular
               nome_titular
               final_cartao
                      │
                      │ FK
                      ▼
DIM_DATA ────► FATO_TRANSACAO ◄──── DIM_CATEGORIA
──────────     ────────────────     ─────────────────
id_data (PK)   id_transacao (PK)    id_categoria (PK)
data           FK id_data           nome_categoria
dia            FK id_titular
mes            FK id_categoria           ▲
trimestre      FK id_estabelecimento     │ FK
ano            valor_brl         DIM_ESTABELECIMENTO
dia_semana     valor_usd         ───────────────────────
nome_mes       cotacao           id_estabelecimento (PK)
               parcela_texto     nome_estabelecimento
               num_parcela
               total_parcelas
               arquivo_origem
```

---

## 3. Dicionário de Dados

### DIM_DATA

| Coluna     | Tipo    | Descrição                                     |
|------------|---------|-----------------------------------------------|
| id_data    | INTEGER | PK no formato YYYYMMDD (ex.: 20250315)        |
| data       | TEXT    | Data ISO: YYYY-MM-DD                          |
| dia        | INTEGER | Dia do mês                                    |
| mes        | INTEGER | Número do mês                                 |
| trimestre  | INTEGER | Trimestre (1–4)                               |
| ano        | INTEGER | Ano                                           |
| dia_semana | TEXT    | Nome do dia em português                      |
| nome_mes   | TEXT    | Nome do mês em português                      |

### DIM_TITULAR

| Coluna       | Tipo    | Descrição                                       |
|--------------|---------|-------------------------------------------------|
| id_titular   | INTEGER | PK surrogate gerada automaticamente             |
| nome_titular | TEXT    | Nome do titular em maiúsculas                   |
| final_cartao | TEXT    | Últimos 4 dígitos do cartão (zero-padded)       |

### DIM_CATEGORIA

| Coluna         | Tipo    | Descrição                          |
|----------------|---------|------------------------------------|
| id_categoria   | INTEGER | PK surrogate                       |
| nome_categoria | TEXT    | Categoria MCC da transação         |

### DIM_ESTABELECIMENTO

| Coluna               | Tipo    | Descrição                         |
|----------------------|---------|-----------------------------------|
| id_estabelecimento   | INTEGER | PK surrogate                      |
| nome_estabelecimento | TEXT    | Nome do estabelecimento           |

### FATO_TRANSACAO

| Coluna             | Tipo    | Descrição                                              |
|--------------------|---------|--------------------------------------------------------|
| id_transacao       | INTEGER | PK surrogate                                           |
| id_data            | INTEGER | FK → DIM_DATA                                          |
| id_titular         | INTEGER | FK → DIM_TITULAR                                       |
| id_categoria       | INTEGER | FK → DIM_CATEGORIA                                     |
| id_estabelecimento | INTEGER | FK → DIM_ESTABELECIMENTO                               |
| valor_brl          | REAL    | Valor em R$ (negativo indica estorno)                  |
| valor_usd          | REAL    | Valor em US$ quando aplicável, senão NULL              |
| cotacao            | REAL    | Cotação do dólar utilizada, senão NULL                 |
| parcela_texto      | TEXT    | Texto original da parcela: "Única", "1/3", etc.        |
| num_parcela        | INTEGER | Número da parcela atual (1 para à vista)               |
| total_parcelas     | INTEGER | Total de parcelas (1 para à vista)                     |
| arquivo_origem     | TEXT    | Nome do CSV de origem para rastreabilidade             |

---

## 4. Decisões de Modelagem

| Decisão | Escolha adotada |
|---------|-----------------|
| Granularidade | Uma linha da fato = uma transação do CSV |
| Deduplicação | Remoção de duplicatas pela combinação data + titular + cartão + descrição + valor + parcela |
| Chave de data | Inteiro YYYYMMDD — permite ordenação e join sem dependência de tipo DATE nativo |
| Parcelamento | Atributos `num_parcela` e `total_parcelas` mantidos na fato |
| Estornos | Representados por `valor_brl` negativo na mesma tabela fato |
| Transações internacionais | Colunas `valor_usd` e `cotacao` opcionais na fato |
| Banco de dados | SQLite para portabilidade; compatível com PostgreSQL |

---

## 5. Mapeamento Fonte → Destino

| Coluna no CSV       | Destino no DW                                      |
|---------------------|----------------------------------------------------|
| Data de Compra      | DIM_DATA (data + atributos derivados)              |
| Nome no Cartão      | DIM_TITULAR.nome_titular                           |
| Final do Cartão     | DIM_TITULAR.final_cartao                           |
| Categoria           | DIM_CATEGORIA.nome_categoria                       |
| Descrição           | DIM_ESTABELECIMENTO.nome_estabelecimento           |
| Parcela             | FATO.parcela_texto, num_parcela, total_parcelas    |
| Valor (em US$)      | FATO.valor_usd                                     |
| Cotação (em R$)     | FATO.cotacao                                       |
| Valor (em R$)       | FATO.valor_brl                                     |

---

## 6. Regras de Qualidade Aplicadas no ETL

- Encoding UTF-8 com fallback para Latin-1
- Linhas com data inválida são descartadas
- `valor_brl` nulo descarta a linha; `valor_usd` e `cotacao` nulos são mantidos como NULL
- Categoria e descrição vazias ou com hífen são padronizadas como "Nao categorizado" / "Nao informado"
- "Única" e variações → num_parcela = 1, total_parcelas = 1
- Formato "x/y" → num_parcela = x, total_parcelas = y
- Carga do tipo full load: tabelas são limpas e recarregadas a cada execução
