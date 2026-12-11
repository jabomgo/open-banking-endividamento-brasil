#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera as Tabelas 1 e 2 e a composição por modalidade (dez/2023) a partir de:
  - dados/base_final_tcc.csv
  - dados/scr_modalidades_mensal.csv

Saídas gravadas em saidas/tabelas/.
"""

import os

import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "dados", "base_final_tcc.csv")
MOD_PATH = os.path.join(BASE_DIR, "dados", "scr_modalidades_mensal.csv")
OUT_DIR = os.path.join(BASE_DIR, "saidas", "tabelas")


def build_tabela_1(df: pd.DataFrame) -> pd.DataFrame:
    marcos = ["2017-01", "2018-04", "2021-02", "2023-12"]
    sub = df.set_index("mes_ano").loc[marcos].copy()
    sub["numero_operacoes_nao_banco_ampliado_baixa_renda"] = (
        sub["numero_operacoes_digital_restrito_baixa_renda"] + sub["numero_operacoes_financeira_baixa_renda"]
    )
    sub["numero_operacoes_total_com_fin_baixa_renda"] = (
        sub["numero_operacoes_banco_baixa_renda"] + sub["numero_operacoes_nao_banco_ampliado_baixa_renda"]
    )

    spec = [
        ("Carteira ativa nominal (R$ bi)", "Segmento bancário", "carteira_ativa_banco_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Financeiras (SCFI)", "carteira_ativa_financeira_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Instituições de Pagamento (IP)", "carteira_ativa_inst_pagamento_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Fintechs (SCD/SEP)", "carteira_ativa_fintech_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Subtotal digital restrito (IP + SCD/SEP)", "carteira_ativa_digital_restrito_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Subtotal não bancário ampliado (SCFI + IP + SCD/SEP)", "carteira_ativa_nao_banco_ampliado_baixa_renda", 1e9),
        ("Carteira ativa nominal (R$ bi)", "Total observado", "carteira_ativa_total_com_fin_baixa_renda", 1e9),
        ("Operações ativas (milhões)", "Segmento bancário", "numero_operacoes_banco_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Financeiras (SCFI)", "numero_operacoes_financeira_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Instituições de Pagamento (IP)", "numero_operacoes_inst_pagamento_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Fintechs (SCD/SEP)", "numero_operacoes_fintech_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Subtotal digital restrito (IP + SCD/SEP)", "numero_operacoes_digital_restrito_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Subtotal não bancário ampliado (SCFI + IP + SCD/SEP)", "numero_operacoes_nao_banco_ampliado_baixa_renda", 1e6),
        ("Operações ativas (milhões)", "Total observado", "numero_operacoes_total_com_fin_baixa_renda", 1e6),
    ]

    rows = []
    for bloco, nome, col, escala in spec:
        v17, v18, v21, v23 = [float(sub.loc[m, col]) for m in marcos]
        rows.append(
            {
                "bloco": bloco,
                "segmento": nome,
                "jan_2017": round(v17 / escala, 2) if v17 > 0 else np.nan,
                "abr_2018": round(v18 / escala, 2) if v18 > 0 else np.nan,
                "fev_2021": round(v21 / escala, 2) if v21 > 0 else np.nan,
                "dez_2023": round(v23 / escala, 2) if v23 > 0 else np.nan,
                "var_fev21_dez23_pct": round((v23 / v21 - 1.0) * 100.0, 1) if v21 > 0 else np.nan,
            }
        )
    return pd.DataFrame(rows)


def build_tabela_2(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    work["inad_banco"] = (work["carteira_inadimplencia_banco_baixa_renda"] / work["carteira_ativa_banco_baixa_renda"]) * 100.0
    work["inad_fin"] = (work["carteira_inadimplencia_financeira_baixa_renda"] / work["carteira_ativa_financeira_baixa_renda"]) * 100.0
    work["inad_ip"] = np.where(
        work["carteira_ativa_inst_pagamento_baixa_renda"] > 0,
        (work["carteira_inadimplencia_inst_pagamento_baixa_renda"] / work["carteira_ativa_inst_pagamento_baixa_renda"]) * 100.0,
        np.nan,
    )
    work.loc[work["mes_ano"].isin(["2018-10", "2018-11"]), "inad_ip"] = np.nan
    work["inad_fintech_gt50mi"] = np.where(
        work["carteira_ativa_fintech_baixa_renda"] > 50e6,
        (work["carteira_inadimplencia_fintech_baixa_renda"] / work["carteira_ativa_fintech_baixa_renda"]) * 100.0,
        np.nan,
    )

    spec = [
        ("Macroeconômico (SGS/BCB)", "Taxa Selic efetiva (% a.m.)", "selic_mes_perc"),
        ("Macroeconômico (SGS/BCB)", "Variação do IPCA (% a.m.)", "ipca_mes_perc"),
        ("Macroeconômico (SGS/BCB)", "Taxa de desocupação PNAD (%)", "desocupacao_perc"),
        ("PEIC até 10 SM (%)", "Famílias endividadas", "endividados_ate10sm"),
        ("PEIC até 10 SM (%)", "Famílias com contas em atraso", "contas_atrs_ate10sm"),
        ("PEIC até 10 SM (%)", "Famílias sem condições de pagar", "sem_condicoes_pgt_ate10sm"),
        ("Inadimplência > 90d até 3 SM (%)", "Segmento bancário", "inad_banco"),
        ("Inadimplência > 90d até 3 SM (%)", "Financeiras (SCFI)", "inad_fin"),
        ("Inadimplência > 90d até 3 SM (%)", "Instituições de Pagamento (IP)", "inad_ip"),
        ("Inadimplência > 90d até 3 SM (%)", "Fintechs (SCD/SEP, > R$ 50 mi)", "inad_fintech_gt50mi"),
    ]

    rows = []
    for grupo, indicador, col in spec:
        vals = {}
        for p in ["P1", "P2", "P3"]:
            ser = work.loc[work["periodo"] == p, col].dropna()
            vals[p] = round(float(ser.mean()), 2) if len(ser) > 0 else np.nan
        rows.append(
            {
                "grupo": grupo,
                "indicador": indicador,
                "P1_jan17_mar18": vals["P1"],
                "P2_abr18_jan21": vals["P2"],
                "P3_fev21_dez23": vals["P3"],
            }
        )
    return pd.DataFrame(rows)


def build_modalidades_dez2023(df_mod: pd.DataFrame) -> pd.DataFrame:
    dec = df_mod[df_mod["mes_ano"] == "2023-12"].copy()
    tot_seg = dec.groupby("segmento")["carteira_ativa_baixa"].transform("sum")
    dec["participacao_segmento_pct"] = np.where(tot_seg > 0, (dec["carteira_ativa_baixa"] / tot_seg) * 100.0, 0.0).round(2)
    dec["taxa_inadimplencia_baixa_pct"] = np.where(
        dec["carteira_ativa_baixa"] > 0,
        (dec["carteira_inadimplencia_baixa"] / dec["carteira_ativa_baixa"]) * 100.0,
        np.nan,
    ).round(3)
    dec["carteira_ativa_baixa_bi"] = (dec["carteira_ativa_baixa"] / 1e9).round(4)
    dec["carteira_inadimplencia_baixa_bi"] = (dec["carteira_inadimplencia_baixa"] / 1e9).round(4)
    dec["numero_operacoes_baixa_mi"] = (dec["numero_operacoes_baixa"] / 1e6).round(4)

    cols = [
        "mes_ano", "segmento", "modalidade", "submodalidade",
        "carteira_ativa_baixa_bi", "participacao_segmento_pct",
        "carteira_inadimplencia_baixa_bi", "taxa_inadimplencia_baixa_pct",
        "numero_operacoes_baixa_mi",
    ]
    return dec[cols].sort_values(["segmento", "carteira_ativa_baixa_bi"], ascending=[True, False]).reset_index(drop=True)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_csv(DATA_PATH)
    df_mod = pd.read_csv(MOD_PATH)

    tab1 = build_tabela_1(df)
    tab2 = build_tabela_2(df)
    tab_mod = build_modalidades_dez2023(df_mod)

    tab1.to_csv(os.path.join(OUT_DIR, "tabela_1_carteiras_operacoes.csv"), index=False, encoding="utf-8-sig")
    tab2.to_csv(os.path.join(OUT_DIR, "tabela_2_medias_por_periodo.csv"), index=False, encoding="utf-8-sig")
    tab_mod.to_csv(os.path.join(OUT_DIR, "composicao_modalidades_dez2023.csv"), index=False, encoding="utf-8-sig")

    print("\n--- Tabela 1 ---")
    print(tab1.to_string(index=False))
    print("\n--- Tabela 2 ---")
    print(tab2.to_string(index=False))
    print(f"\nArquivos gravados em: {os.path.relpath(OUT_DIR, BASE_DIR)}")


if __name__ == "__main__":
    main()
