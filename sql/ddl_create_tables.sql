CREATE TABLE IF NOT EXISTS DIM_DATA (
    id_data     INTEGER PRIMARY KEY,
    data        TEXT NOT NULL,
    dia         INTEGER NOT NULL,
    mes         INTEGER NOT NULL,
    trimestre   INTEGER NOT NULL,
    ano         INTEGER NOT NULL,
    dia_semana  TEXT NOT NULL,
    nome_mes    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS DIM_TITULAR (
    id_titular   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_titular TEXT NOT NULL,
    final_cartao TEXT NOT NULL,
    UNIQUE (nome_titular, final_cartao)
);

CREATE TABLE IF NOT EXISTS DIM_CATEGORIA (
    id_categoria   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_categoria TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS DIM_ESTABELECIMENTO (
    id_estabelecimento   INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_estabelecimento TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS FATO_TRANSACAO (
    id_transacao        INTEGER PRIMARY KEY AUTOINCREMENT,
    id_data             INTEGER NOT NULL REFERENCES DIM_DATA(id_data),
    id_titular          INTEGER NOT NULL REFERENCES DIM_TITULAR(id_titular),
    id_categoria        INTEGER NOT NULL REFERENCES DIM_CATEGORIA(id_categoria),
    id_estabelecimento  INTEGER NOT NULL REFERENCES DIM_ESTABELECIMENTO(id_estabelecimento),
    valor_brl           REAL,
    valor_usd           REAL,
    cotacao             REAL,
    parcela_texto       TEXT,
    num_parcela         INTEGER,
    total_parcelas      INTEGER,
    arquivo_origem      TEXT
);

CREATE INDEX IF NOT EXISTS idx_fato_data       ON FATO_TRANSACAO(id_data);
CREATE INDEX IF NOT EXISTS idx_fato_titular    ON FATO_TRANSACAO(id_titular);
CREATE INDEX IF NOT EXISTS idx_fato_categoria  ON FATO_TRANSACAO(id_categoria);
CREATE INDEX IF NOT EXISTS idx_fato_estabelec  ON FATO_TRANSACAO(id_estabelecimento);
CREATE INDEX IF NOT EXISTS idx_dim_data_ano_mes ON DIM_DATA(ano, mes);
