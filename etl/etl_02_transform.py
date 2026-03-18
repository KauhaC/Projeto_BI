import re
import pandas as pd


MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}

DIAS_SEMANA_PT = {
    0: "Segunda-feira", 1: "Terca-feira", 2: "Quarta-feira",
    3: "Quinta-feira", 4: "Sexta-feira", 5: "Sabado", 6: "Domingo",
}


def _limpar_valor(serie):
    s = serie.astype(str).str.strip()
    s = s.replace({"-": None, "": None, "nan": None})
    s = s.str.replace(r"\.", "", regex=True)
    s = s.str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def _parsear_parcela(texto):
    if pd.isna(texto) or str(texto).strip() in ("", "-"):
        return None, None

    texto = str(texto).strip()

    if texto.lower() in ("unica", "única", "a vista", "à vista"):
        return 1, 1

    match = re.match(r"(\d+)\s*/\s*(\d+)", texto)
    if match:
        return int(match.group(1)), int(match.group(2))

    if texto.isdigit():
        return int(texto), int(texto)

    return None, None


def transformar(df_bruto):
    df = df_bruto.copy()
    print(f"[TRANSFORM] {len(df)} linhas brutas")

    mapa = {
        "Data de Compra":  "data_compra_raw",
        "Nome no Cartão":  "nome_titular",
        "Final do Cartão": "final_cartao",
        "Categoria":       "categoria",
        "Descrição":       "descricao",
        "Parcela":         "parcela_texto",
        "Valor (em US$)":  "valor_usd_raw",
        "Cotação (em R$)": "cotacao_raw",
        "Valor (em R$)":   "valor_brl_raw",
    }
    df.rename(columns={k: v for k, v in mapa.items() if k in df.columns}, inplace=True)

    df["data_compra"] = pd.to_datetime(
        df["data_compra_raw"].str.strip(), format="%d/%m/%Y", errors="coerce"
    )
    invalidas = df["data_compra"].isna().sum()
    if invalidas:
        print(f"  [!] {invalidas} linha(s) com data invalida removidas")
    df.dropna(subset=["data_compra"], inplace=True)

    df["valor_brl"] = _limpar_valor(df.get("valor_brl_raw", pd.Series(dtype=str)))
    df["valor_usd"] = _limpar_valor(df.get("valor_usd_raw", pd.Series(dtype=str)))
    df["cotacao"]   = _limpar_valor(df.get("cotacao_raw",   pd.Series(dtype=str)))

    df["nome_titular"] = df["nome_titular"].astype(str).str.strip().str.upper()
    df["final_cartao"] = df["final_cartao"].astype(str).str.strip().str.zfill(4)

    df["categoria"] = (
        df["categoria"].astype(str).str.strip()
        .replace({"nan": "Nao categorizado", "-": "Nao categorizado", "": "Nao categorizado"})
    )
    df["descricao"] = (
        df["descricao"].astype(str).str.strip()
        .replace({"nan": "Nao informado", "-": "Nao informado", "": "Nao informado"})
    )
    df["parcela_texto"] = df["parcela_texto"].astype(str).str.strip().replace({"nan": "Unica"})

    parcelas = df["parcela_texto"].apply(_parsear_parcela)
    df["num_parcela"]    = parcelas.apply(lambda x: x[0])
    df["total_parcelas"] = parcelas.apply(lambda x: x[1])

    antes = len(df)
    df.dropna(subset=["valor_brl"], inplace=True)
    if antes - len(df):
        print(f"  [!] {antes - len(df)} linha(s) sem valor_brl removidas")

    chave = ["data_compra", "nome_titular", "final_cartao", "descricao", "valor_brl", "parcela_texto"]
    antes = len(df)
    df.drop_duplicates(subset=chave, keep="first", inplace=True)
    if antes - len(df):
        print(f"  [!] {antes - len(df)} duplicata(s) removidas")

    df["dia"]       = df["data_compra"].dt.day
    df["mes"]       = df["data_compra"].dt.month
    df["trimestre"] = df["data_compra"].dt.quarter
    df["ano"]       = df["data_compra"].dt.year
    df["dia_semana"]= df["data_compra"].dt.dayofweek.map(DIAS_SEMANA_PT)
    df["nome_mes"]  = df["mes"].map(MESES_PT)
    df["data_iso"]  = df["data_compra"].dt.strftime("%Y-%m-%d")
    df["id_data"]   = df["data_compra"].dt.strftime("%Y%m%d").astype(int)

    print(f"[TRANSFORM] {len(df)} linhas apos transformacao")
    return df


def construir_dimensoes_e_fato(df):
    dim_data = (
        df[["id_data", "data_iso", "dia", "mes", "trimestre", "ano", "dia_semana", "nome_mes"]]
        .drop_duplicates(subset=["id_data"])
        .rename(columns={"data_iso": "data"})
        .sort_values("id_data")
        .reset_index(drop=True)
    )

    dim_titular = df[["nome_titular", "final_cartao"]].drop_duplicates().reset_index(drop=True)
    dim_titular.index += 1
    dim_titular.index.name = "id_titular"
    dim_titular = dim_titular.reset_index()

    dim_categoria = (
        df[["categoria"]].drop_duplicates()
        .rename(columns={"categoria": "nome_categoria"})
        .reset_index(drop=True)
    )
    dim_categoria.index += 1
    dim_categoria.index.name = "id_categoria"
    dim_categoria = dim_categoria.reset_index()

    dim_estabelecimento = (
        df[["descricao"]].drop_duplicates()
        .rename(columns={"descricao": "nome_estabelecimento"})
        .reset_index(drop=True)
    )
    dim_estabelecimento.index += 1
    dim_estabelecimento.index.name = "id_estabelecimento"
    dim_estabelecimento = dim_estabelecimento.reset_index()

    df = df.merge(dim_titular, on=["nome_titular", "final_cartao"], how="left")
    df = df.merge(dim_categoria.rename(columns={"nome_categoria": "categoria"}), on="categoria", how="left")
    df = df.merge(dim_estabelecimento.rename(columns={"nome_estabelecimento": "descricao"}), on="descricao", how="left")

    fato = df[[
        "id_data", "id_titular", "id_categoria", "id_estabelecimento",
        "valor_brl", "valor_usd", "cotacao",
        "parcela_texto", "num_parcela", "total_parcelas", "arquivo_origem",
    ]].copy()

    print(f"[TRANSFORM] DIM_DATA={len(dim_data)} | DIM_TITULAR={len(dim_titular)} | "
          f"DIM_CATEGORIA={len(dim_categoria)} | DIM_ESTABELECIMENTO={len(dim_estabelecimento)} | "
          f"FATO={len(fato)}")

    return {
        "DIM_DATA":            dim_data,
        "DIM_TITULAR":         dim_titular,
        "DIM_CATEGORIA":       dim_categoria,
        "DIM_ESTABELECIMENTO": dim_estabelecimento,
        "FATO_TRANSACAO":      fato,
    }
