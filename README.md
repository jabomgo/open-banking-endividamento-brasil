# Scripts e Bases de Dados — Análise Quantitativa (2017–2023)

Arquivos da etapa quantitativa (84 meses, jan/2017–dez/2023) utilizados nas Tabelas 1 e 2 e nos Gráficos 1 a 7 do Capítulo 4.

## Estrutura

- `scripts/extrair_sgs.py` — coleta séries 4390 (Selic), 433 (IPCA) e 24369 (PNAD) da API SGS/BCB.
- `scripts/construir_bases.py` — agrega os 84 CSVs brutos do SCR/BCB via DuckDB, cruza com PEIC/CNC e SGS/BCB e aplica o deflator IPCA (base dez/2023 = 100), gravando `dados/base_final_tcc.csv` e `dados/scr_modalidades_mensal.csv`.
- `scripts/gerar_tabelas.py` — gera as Tabelas 1 e 2 e a composição por modalidade (dez/2023) em `saidas/tabelas/`.
- `scripts/gerar_graficos.py` — gera os 7 gráficos (300 DPI) em `saidas/graficos/`.
- `validacao_colab.ipynb` — notebook equivalente para execução em navegador (Google Colab ou Jupyter).
- `dados/` — bases consolidadas (`base_final_tcc.csv`, `scr_modalidades_mensal.csv`), planilha PEIC/CNC (`peic_cnc_recorte.xlsx`), snapshots JSON do SGS/BCB e manifesto de fontes e hashes (`fontes_sha256.csv`).
- `dados_brutos_scr/` — `raw_inputs.zip` (976 MB; 6,67 GB extraídos) com os 84 CSVs mensais brutos do SCR/BCB e `raw_inputs.zip.sha256`.

## Fontes públicas

- **SCR/BCB:** `https://dadosabertos.bcb.gov.br/dataset/scr_data` (84 CSVs, `cliente = 'PF'`, `baixa_renda` = até 3 SM).
- **PEIC/CNC:** `https://pesquisascnc.com.br/pesquisa-peic/` (faixas ≤ 10 SM e > 10 SM).
- **SGS/BCB:** séries 4390 (Selic), 433 (IPCA) e 24369 (desocupação PNAD).

## Reprodução

### Sem baixar os microdados brutos (~2,2 MB)

Baixar apenas `scripts/`, `dados/` e `requirements.txt` (ou abrir `validacao_colab.ipynb` no Google Colab enviando os dois CSVs de `dados/`):

```bash
pip install -r requirements.txt
python scripts/gerar_tabelas.py
python scripts/gerar_graficos.py
```

### Reprocessando os microdados brutos do SCR (~976 MB compactados)

Baixar também `dados_brutos_scr/raw_inputs.zip` (ou os 84 CSVs diretamente do portal do BCB, conferíveis por `dados/fontes_sha256.csv`):

```bash
pip install -r requirements.txt
python scripts/extrair_sgs.py
python scripts/construir_bases.py --extrair-zip
python scripts/gerar_tabelas.py
python scripts/gerar_graficos.py
```

*(Se os 84 CSVs já estiverem descompactados em outro diretório, substituir `--extrair-zip` por `--scr-dir <caminho>`.)*
