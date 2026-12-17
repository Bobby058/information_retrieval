"""Membandingkan Program 1 (TF-IDF/BM25) dengan Program 2 (Dense + FAISS) dari hasil evaluasi masing-masing.

Jalankan setelah kedua evaluate.py selesai dengan --data, --n, --seed, dan --limit yang SAMA:
  python bandingkan.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from ir_common.evaluation import overlap_buckets, paired_permutation, summarize, wins_losses  # noqa: E402
from ir_common.runner import md  # noqa: E402

p1 = ROOT / "program1_leksikal" / "hasil" / "per_kueri.csv"
p2 = ROOT / "program2_dense" / "hasil" / "per_kueri.csv"
for p in (p1, p2):
    if not p.exists():
        sys.exit(f"Belum ada {p}. Jalankan evaluate.py program tersebut dulu.")

a, b = pd.read_csv(p1), pd.read_csv(p2)
# pastikan kueri identik di kedua program
ka = a.drop_duplicates(["skenario", "qid"]).set_index(["skenario", "qid"])["query"]
kb = b.drop_duplicates(["skenario", "qid"]).set_index(["skenario", "qid"])["query"]
if not ka.equals(kb):
    sys.exit("Kumpulan kueri berbeda. Ulangi kedua evaluasi dengan --data, --n, --seed, --limit yang sama.")

allq = pd.concat([a, b[b["metode"] != "BM25"]])
rep = ["# Perbandingan leksikal vs dense\n",
       "Kueri identik di kedua program. Uji: permutasi berpasangan 10.000 kali pada MRR per kueri.\n"]
for sc, g in allq.groupby("skenario"):
    g = g.copy()
    g["qid"] = g["qid"].astype(int)
    rep += [f"## Skenario {sc} (n={g['qid'].nunique()})\n", md(summarize(g))]
    mrr = g.pivot(index="qid", columns="metode", values="mrr")
    tests = [{"pasangan": f"{x} vs {y}", "selisih MRR": round(mrr[x].mean() - mrr[y].mean(), 3),
              "p": round(paired_permutation(mrr[x].values, mrr[y].values), 4)}
             for x, y in [("Dense", "BM25"), ("Dense", "TF-IDF"), ("BM25", "TF-IDF")]]
    rep += ["\n", md(pd.DataFrame(tests), index=False)]
    dw, bw = wins_losses(g, "Dense", "BM25")
    rep += ["\nKueri tempat Dense jauh lebih baik dari BM25:\n", md(dw, index=False) if len(dw) else "_tidak ada_\n",
            "\nKueri tempat BM25 jauh lebih baik dari Dense:\n", md(bw, index=False) if len(bw) else "_tidak ada_\n"]
syn = allq[allq["skenario"] != "M"]
rep += ["## Kesenjangan kosakata: metrik per tingkat overlap kata (semua kueri sintetis)\n", md(overlap_buckets(syn), index=False)]
(ROOT / "laporan_perbandingan.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
print("Ditulis: laporan_perbandingan.md")
