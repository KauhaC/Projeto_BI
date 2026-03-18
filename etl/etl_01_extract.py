import os
import glob
import pandas as pd


def extrair_csvs(diretorio="data/raw"):
    padrao = os.path.join(diretorio, "Fatura_*.csv")
    arquivos = sorted(glob.glob(padrao))

    if not arquivos:
        raise FileNotFoundError(
            f"Nenhum arquivo Fatura_*.csv encontrado em '{diretorio}'."
        )

    print(f"[EXTRACT] {len(arquivos)} arquivo(s) encontrado(s):")
    frames = []

    for caminho in arquivos:
        nome = os.path.basename(caminho)
        print(f"  -> {nome}")

        try:
            df = pd.read_csv(caminho, sep=";", encoding="utf-8", dtype=str, skip_blank_lines=True)
        except UnicodeDecodeError:
            df = pd.read_csv(caminho, sep=";", encoding="latin-1", dtype=str, skip_blank_lines=True)

        df.dropna(how="all", inplace=True)
        df.columns = [c.strip() for c in df.columns]
        df["arquivo_origem"] = nome
        frames.append(df)

    consolidado = pd.concat(frames, ignore_index=True)
    print(f"[EXTRACT] Total de linhas brutas: {len(consolidado)}")
    return consolidado
