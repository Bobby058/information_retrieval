"""Mengukur biaya komputasi: waktu bangun indeks dan median waktu per kueri (BM25 vs Dense).

  python ukur_waktu.py --data data/database.sqlite
Catatan: waktu 'Dense bangun indeks' tidak mencakup pemuatan model dan akan cepat jika embedding sudah ada di cache.
Hapus program2_dense/index/ dulu bila ingin mengukur penghitungan embedding dari nol.
"""
import argparse
import statistics
import time
from pathlib import Path

from ir_common.corpus import load_corpus
from ir_common.evaluation import synthetic_queries
from ir_common.preprocess import Preprocessor
from program1_leksikal.engine import LexicalEngine
from program2_dense.dense import make_encoder
from program2_dense.engine import DenseEngine

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--table", default="theses")
ap.add_argument("--encoder", default="intfloat/multilingual-e5-small")
ap.add_argument("--n", type=int, default=30)
a = ap.parse_args()

df = load_corpus(a.data, a.table)
queries = list(synthetic_queries(df, Preprocessor(), "judul_setengah", a.n, 42)["query"])
t = time.perf_counter(); lex = LexicalEngine(df); t_lex = time.perf_counter() - t
enc = make_encoder(a.encoder)  # model dimuat di luar pengukuran
t = time.perf_counter(); dense = DenseEngine(df, enc, "full", Path("program2_dense/index")); t_dense = time.perf_counter() - t


def median_ms(fn):
    fn(queries[0])  # pemanasan
    ts = []
    for q in queries:
        t0 = time.perf_counter(); fn(q); ts.append((time.perf_counter() - t0) * 1000)
    return statistics.median(ts), max(ts)


print(f"Dokumen: {len(df)}, kueri uji: {len(queries)}")
print(f"Bangun indeks BM25+TF-IDF : {t_lex:.1f} dtk")
print(f"Bangun indeks Dense (embedding+FAISS): {t_dense:.1f} dtk")
for name, fn in [("BM25", lambda q: lex.search(q, "BM25", 10)), ("TF-IDF", lambda q: lex.search(q, "TF-IDF", 10)),
                 ("Dense (termasuk encode kueri)", lambda q: dense.search(q, 10))]:
    med, mx = median_ms(fn)
    print(f"Waktu kueri {name:30s}: median {med:.1f} ms, maks {mx:.1f} ms")
