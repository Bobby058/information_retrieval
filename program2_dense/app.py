"""Program 2: antarmuka pencarian dense retrieval (sentence embedding + FAISS).

  streamlit run program2_dense/app.py -- --data data/database.sqlite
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
from program2_dense.engine import DenseEngine  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.environ.get("MSE_DATA"))
ap.add_argument("--table", default=os.environ.get("MSE_TABLE", "theses"))
ap.add_argument("--encoder", default=os.environ.get("MSE_ENCODER", "intfloat/multilingual-e5-small"))
ap.add_argument("--limit", type=int, default=int(os.environ["MSE_LIMIT"]) if os.environ.get("MSE_LIMIT") else None)
args, _ = ap.parse_known_args()

st.set_page_config(page_title="Pencarian Skripsi: dense", layout="centered")
if not args.data:
    st.error("Berikan korpus: `streamlit run program2_dense/app.py -- --data <file>`")
    st.stop()


@st.cache_resource(show_spinner="Menghitung embedding dan membangun indeks FAISS (pertama kali agak lama)...")
def load(data, table, encoder, limit):
    return DenseEngine(load_corpus(data, table, limit=limit), encoder, "full", ROOT / "program2_dense" / "index")


engine = load(args.data, args.table, args.encoder, args.limit)
st.caption(f"Program 2 · Dense retrieval + FAISS · encoder: {engine.encoder_name}")
tab_search, tab_eval = st.tabs(["Pencarian", "Hasil evaluasi"])
with tab_search:
    run_search_page(engine.df, {"Dense": engine.search}, engine.similar)
with tab_eval:
    show_report(ROOT / "program2_dense" / "hasil" / "laporan_evaluasi.md")
