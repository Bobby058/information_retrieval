"""Pemindaian kasar data pribadi pada korpus: kolom bernama orang, serta email, nomor telepon, NPM/NIK di judul dan abstrak.
Ini alat bantu, bukan jaminan: hasil nol bukan bukti bebas data pribadi.   python cek_data_pribadi.py --data data/database.sqlite
"""
import argparse
import re

import pandas as pd

from ir_common.corpus import load_corpus

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--table", default="theses")
a = ap.parse_args()

df = load_corpus(a.data, a.table)
print(f"Kolom yang dibaca pemuat korpus: {list(df.columns)}")
for c in ("author", "supervisor", "pembimbing"):
    if c in df:
        filled = (df[c].astype(str).str.strip().replace({"nan": "", "None": ""}) != "").sum()
        print(f"  KOLOM NAMA ORANG '{c}': terisi pada {filled} dokumen -> {'tampilannya perlu diputuskan' if filled else 'kosong'}")
POLA = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "telepon": r"(?<!\d)(?:\+62|62|0)8\d{8,11}(?!\d)",
    "NIK (16 digit)": r"(?<!\d)\d{16}(?!\d)",
    "NPM (10 digit)": r"(?<!\d)\d{10}(?!\d)",
}
teks = (df["title"] + " " + df["abstract"]).tolist()
for nama, p in POLA.items():
    hit = [(i, m.group(0)) for i, t in enumerate(teks) for m in re.finditer(p, t)]
    print(f"{nama:16s}: {len(hit)} kemunculan di {len({i for i, _ in hit})} dokumen")
    for i, v in hit[:3]:
        print(f"    contoh doc_id {df.loc[i, 'doc_id']}: {v}")
