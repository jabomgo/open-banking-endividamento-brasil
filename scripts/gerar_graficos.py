#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera os 7 gráficos do Capítulo 4 (300 DPI) em saidas/graficos/ a partir de:
  - dados/base_final_tcc.csv
  - dados/scr_modalidades_mensal.csv
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "dados", "base_final_tcc.csv")
MOD_PATH = os.path.join(BASE_DIR, "dados", "scr_modalidades_mensal.csv")
OUT_DIR = os.path.join(BASE_DIR, "saidas", "graficos")

MESES_PT = {
    1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
    7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez",
}

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = "#b0b0b0"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["axes.titlesize"] = 9.0
plt.rcParams["axes.labelsize"] = 8.2
plt.rcParams["xtick.labelsize"] = 7.8
plt.rcParams["ytick.labelsize"] = 7.8
plt.rcParams["text.parse_math"] = False

C_BANCO = "#1b9e77"
C_FINANCEIRA = "#386cb0"
C_IP = "#542788"
C_FINTECH = "#d95f02"
C_DIGITAL = "#d95f02"
C_PEIC_END = "#b22222"
C_PEIC_SEM = "#7b3294"
C_ALTA_RENDA = "#2b83ba"
C_RESIDUAL = "#bdbdbd"

D_START = pd.to_datetime("2017-01-01")
D_P1_END = pd.to_datetime("2018-03-31")
D_RES4656 = pd.to_datetime("2018-04-01")
D_COVID_START = pd.to_datetime("2020-03-01")
D_COVID_END = pd.to_datetime("2021-12-31")
D_OPENFIN = pd.to_datetime("2021-02-01")
D_END = pd.to_datetime("2023-12-31")

MID_P1 = D_START + (D_P1_END - D_START) / 2
MID_P2 = D_RES4656 + (D_OPENFIN - D_RES4656) / 2
MID_P3 = D_OPENFIN + (D_END - D_OPENFIN) / 2


def format_mes_ano(dt: pd.Timestamp, capitalize: bool = False) -> str:
    m = MESES_PT[int(dt.month)]
    return f"{m.capitalize()}/{dt.year}" if capitalize else f"{m}/{str(dt.year)[-2:]}"


def fmt_pt(val: float, dec: int = 1) -> str:
    return f"{val:.{dec}f}".replace(".", ",")


def aplicar_camadas_fundo(ax, show_p_labels: bool = True) -> None:
    ax.axvspan(D_START, D_P1_END, facecolor="#f2f2f2", edgecolor="none", zorder=0)
    ax.axvspan(D_OPENFIN, D_END, facecolor="#f2f2f2", edgecolor="none", zorder=0)
    ax.axvspan(D_COVID_START, D_COVID_END, facecolor="none", edgecolor="0.75", hatch="///", linewidth=0.6, zorder=1)
    ax.axvline(D_RES4656, color="0.25", linestyle="--", linewidth=1.1, zorder=2)
    ax.axvline(D_OPENFIN, color="0.25", linestyle="-.", linewidth=1.1, zorder=2)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="both", which="major", labelsize=7.8)
    ax.grid(True, linestyle=":", alpha=0.55, color="0.7", zorder=1)
    if show_p_labels:
        ax.text(MID_P1, 1.025, "P1", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="0.2")
        ax.text(MID_P2, 1.025, "P2", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="0.2")
        ax.text(MID_P3, 1.025, "P3", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="0.2")


def adicionar_rotulos_marcos(ax, y_pos: float) -> None:
    ax.text(D_RES4656 - pd.Timedelta(days=22), y_pos, "Res. CMN 4.656\n(Abr/18)", ha="right", va="top", fontsize=6.4, color="0.25", fontweight="bold")
    ax.text(
        pd.to_datetime("2020-06-15"), y_pos, "Janela COVID-19\n(mar/20–dez/21)",
        ha="center", va="top", fontsize=6.2, color="0.35", style="italic",
        bbox=dict(boxstyle="square,pad=0.18", facecolor="white", edgecolor="0.85", alpha=0.9),
    )
    ax.text(D_OPENFIN + pd.Timedelta(days=22), y_pos, "Open Banking\nFase 1 (Fev/21)", ha="left", va="top", fontsize=6.4, color="0.25", fontweight="bold")


def legendas_contexto():
    return [
        Line2D([0], [0], color="0.25", linestyle="--", linewidth=1.1, label="Res. CMN 4.656 (abr/2018)"),
        Line2D([0], [0], color="0.25", linestyle="-.", linewidth=1.1, label="Open Banking (fev/2021)"),
        Patch(facecolor="none", edgecolor="0.75", hatch="///", label="Janela COVID-19 (mar/20–dez/21)"),
    ]


def salvar_figura(fig, filename: str) -> None:
    out_path = os.path.join(OUT_DIR, filename)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"saidas/graficos/{filename}")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    df_raw = pd.read_csv(DATA_PATH)
    df_mod = pd.read_csv(MOD_PATH)

    extra_cols = {
        "data": pd.to_datetime(df_raw["mes_ano"]),
        "taxa_banco": (df_raw["carteira_inadimplencia_banco_baixa_renda"] / df_raw["carteira_ativa_banco_baixa_renda"]) * 100,
        "taxa_financeira": (df_raw["carteira_inadimplencia_financeira_baixa_renda"] / df_raw["carteira_ativa_financeira_baixa_renda"]) * 100,
        "taxa_ip": np.where(
            df_raw["carteira_ativa_inst_pagamento_baixa_renda"] > 0,
            (df_raw["carteira_inadimplencia_inst_pagamento_baixa_renda"] / df_raw["carteira_ativa_inst_pagamento_baixa_renda"]) * 100,
            np.nan,
        ),
        "taxa_fintech": np.where(
            df_raw["carteira_ativa_fintech_baixa_renda"] > 50e6,
            (df_raw["carteira_inadimplencia_fintech_baixa_renda"] / df_raw["carteira_ativa_fintech_baixa_renda"]) * 100,
            np.nan,
        ),
    }
    df = pd.concat([df_raw, pd.DataFrame(extra_cols, index=df_raw.index)], axis=1)
    df.loc[df["mes_ano"].isin(["2018-10", "2018-11"]), "taxa_ip"] = np.nan

    # Gráfico 1
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(6.3, 7.1), dpi=300, sharex=True, gridspec_kw={"height_ratios": [1.1, 1.0, 1.0]})
    plt.subplots_adjust(top=0.925, bottom=0.165, left=0.13, right=0.87, hspace=0.33)
    l_ip, = ax1.plot(df["data"], df["carteira_ativa_inst_pagamento_baixa_renda"] / 1e9, color=C_IP, linestyle="--", linewidth=1.8, zorder=3, label="Instituições de Pagamento (R$ Bi)")
    ax1.set_ylabel("Inst. Pagamento\n(R$ Bilhões)", color=C_IP, fontsize=8.0, fontweight="bold")
    ax1.tick_params(axis="y", labelcolor=C_IP)
    ax1.set_ylim(0, 48)
    ax1.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    ax1_twin = ax1.twinx()
    l_ft, = ax1_twin.plot(df["data"], df["carteira_ativa_fintech_baixa_renda"] / 1e6, color=C_FINTECH, linestyle="-", marker="o", markersize=2.1, linewidth=1.4, zorder=4, label="Fintechs SCD/SEP (R$ Mi)")
    ax1_twin.set_ylabel("Fintechs SCD/SEP\n(R$ Milhões)", color=C_FINTECH, fontsize=8.0, fontweight="bold")
    ax1_twin.tick_params(axis="y", labelcolor=C_FINTECH)
    ax1_twin.set_ylim(0, 520)
    ax1_twin.grid(False)
    aplicar_camadas_fundo(ax1, show_p_labels=True)
    ax1.set_title("Painel A — Crédito Digital Restrito: Instituições de Pagamento e Fintechs SCD/SEP", fontsize=7.9, fontweight="bold", loc="left", pad=20)
    adicionar_rotulos_marcos(ax1, 44.5)

    l_fin, = ax2.plot(df["data"], df["carteira_ativa_financeira_baixa_renda"] / 1e9, color=C_FINANCEIRA, linestyle="-", linewidth=1.8, zorder=3, label="Financeiras — SCFI (R$ Bi)")
    ax2.set_ylabel("Financeiras SCFI\n(R$ Bilhões)", color=C_FINANCEIRA, fontsize=8.0, fontweight="bold")
    ax2.set_ylim(0, 130)
    ax2.set_yticks([0, 30, 60, 90, 120])
    aplicar_camadas_fundo(ax2, show_p_labels=False)
    ax2.set_title("Painel B — Financeiras (Sociedades de Crédito, Financiamento e Investimento)", fontsize=7.9, fontweight="bold", loc="left")

    l_bc, = ax3.plot(df["data"], df["carteira_ativa_banco_baixa_renda"] / 1e9, color=C_BANCO, linestyle="-", linewidth=1.8, zorder=3, label="Segmento Bancário (R$ Bi)")
    ax3.set_ylabel("Segmento Bancário\n(R$ Bilhões)", color=C_BANCO, fontsize=8.0, fontweight="bold")
    ax3.set_ylim(0, 1280)
    ax3.set_yticks([0, 300, 600, 900, 1200])
    ax3.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    aplicar_camadas_fundo(ax3, show_p_labels=False)
    ax3.set_title("Painel C — Segmento Bancário (Bancos Múltiplos, Comerciais e Caixas)", fontsize=7.9, fontweight="bold", loc="left")
    ax3.legend(handles=[l_bc, l_fin, l_ip, l_ft] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.29), ncol=2, frameon=False, fontsize=6.8, columnspacing=1.1, handletextpad=0.5)
    salvar_figura(fig, "grafico_1_oferta_credito_baixa_renda.png")

    # Gráfico 2
    ultimo = df.iloc[-1]
    ip_v = ultimo["carteira_ativa_inst_pagamento_baixa_renda"] / 1e9
    ft_v = ultimo["carteira_ativa_fintech_baixa_renda"] / 1e9
    fin_v = ultimo["carteira_ativa_financeira_baixa_renda"] / 1e9
    dig_v = ip_v + ft_v
    amp_v = dig_v + fin_v

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 6.2), dpi=300, sharex=True)
    plt.subplots_adjust(top=0.915, bottom=0.19, left=0.12, right=0.96, hspace=0.33)
    aplicar_camadas_fundo(ax1, show_p_labels=True)
    ax1.stackplot(df["data"], df["carteira_ativa_inst_pagamento_baixa_renda"] / 1e9, df["carteira_ativa_fintech_baixa_renda"] / 1e9, colors=[C_IP, C_FINTECH], alpha=0.88, zorder=2)
    ax1.set_ylim(0, 48)
    ax1.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    ax1.set_ylabel("Carteira (R$ Bi)", fontsize=8.0, fontweight="bold")
    ax1.set_title("Painel A — Digital Restrito: IPs (Lei 12.865/2013) vs. SCD/SEP (Res. 4.656/2018)", fontsize=7.9, fontweight="bold", loc="left", pad=20)
    adicionar_rotulos_marcos(ax1, 44.5)
    ax1.annotate(
        f"SCD/SEP: {fmt_pt(ft_v / dig_v * 100)}%\n(R$ {fmt_pt(ft_v, 2)} Bi)",
        xy=(ultimo["data"], ip_v + ft_v * 0.5), xytext=(pd.to_datetime("2022-05-01"), 35.5),
        ha="left", va="bottom", zorder=5, arrowprops=dict(facecolor="0.25", arrowstyle="->", lw=0.8),
        fontsize=6.6, fontweight="bold", bbox=dict(boxstyle="square,pad=0.2", facecolor="white", edgecolor=C_FINTECH, alpha=0.92),
    )

    aplicar_camadas_fundo(ax2, show_p_labels=False)
    ax2.stackplot(df["data"], df["carteira_ativa_financeira_baixa_renda"] / 1e9, df["carteira_ativa_inst_pagamento_baixa_renda"] / 1e9, df["carteira_ativa_fintech_baixa_renda"] / 1e9, colors=[C_FINANCEIRA, C_IP, C_FINTECH], alpha=0.88, zorder=2)
    ax2.set_ylim(0, 175)
    ax2.set_ylabel("Carteira (R$ Bi)", fontsize=8.0, fontweight="bold")
    ax2.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    ax2.set_title("Painel B — Crédito Não Bancário Ampliado: Financeiras (SCFI) + IPs + SCD/SEP", fontsize=7.9, fontweight="bold", loc="left")
    ax2.text(pd.to_datetime("2023-09-15"), 52.0, f"Financeiras (SCFI): {fmt_pt(fin_v / amp_v * 100)}%\n(R$ {fmt_pt(fin_v, 2)} Bi em dez/23)", color="white", fontsize=6.8, fontweight="bold", ha="right", va="center", zorder=5)
    ax2.annotate(
        f"IPs: {fmt_pt(ip_v / amp_v * 100)}% (R$ {fmt_pt(ip_v, 2)} Bi)\nSCD/SEP: {fmt_pt(ft_v / amp_v * 100)}% (R$ {fmt_pt(ft_v, 2)} Bi)",
        xy=(ultimo["data"], fin_v + ip_v * 0.5), xytext=(pd.to_datetime("2020-06-01"), 134.0),
        ha="left", va="bottom", zorder=5, arrowprops=dict(facecolor="0.25", arrowstyle="->", lw=0.8),
        fontsize=6.4, fontweight="bold", bbox=dict(boxstyle="square,pad=0.2", facecolor="white", edgecolor=C_IP, alpha=0.92),
    )
    h_fin = Patch(facecolor=C_FINANCEIRA, alpha=0.88, label=f"Financeiras SCFI — {fmt_pt(fin_v / amp_v * 100)}% do não bancário (dez/23)")
    h_ip = Patch(facecolor=C_IP, alpha=0.88, label=f"Instituições de Pagamento — {fmt_pt(ip_v / amp_v * 100)}% do não bancário")
    h_ft = Patch(facecolor=C_FINTECH, alpha=0.88, label=f"Fintechs SCD/SEP — {fmt_pt(ft_v / amp_v * 100)}% do não bancário ({fmt_pt(ft_v / dig_v * 100)}% do digital)")
    ax2.legend(handles=[h_fin, h_ip, h_ft] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2, frameon=False, fontsize=6.6, columnspacing=0.9, handletextpad=0.4)
    salvar_figura(fig, "grafico_2_composicao_moldura_regulatoria.png")

    # Gráfico 3
    fig, ax = plt.subplots(figsize=(6.3, 4.4), dpi=300)
    plt.subplots_adjust(top=0.925, bottom=0.29, left=0.11, right=0.96)
    aplicar_camadas_fundo(ax, show_p_labels=True)
    l_ops_bc, = ax.plot(df["data"], df["numero_operacoes_banco_baixa_renda"] / 1e6, color=C_BANCO, linestyle="-", linewidth=1.8, zorder=3, label="Segmento Bancário (Milhões)")
    l_ops_fin, = ax.plot(df["data"], df["numero_operacoes_financeira_baixa_renda"] / 1e6, color=C_FINANCEIRA, linestyle="-.", linewidth=1.7, zorder=3, label="Financeiras SCFI (Milhões)")
    l_ops_dig, = ax.plot(df["data"], df["numero_operacoes_digital_restrito_baixa_renda"] / 1e6, color=C_DIGITAL, linestyle="--", linewidth=1.8, zorder=3, label="Digital Restrito IP + SCD/SEP (Milhões)")
    ax.set_ylim(0, 320)
    ax.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    ax.set_ylabel("Milhões de Operações de Crédito Ativas", fontsize=8.3, fontweight="bold")
    ax.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    pico_idx = df["numero_operacoes_digital_restrito_baixa_renda"].idxmax()
    pico_val = df.loc[pico_idx, "numero_operacoes_digital_restrito_baixa_renda"] / 1e6
    pico_dt = df.loc[pico_idx, "data"]
    ax.annotate(
        f"Pico Digital: {fmt_pt(pico_val)}M ops\n({format_mes_ano(pico_dt, True)} — cartão em IPs)",
        xy=(pico_dt, pico_val), xytext=(pd.to_datetime("2019-09-01"), pico_val + 42),
        arrowprops=dict(facecolor="0.25", arrowstyle="->", lw=0.9), fontsize=6.8, fontweight="bold",
        bbox=dict(boxstyle="square,pad=0.22", facecolor="white", edgecolor=C_DIGITAL, alpha=0.92),
    )
    adicionar_rotulos_marcos(ax, 295.0)
    ax.legend(handles=[l_ops_bc, l_ops_fin, l_ops_dig] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False, fontsize=6.7, columnspacing=1.0, handletextpad=0.4)
    salvar_figura(fig, "grafico_3_alcance_operacoes_ativas.png")

    # Gráfico 4
    dec_mod = df_mod[df_mod["mes_ano"] == "2023-12"].copy()
    ip_sub = dec_mod[dec_mod["segmento"] == "inst_pagamento"].copy()
    fin_sub = dec_mod[dec_mod["segmento"] == "financeira"].copy()

    ip_tot = ip_sub["carteira_ativa_baixa"].sum()
    ip_vista = ip_sub[ip_sub["submodalidade"].str.contains("compra à vista", case=False)]["carteira_ativa_baixa"].sum()
    ip_emp = ip_sub[ip_sub["modalidade"] == "Empréstimos"]["carteira_ativa_baixa"].sum()
    ip_out = ip_tot - ip_vista - ip_emp

    fin_tot = fin_sub["carteira_ativa_baixa"].sum()
    fin_emp = fin_sub[fin_sub["modalidade"] == "Empréstimos"]["carteira_ativa_baixa"].sum()
    fin_fin = fin_sub[fin_sub["modalidade"] == "Financiamentos"]["carteira_ativa_baixa"].sum()
    fin_vista = fin_sub[fin_sub["submodalidade"].str.contains("compra à vista", case=False)]["carteira_ativa_baixa"].sum()
    fin_out_res = fin_tot - (fin_emp + fin_fin + fin_vista)

    def rate_sub(sub_df, pattern, mod_filter=None):
        s = sub_df[sub_df["submodalidade"].str.contains(pattern, case=False, na=False)]
        if mod_filter:
            s = s[s["modalidade"] == mod_filter]
        atv = s["carteira_ativa_baixa"].sum()
        ina = s["carteira_inadimplencia_baixa"].sum()
        return (ina / atv * 100.0) if atv > 0 else 0.0, atv / 1e9

    bars_labels = [
        "IP: Cartão à vista/parc. lojista", "SCFI: Cartão à vista/parc. lojista",
        "SCFI: Créd. pessoal consignado", "SCFI: Veículos automotores",
        "SCFI: Cartão fatura parcelada", "SCFI: Créd. pessoal sem consig.",
        "SCFI: Rotativo de cartão", "IP: Cartão não migrado", "SCFI: Cartão não migrado",
    ]
    bars_vals_info = [
        rate_sub(ip_sub, "compra à vista"), rate_sub(fin_sub, "compra à vista"),
        rate_sub(fin_sub, "com consignação"), rate_sub(fin_sub, "veículos automotores"),
        rate_sub(fin_sub, "fatura parcelada ou saque", "Empréstimos"), rate_sub(fin_sub, "sem consignação"),
        rate_sub(fin_sub, "rotativo"), rate_sub(ip_sub, "não migrado"), rate_sub(fin_sub, "não migrado"),
    ]
    bars_rates = [v[0] for v in bars_vals_info]
    bars_bi = [v[1] for v in bars_vals_info]
    bars_colors = [C_IP if lbl.startswith("IP:") else C_FINANCEIRA for lbl in bars_labels]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 6.7), dpi=300, gridspec_kw={"height_ratios": [0.78, 1.45]})
    plt.subplots_adjust(top=0.88, bottom=0.09, left=0.31, right=0.95, hspace=0.46)

    p_ip_vista, p_ip_emp, p_ip_out = ip_vista / ip_tot * 100, ip_emp / ip_tot * 100, ip_out / ip_tot * 100
    ax1.barh(1, p_ip_vista, color="#6a51a3", height=0.48, label="Cartão à vista/parc. lojista")
    ax1.barh(1, p_ip_emp, left=p_ip_vista, color="#d95f02", height=0.48)
    ax1.barh(1, p_ip_out, left=p_ip_vista + p_ip_emp, color=C_RESIDUAL, height=0.48, label="Outros créditos residuais")
    ax1.text(p_ip_vista / 2, 1, f"{fmt_pt(p_ip_vista)}% (R$ {fmt_pt(ip_vista/1e9, 2)} Bi)", color="white", ha="center", va="center", fontsize=7.0, fontweight="bold")

    c1, c2, c3, c4 = fin_emp / fin_tot * 100, fin_fin / fin_tot * 100, fin_vista / fin_tot * 100, fin_out_res / fin_tot * 100
    ax1.barh(0, c1, color="#d95f02", height=0.48, label="Empréstimos (pessoal/rotativo/parc.)")
    ax1.barh(0, c2, left=c1, color="#386cb0", height=0.48, label="Financiamentos (veículos/outros)")
    ax1.barh(0, c3, left=c1 + c2, color="#6a51a3", height=0.48)
    ax1.barh(0, c4, left=c1 + c2 + c3, color=C_RESIDUAL, height=0.48)
    ax1.text(c1 / 2, 0, f"{fmt_pt(c1)}%", color="white", ha="center", va="center", fontsize=6.8, fontweight="bold")
    ax1.text(c1 + c2 / 2, 0, f"{fmt_pt(c2)}%", color="white", ha="center", va="center", fontsize=6.8, fontweight="bold")
    ax1.text(c1 + c2 + c3 / 2, 0, f"{fmt_pt(c3)}%", color="white", ha="center", va="center", fontsize=6.8, fontweight="bold")
    ax1.set_yticks([1, 0])
    ax1.set_yticklabels(["Inst. Pagamento\n(R$ 38,16 Bi)", "Financeiras SCFI\n(R$ 113,94 Bi)"], fontsize=7.4, fontweight="bold")
    ax1.set_xlim(0, 100)
    ax1.set_xlabel("% da Carteira Ativa do Segmento (dez/2023)", fontsize=7.6, fontweight="bold")
    ax1.grid(True, axis="x", linestyle=":", alpha=0.55, color="0.7")
    ax1.set_title("Painel A — Composição da Carteira por Modalidade (≤ 3 SM)", fontsize=7.4, fontweight="bold", loc="left")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.35, 1.42), ncol=2, frameon=False, fontsize=6.2, columnspacing=0.9)

    y_b = np.arange(len(bars_labels))
    ax2.barh(y_b, bars_rates, color=bars_colors, height=0.62, alpha=0.9)
    for idx_b, (r_val, bi_val) in enumerate(zip(bars_rates, bars_bi)):
        ax2.text(r_val + 1.2, idx_b, f"{fmt_pt(r_val)}% (R$ {fmt_pt(bi_val, 2)} Bi)", va="center", ha="left", fontsize=6.5, color="0.15", fontweight="bold")
    ax2.set_yticks(y_b)
    ax2.set_yticklabels(bars_labels, fontsize=7.0)
    ax2.set_xlim(0, 108)
    ax2.set_xlabel("Taxa de Inadimplência > 90 dias (%) em dez/2023", fontsize=7.6, fontweight="bold")
    ax2.grid(True, axis="x", linestyle=":", alpha=0.55, color="0.7")
    ax2.set_title("Painel B — Inadimplência > 90 d por Submodalidade (≤ 3 SM)", fontsize=7.4, fontweight="bold", loc="left")
    salvar_figura(fig, "grafico_4_modalidades_ip_vs_financeira.png")

    # Gráfico 5
    fig, ax = plt.subplots(figsize=(6.3, 4.5), dpi=300)
    plt.subplots_adjust(top=0.925, bottom=0.31, left=0.11, right=0.96)
    aplicar_camadas_fundo(ax, show_p_labels=True)
    l_banco, = ax.plot(df["data"], df["taxa_banco"], color=C_BANCO, linestyle="-", linewidth=1.8, zorder=3, label="Segmento Bancário")
    l_fin, = ax.plot(df["data"], df["taxa_financeira"], color=C_FINANCEIRA, linestyle="-.", linewidth=1.7, zorder=3, label="Financeiras (SCFI)")
    l_ip, = ax.plot(df["data"], df["taxa_ip"], color=C_IP, linestyle="--", linewidth=1.6, zorder=3, label="Instituições de Pagamento")
    l_fintech, = ax.plot(df["data"], df["taxa_fintech"], color=C_FINTECH, linestyle="-", marker="o", markersize=2.8, linewidth=1.5, zorder=4, label="Fintechs SCD/SEP (> R$ 50 mi)")
    ax.set_ylim(0, 21.5)
    ax.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    ax.set_ylabel("Taxa de Inadimplência > 90 dias (%)", fontsize=8.3, fontweight="bold")
    ax.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    adicionar_rotulos_marcos(ax, 19.8)
    ax.legend(handles=[l_banco, l_fin, l_ip, l_fintech] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False, fontsize=6.8, columnspacing=1.1, handletextpad=0.5)
    salvar_figura(fig, "grafico_5_taxa_inadimplencia.png")

    # Gráfico 6
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(6.3, 6.6), dpi=300, sharex=True)
    plt.subplots_adjust(top=0.92, bottom=0.17, left=0.11, right=0.96, hspace=0.33)
    l_ate10, = ax1.plot(df["data"], df["endividados_ate10sm"], color=C_PEIC_END, linestyle="-", linewidth=1.8, label="Baixa/Média Renda (≤ 10 SM)")
    l_mais10, = ax1.plot(df["data"], df["endividados_mais10sm"], color=C_ALTA_RENDA, linestyle="--", linewidth=1.6, label="Alta Renda (> 10 SM)")
    ax1.set_ylabel("% Famílias", fontsize=8.0, fontweight="bold")
    ax1.set_ylim(0, 108)
    ax1.set_yticks([0, 25, 50, 75, 100])
    ax1.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    aplicar_camadas_fundo(ax1, show_p_labels=True)
    ax1.set_title("Painel A — Proporção de Famílias Endividadas (Parcelas a Vencer)", fontsize=7.9, fontweight="bold", loc="left", pad=20)
    adicionar_rotulos_marcos(ax1, 103.0)

    ax2.plot(df["data"], df["contas_atrs_ate10sm"], color=C_PEIC_END, linestyle="-", linewidth=1.8)
    ax2.plot(df["data"], df["contas_atrs_mais10sm"], color=C_ALTA_RENDA, linestyle="--", linewidth=1.6)
    ax2.set_ylabel("% Famílias", fontsize=8.0, fontweight="bold")
    ax2.set_ylim(0, 42)
    aplicar_camadas_fundo(ax2, show_p_labels=False)
    ax2.set_title("Painel B — Famílias com Contas ou Dívidas em Atraso", fontsize=7.9, fontweight="bold", loc="left")

    ax3.plot(df["data"], df["sem_condicoes_pgt_ate10sm"], color=C_PEIC_END, linestyle="-", linewidth=1.8)
    ax3.plot(df["data"], df["sem_condicoes_pgt_mais10sm"], color=C_ALTA_RENDA, linestyle="--", linewidth=1.6)
    ax3.set_ylabel("% Famílias", fontsize=8.0, fontweight="bold")
    ax3.set_ylim(0, 20)
    ax3.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    aplicar_camadas_fundo(ax3, show_p_labels=False)
    ax3.set_title("Painel C — Famílias Sem Condições de Pagar (Inadimplência Crônica/Declarada)", fontsize=7.9, fontweight="bold", loc="left")
    ax3.legend(handles=[l_ate10, l_mais10] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.29), ncol=2, frameon=False, fontsize=6.9, columnspacing=1.2, handletextpad=0.5)
    salvar_figura(fig, "grafico_6_peic_vulnerabilidade_familiar.png")

    # Gráfico 7
    fig, ax1 = plt.subplots(figsize=(6.3, 4.4), dpi=300)
    plt.subplots_adjust(top=0.925, bottom=0.29, left=0.12, right=0.87)
    aplicar_camadas_fundo(ax1, show_p_labels=True)
    l_dig, = ax1.plot(df["data"], df["carteira_ativa_digital_restrito_baixa_renda_real_dez23"] / 1e9, color=C_DIGITAL, linestyle="-", linewidth=2.0, zorder=3, label="IP + SCD/SEP (≤ 3 SM, R$ Bi reais)")
    l_amp, = ax1.plot(df["data"], df["carteira_ativa_nao_banco_ampliado_baixa_renda_real_dez23"] / 1e9, color=C_FINANCEIRA, linestyle="-.", linewidth=1.8, zorder=3, label="IP + SCD/SEP + SCFI (≤ 3 SM, R$ Bi reais)")
    ax1.set_ylabel("Carteira Real — Base Dez/2023\n(R$ Bilhões, IPCA)", color="#333333", fontsize=8.0, fontweight="bold")
    ax1.set_ylim(0, 175)
    ax1.set_xlim(pd.to_datetime("2016-11-01"), pd.to_datetime("2024-02-01"))
    ax1.set_xlabel("Ano", fontsize=8.3, fontweight="bold")
    ax2 = ax1.twinx()
    l_peic, = ax2.plot(df["data"], df["sem_condicoes_pgt_ate10sm"], color=C_PEIC_SEM, linestyle="--", linewidth=1.8, zorder=4, label="PEIC: Sem Condições de Pagar (≤ 10 SM, %)")
    ax2.set_ylabel("Sem Condições de Pagar\nAté 10 SM (%)", color=C_PEIC_SEM, fontsize=8.0, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor=C_PEIC_SEM)
    ax2.set_ylim(0, 20)
    ax2.set_yticks([0, 4, 8, 12, 16, 20])
    ax2.grid(False)
    adicionar_rotulos_marcos(ax1, 162.0)
    ax1.legend(handles=[l_dig, l_amp, l_peic] + legendas_contexto(), loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2, frameon=False, fontsize=6.7, columnspacing=1.0, handletextpad=0.4)
    salvar_figura(fig, "grafico_7_cruzamento_real_vs_peic.png")


if __name__ == "__main__":
    main()
