"""Menguji sensitivitas BM25 terhadap k1 dan b, sebagai dasar memilih parameter.

Memakai seed BERBEDA (default 7) dari evaluasi utama (42) agar parameter tidak disetel pada kueri yang sama dengan yang dilaporkan.
  python uji_parameter_bm25.py --data data/database.sqlite
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ir_common.corpus import doc_text, load_corpus
from ir_common.evaluation import metrics, synthetic_queries
from ir_common.preprocess import Preprocessor
from program1_leksikal.lexical import BM25Retriever

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--table", default="theses")
ap.add_argument("--n", type=int, default=200)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()

df = load_corpus(a.data, a.table)
pre = Preprocessor("none")
texts = [doc_text(r) for _, r in df.iterrows()]
qs = {"A": synthetic_queries(df, pre, "judul_setengah", a.n, a.seed), "B": synthetic_queries(df, pre, "abstrak_5kata", a.n, a.seed)}
rows = []
for k1 in (0.6, 0.9, 1.2, 1.5, 2.0):
    for b in (0.3, 0.5, 0.75, 0.9, 1.0):
        bm = BM25Retriever(pre, k1, b).fit(texts)
        row = {"k1": k1, "b": b}
        for sc, q in qs.items():
            row[f"MRR {sc}"] = np.mean([metrics([int(i) for i in bm.search(r["query"], 10)[0]], r["relevant"])["mrr"] for _, r in q.iterrows()])
        row["MRR rata-rata"] = (row["MRR A"] + row["MRR B"]) / 2
        rows.append(row)
res = pd.DataFrame(rows).round(4)
print(res.to_string(index=False))
best, base = res.loc[res["MRR rata-rata"].idxmax()], res[(res.k1 == 1.2) & (res.b == 0.75)].iloc[0]
print(f"\nTerbaik: k1={best.k1}, b={best.b}, MRR rata-rata {best['MRR rata-rata']}. Nilai bawaan (1.2; 0.75): {base['MRR rata-rata']}.")
print(f"Selisih terbaik dan bawaan: {best['MRR rata-rata'] - base['MRR rata-rata']:.4f}")
Path("program1_leksikal/hasil").mkdir(parents=True, exist_ok=True)
res.to_csv("program1_leksikal/hasil/parameter_bm25.csv", index=False)
