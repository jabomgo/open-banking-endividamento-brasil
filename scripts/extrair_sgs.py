#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Coleta as séries 4390 (Selic), 433 (IPCA) e 24369 (Desocupação PNAD) via API SGS/BCB."""

import json
import os
import sys
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "dados")

SERIES = [
    (4390, "sgs_4390_selic.json"),
    (433, "sgs_433_ipca.json"),
    (24369, "sgs_24369_desocupacao.json"),
]


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    headers = {"User-Agent": "Mozilla/5.0"}

    for code, filename in SERIES:
        url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json"
        out_path = os.path.join(OUT_DIR, filename)
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
                parsed = json.loads(raw.decode("utf-8"))
                with open(out_path, "wb") as fp:
                    fp.write(raw)
                print(f"SGS {code}: {len(parsed)} registros -> dados/{filename}")
        except Exception as exc:
            if os.path.exists(out_path):
                print(f"SGS {code}: erro na API ({exc}); mantido arquivo local dados/{filename}")
            else:
                print(f"SGS {code}: falha na coleta ({exc})")
                sys.exit(1)


if __name__ == "__main__":
    main()
