"""Program 1: antarmuka pencarian TF-IDF / BM25 (pengganti web Laravel + React).

  streamlit run program1_leksikal/app.py -- --data data/database.sqlite
"""
import argparse
import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ir_common.corpus import load_corpus  # noqa: E402
from ir_common.ui import run_search_page, show_report  # noqa: E402
from program1_leksikal.engine import METHODS, LexicalEngine  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.environ.get("MSE_DATA"))
ap.add_argument("--table", default=os.environ.get("MSE_TABLE", "theses"))
ap.add_argument("--stemmer", default=os.environ.get("MSE_STEMMER", "none"))
ap.add_argument("--limit", type=int, default=int(os.environ["MSE_LIMIT"]) if os.environ.get("MSE_LIMIT") else None)
args, _ = ap.parse_known_args()

st.set_page_config(page_title="Pencarian Skripsi: leksikal", layout="centered")
if not args.data:
    st.error("Berikan korpus: `streamlit run program1_leksikal/app.py -- --data <file>`")
    st.stop()


@st.cache_resource(show_spinner="Membangun indeks...")
def load(data, table, stemmer, limit):
    return LexicalEngine(load_corpus(data, table, limit=limit), stemmer)


engine = load(args.data, args.table, args.stemmer, args.limit)
st.caption(f"Program 1 · TF-IDF dan BM25 · stemmer: {args.stemmer}")
tab_search, tab_eval = st.tabs(["Pencarian", "Hasil evaluasi"])
with tab_search:
    run_search_page(engine.df, {m: (lambda q, k, m=m: engine.search(q, m, k)) for m in METHODS}, engine.similar, engine.suggest)
with tab_eval:
    show_report(ROOT / "program1_leksikal" / "hasil" / "laporan_evaluasi.md")
