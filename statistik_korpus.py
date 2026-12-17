"""Statistik korpus setelah praproses, untuk laporan.   python statistik_korpus.py --data data/database.sqlite"""
import argparse
import statistics
from collections import Counter

from ir_common.corpus import doc_text, load_corpus
from ir_common.preprocess import Preprocessor

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--table", default="theses")
a = ap.parse_args()
df = load_corpus(a.data, a.table)
pre = Preprocessor("none")
toks = [pre(doc_text(r)) for _, r in df.iterrows()]
lens = [len(t) for t in toks]
vocab = Counter(w for t in toks for w in t)
# heuristik kasar: dokumen dianggap berbahasa Inggris bila banyak memuat kata fungsi Inggris umum
EN = {"the", "of", "and", "in", "to", "is", "for", "with", "this", "that", "are", "on"}
en = sum(1 for _, r in df.iterrows() if sum(w in EN for w in doc_text(r).lower().split()) >= 5)
print(f"Dokumen                      : {len(df)}")
print(f"Punya abstrak                : {(df['abstract'] != '').sum()} ({(df['abstract'] != '').mean():.1%})")
print(f"Token per dokumen (setelah praproses): rata-rata {statistics.mean(lens):.1f}, median {statistics.median(lens):.0f}, min {min(lens)}, maks {max(lens)}")
print(f"Ukuran kosakata              : {len(vocab)} kata unik ({sum(1 for c in vocab.values() if c == 1)} muncul sekali)")
print(f"Perkiraan dokumen berbahasa Inggris: {en} ({en / len(df):.1%}), heuristik kata fungsi")
for c, label in (("year", "Tahun"), ("program", "Program studi")):
    if c in df and df[c].astype(str).str.len().gt(0).any():
        top = df[c].astype(str).value_counts().head(5)
        print(f"{label} terbanyak: " + "; ".join(f"{k} ({v})" for k, v in top.items()))
