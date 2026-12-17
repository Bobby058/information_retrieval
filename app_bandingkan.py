"""Antarmuka gabungan: satu kueri, hasil BM25 dan Dense berdampingan (untuk demo).

  streamlit run app_bandingkan.py -- --data data/database.sqlite
"""
import argparse
import os
from pathlib import Path

import streamlit as st

from ir_common.corpus import load_corpus
from ir_common.ui import inject_css, render_results, search_box, sidebar_filters, apply_filters
from program1_leksikal.engine import LexicalEngine
from program2_dense.engine import DenseEngine

ROOT = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.environ.get("MSE_DATA"))
ap.add_argument("--encoder", default=os.environ.get("MSE_ENCODER", "intfloat/multilingual-e5-small"))
args, _ = ap.parse_known_args()
st.set_page_config(page_title="Bandingkan BM25 dan Dense", layout="wide")
if not args.data:
    st.error("Berikan korpus: `streamlit run app_bandingkan.py -- --data <file>`")
    st.stop()


@st.cache_resource(show_spinner="Membangun indeks...")
def load(data, encoder):
    df = load_corpus(data)
    return LexicalEngine(df), DenseEngine(df, encoder, "full", ROOT / "program2_dense" / "index")


lex, dense = load(args.data, args.encoder)
inject_css()
st.markdown('<div class="hero"><div class="t">BM25 dan Dense retrieval, berdampingan</div></div>', unsafe_allow_html=True)
q = search_box("Coba kueri yang kosakatanya beda dari judul, mis. penggolongan opini pengguna")
sel_year, sel_prog = sidebar_filters(lex.df)
if q:
    k = st.sidebar.slider("Jumlah hasil", 3, 20, 5)
    for col, (name, fn, sim) in zip(st.columns(2), [("BM25 (leksikal)", lambda x: lex.search(x, "BM25", 200), lex.similar),
                                                     ("Dense + FAISS", lambda x: dense.search(x, 200), dense.similar)]):
        with col:
            st.subheader(name)
            res = apply_filters(fn(q), sel_year, sel_prog).head(k)
            render_results(res, q, sim, name) if len(res) else st.info("Tidak ada hasil.")
