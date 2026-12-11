#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agrega os 84 CSVs mensais do SCR/BCB (jan/2017–dez/2023) via DuckDB, integra
PEIC/CNC e SGS/BCB, aplica o deflator IPCA (base dez/2023 = 100) e grava:
  - dados/base_final_tcc.csv
  - dados/scr_modalidades_mensal.csv
"""

import argparse
import glob
import os
import sys
import zipfile

import duckdb
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "dados")
RAW_DIR = os.path.join(BASE_DIR, "dados_brutos_scr")

PEIC_PATH = os.path.join(DATA_DIR, "peic_cnc_recorte.xlsx")
RAW_ZIP_PATH = os.path.join(RAW_DIR, "raw_inputs.zip")
DEFAULT_SCR_DIR = os.path.join(RAW_DIR, "scr_csv")

OUT_BASE = os.path.join(DATA_DIR, "base_final_tcc.csv")
OUT_MOD = os.path.join(DATA_DIR, "scr_modalidades_mensal.csv")

SEG_CASE_SQL = """
    CASE
        WHEN segmento = 'Banco' THEN 'banco'
        WHEN segmento = 'Financeira' THEN 'financeira'
        WHEN segmento = 'Instituição de pagamento' THEN 'inst_pagamento'
        WHEN segmento = 'Fintech' THEN 'fintech'
        ELSE 'outros'
    END
"""

PORTE_CASE_SQL = """
    CASE
        WHEN porte IN ('Até 1 salário mínimo', 'Mais de 1 a 2 salários mínimos', 'Mais de 2 a 3 salários mínimos') THEN 'baixa_renda'
        WHEN porte IN ('Mais de 3 a 5 salários mínimos', 'Mais de 5 a 10 salários mínimos') THEN 'media_renda'
        WHEN porte IN ('Mais de 10 a 20 salários mínimos', 'Acima de 20 salários mínimos') THEN 'alta_renda'
        ELSE 'sem_info'
    END
"""


def find_scr_dir(explicit_dir: str | None = None) -> str | None:
    candidates = [
        explicit_dir,
        DEFAULT_SCR_DIR,
        os.path.join(RAW_DIR, "Base de dados", "Extração SRC BCB"),
        RAW_DIR,
    ]
    for path in candidates:
        if path and os.path.isdir(path) and len(glob.glob(os.path.join(path, "scrdata_*.csv"))) == 84:
            return path
    return None


def extract_scr_from_zip() -> str:
    if not os.path.exists(RAW_ZIP_PATH):
        print(f"Arquivo não encontrado: {RAW_ZIP_PATH}")
        sys.exit(1)

    os.makedirs(DEFAULT_SCR_DIR, exist_ok=True)
    with zipfile.ZipFile(RAW_ZIP_PATH, "r") as zf:
        for member in zf.namelist():
            fname = os.path.basename(member)
            if fname.startswith("scrdata_") and fname.endswith(".csv"):
                target = os.path.join(DEFAULT_SCR_DIR, fname)
                if not os.path.exists(target):
                    with zf.open(member) as src, open(target, "wb") as dst:
                        while chunk := src.read(4 * 1024 * 1024):
                            dst.write(chunk)
    return DEFAULT_SCR_DIR


def load_sgs(filename: str, col_name: str) -> pd.DataFrame:
    df = pd.read_json(os.path.join(DATA_DIR, filename))
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["ano_mes"] = df["data"].dt.to_period("M")
    return df.rename(columns={"valor": col_name})[["ano_mes", col_name]]


def build_datasets(scr_dir: str) -> None:
    csv_pattern = os.path.join(scr_dir, "scrdata_*.csv").replace("\\", "/")
    con = duckdb.connect()

    q_seg = f"""
        SELECT
            data_base,
            {SEG_CASE_SQL} AS segmento,
            {PORTE_CASE_SQL} AS classe_renda,
            SUM(REPLACE(numero_de_operacoes::VARCHAR, ',', '.')::DOUBLE) AS numero_operacoes,
            SUM(REPLACE(carteira_ativa, ',', '.')::DOUBLE) AS carteira_ativa,
            SUM(REPLACE(carteira_inadimplencia, ',', '.')::DOUBLE) AS carteira_inadimplencia,
            SUM(REPLACE(carteira_vencida, ',', '.')::DOUBLE) AS carteira_vencida
        FROM read_csv_auto('{csv_pattern}', delim=';', header=True)
        WHERE cliente = 'PF'
        GROUP BY data_base, {SEG_CASE_SQL}, {PORTE_CASE_SQL}
        ORDER BY data_base, segmento, classe_renda
    """
    df_scr = con.execute(q_seg).df()

    q_mod = f"""
        SELECT
            data_base,
            {SEG_CASE_SQL} AS segmento,
            modalidade,
            TRIM(submodalidade) AS submodalidade,
            SUM(CASE WHEN {PORTE_CASE_SQL} = 'baixa_renda' THEN REPLACE(numero_de_operacoes::VARCHAR, ',', '.')::DOUBLE ELSE 0 END) AS numero_operacoes_baixa,
            SUM(CASE WHEN {PORTE_CASE_SQL} = 'baixa_renda' THEN REPLACE(carteira_ativa, ',', '.')::DOUBLE ELSE 0 END) AS carteira_ativa_baixa,
            SUM(CASE WHEN {PORTE_CASE_SQL} = 'baixa_renda' THEN REPLACE(carteira_inadimplencia, ',', '.')::DOUBLE ELSE 0 END) AS carteira_inadimplencia_baixa,
            SUM(CASE WHEN {PORTE_CASE_SQL} = 'baixa_renda' THEN REPLACE(carteira_vencida, ',', '.')::DOUBLE ELSE 0 END) AS carteira_vencida_baixa,
            SUM(REPLACE(numero_de_operacoes::VARCHAR, ',', '.')::DOUBLE) AS numero_operacoes_pf_total,
            SUM(REPLACE(carteira_ativa, ',', '.')::DOUBLE) AS carteira_ativa_pf_total,
            SUM(REPLACE(carteira_inadimplencia, ',', '.')::DOUBLE) AS carteira_inadimplencia_pf_total,
            SUM(REPLACE(carteira_vencida, ',', '.')::DOUBLE) AS carteira_vencida_pf_total
        FROM read_csv_auto('{csv_pattern}', delim=';', header=True)
        WHERE cliente = 'PF'
          AND segmento IN ('Banco', 'Financeira', 'Instituição de pagamento', 'Fintech')
        GROUP BY data_base, {SEG_CASE_SQL}, modalidade, TRIM(submodalidade)
        ORDER BY data_base, segmento, carteira_ativa_baixa DESC
    """
    df_mod = con.execute(q_mod).df()
    con.close()

    df_scr["col_suffix"] = df_scr["segmento"] + "_" + df_scr["classe_renda"]
    metrics = ["numero_operacoes", "carteira_ativa", "carteira_inadimplencia", "carteira_vencida"]
    pivot = df_scr.pivot_table(index="data_base", columns="col_suffix", values=metrics, aggfunc="sum").fillna(0)
    pivot.columns = [f"{m}_{s}" for m, s in pivot.columns]
    pivot = pivot.reset_index()
    pivot["ano_mes"] = pd.to_datetime(pivot["data_base"]).dt.to_period("M")
    pivot = pivot.drop(columns=["data_base"])

    for seg in ["banco", "financeira", "inst_pagamento", "fintech", "outros"]:
        for m in metrics:
            cols = [
                f"{m}_{seg}_{r}"
                for r in ["baixa_renda", "media_renda", "alta_renda", "sem_info"]
                if f"{m}_{seg}_{r}" in pivot.columns
            ]
            pivot[f"{m}_{seg}_pf_total"] = pivot[cols].sum(axis=1)

    df_peic = pd.read_excel(PEIC_PATH)
    df_peic["ano_mes"] = pd.to_datetime(df_peic["MESES"]).dt.to_period("M")
    df_peic = df_peic.drop(columns=["MESES"])

    base = df_peic.merge(pivot, on="ano_mes", how="left")
    base = base.merge(load_sgs("sgs_4390_selic.json", "selic_mes_perc"), on="ano_mes", how="left")
    base = base.merge(load_sgs("sgs_433_ipca.json", "ipca_mes_perc"), on="ano_mes", how="left")
    base = base.merge(load_sgs("sgs_24369_desocupacao.json", "desocupacao_perc"), on="ano_mes", how="left")
    base = (
        base[(base["ano_mes"] >= "2017-01") & (base["ano_mes"] <= "2023-12")]
        .sort_values("ano_mes")
        .reset_index(drop=True)
    )

    base["dummy_res4656"] = np.where(base["ano_mes"] >= "2018-04", 1, 0)
    base["dummy_openfinance_fase1"] = np.where(base["ano_mes"] >= "2021-02", 1, 0)
    base["dummy_pandemia"] = np.where((base["ano_mes"] >= "2020-03") & (base["ano_mes"] <= "2021-12"), 1, 0)
    base["periodo"] = np.where(
        base["dummy_res4656"] == 0,
        "P1",
        np.where(base["dummy_openfinance_fase1"] == 0, "P2", "P3"),
    )

    # Deflator IPCA acumulado (base dez/2023 = 100)
    ipca_factor = (1.0 + base["ipca_mes_perc"] / 100.0).cumprod()
    base["ipca_indice_dez23_100"] = (ipca_factor / ipca_factor.iloc[-1]) * 100.0
    mult_real = 100.0 / base["ipca_indice_dez23_100"]

    for rec in ["baixa_renda", "pf_total"]:
        base[f"carteira_ativa_digital_restrito_{rec}"] = (
            base[f"carteira_ativa_inst_pagamento_{rec}"] + base[f"carteira_ativa_fintech_{rec}"]
        )
        base[f"carteira_inadimplencia_digital_restrito_{rec}"] = (
            base[f"carteira_inadimplencia_inst_pagamento_{rec}"] + base[f"carteira_inadimplencia_fintech_{rec}"]
        )
        base[f"numero_operacoes_digital_restrito_{rec}"] = (
            base[f"numero_operacoes_inst_pagamento_{rec}"] + base[f"numero_operacoes_fintech_{rec}"]
        )
        base[f"carteira_ativa_nao_banco_ampliado_{rec}"] = (
            base[f"carteira_ativa_digital_restrito_{rec}"] + base[f"carteira_ativa_financeira_{rec}"]
        )
        base[f"carteira_inadimplencia_nao_banco_ampliado_{rec}"] = (
            base[f"carteira_inadimplencia_digital_restrito_{rec}"] + base[f"carteira_inadimplencia_financeira_{rec}"]
        )
        base[f"carteira_ativa_total_sem_fin_{rec}"] = (
            base[f"carteira_ativa_banco_{rec}"] + base[f"carteira_ativa_digital_restrito_{rec}"]
        )
        base[f"carteira_ativa_total_com_fin_{rec}"] = (
            base[f"carteira_ativa_total_sem_fin_{rec}"] + base[f"carteira_ativa_financeira_{rec}"]
        )
        base[f"carteira_ativa_sfn_pf_{rec}"] = (
            base[f"carteira_ativa_total_com_fin_{rec}"] + base[f"carteira_ativa_outros_{rec}"]
        )

        for seg in [
            "banco", "financeira", "inst_pagamento", "fintech",
            "digital_restrito", "nao_banco_ampliado", "total_sem_fin", "total_com_fin", "sfn_pf",
        ]:
            base[f"carteira_ativa_{seg}_{rec}_real_dez23"] = base[f"carteira_ativa_{seg}_{rec}"] * mult_real
            inad_col = f"carteira_inadimplencia_{seg}_{rec}"
            if inad_col in base.columns:
                base[f"carteira_inadimplencia_{seg}_{rec}_real_dez23"] = base[inad_col] * mult_real

    base.insert(0, "mes_ano", base["ano_mes"].astype(str))
    base = base.drop(columns=["ano_mes"])

    df_mod["mes_ano"] = pd.to_datetime(df_mod["data_base"]).dt.to_period("M").astype(str)
    m_mod = df_mod["mes_ano"].map(dict(zip(base["mes_ano"], mult_real)))
    for rec in ["baixa", "pf_total"]:
        df_mod[f"carteira_ativa_{rec}_real_dez23"] = df_mod[f"carteira_ativa_{rec}"] * m_mod
        df_mod[f"carteira_inadimplencia_{rec}_real_dez23"] = df_mod[f"carteira_inadimplencia_{rec}"] * m_mod

    base.to_csv(OUT_BASE, index=False, encoding="utf-8-sig")
    df_mod.to_csv(OUT_MOD, index=False, encoding="utf-8-sig")
    print(f"dados/base_final_tcc.csv ({base.shape[0]} x {base.shape[1]})")
    print(f"dados/scr_modalidades_mensal.csv ({df_mod.shape[0]} x {df_mod.shape[1]})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Constrói as bases consolidadas a partir dos 84 CSVs do SCR/BCB.")
    parser.add_argument("--scr-dir", default=None, help="Pasta contendo os 84 arquivos scrdata_*.csv.")
    parser.add_argument("--extrair-zip", action="store_true", help="Extrai dados_brutos_scr/raw_inputs.zip antes de processar.")
    args = parser.parse_args()

    scr_dir = find_scr_dir(args.scr_dir)
    if scr_dir is None and args.extrair_zip:
        scr_dir = extract_scr_from_zip()

    if scr_dir is None:
        print("Os 84 CSVs brutos (scrdata_*.csv) não foram encontrados.")
        print("Use --extrair-zip para extrair dados_brutos_scr/raw_inputs.zip ou informe --scr-dir <pasta>.")
        sys.exit(1)

    build_datasets(scr_dir)


if __name__ == "__main__":
    main()
