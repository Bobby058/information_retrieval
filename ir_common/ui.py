"""Komponen Streamlit bersama. Tampilan meniru web lama: katalog perpustakaan (kertas, tinta, hijau, serif)."""
from __future__ import annotations

import html
import re

import pandas as pd
import streamlit as st

from .textutil import highlight

CSS = """<style>
.hero .t{font:600 clamp(1.6rem,4vw,2.2rem)/1.25 Georgia,'Times New Roman',serif;margin:.5rem 0 1rem}
.entry{display:flex;gap:1rem;padding:1rem 0 .4rem;border-top:1px solid #cdcbc0}
.entry .yr{flex:0 0 3.2rem;color:#4c5851;font-size:.9rem;padding-top:.2rem}
.entry .ttl{font:600 1.15rem/1.35 Georgia,'Times New Roman',serif;margin:0 0 .2rem}
.entry .meta{color:#4c5851;font-size:.875rem;margin:0 0 .4rem}
.entry .snip{margin:0;line-height:1.55}
mark{background:#f5d977;color:inherit}
.count{color:#4c5851}
.entry a{color:#14503c}
.entry,.entry+div{margin-bottom:0}
</style>"""
EXAMPLES = ["klasifikasi sentimen media sosial", "penggolongan opini pengguna", "plant disease detection", "kecerdasan buatan untuk kesehatan"]


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_filters(df: pd.DataFrame):
    with st.sidebar:
        st.header("Filter")
        sel_year = sel_prog = None
        if "year" in df and df["year"].notna().any():
            years = pd.to_numeric(df["year"], errors="coerce").dropna().astype(int)
            if len(years) and years.min() < years.max():
                sel_year = st.slider("Tahun", int(years.min()), int(years.max()), (int(years.min()), int(years.max())))
        if "program" in df and df["program"].astype(str).str.len().gt(0).any():
            progs = sorted(p for p in df["program"].dropna().astype(str).unique() if p)
            sel_prog = st.multiselect("Program studi", progs, placeholder="Semua program studi")
    return sel_year, sel_prog


def apply_filters(res: pd.DataFrame, sel_year, sel_prog) -> pd.DataFrame:
    if sel_year and "year" in res:
        y = pd.to_numeric(res["year"], errors="coerce")
        res = res[(y >= sel_year[0]) & (y <= sel_year[1])]
    if sel_prog:
        res = res[res["program"].astype(str).isin(sel_prog)]
    return res


def _source_url(raw) -> str | None:
    u = str(raw or "").strip()
    if u.startswith("10."):
        u = "https://doi.org/" + u
    return html.escape(u, quote=True) if u.lower().startswith(("http://", "https://")) else None


def _snippet(text: str, query: str, n: int = 300) -> str:
    """Potongan abstrak yang memuat kata kueri pertama yang cocok, supaya sorotan terlihat."""
    if len(text) <= n:
        return text
    low = text.lower()
    hits = [i for t in re.findall(r"[^\W_]+", query.lower()) if len(t) > 2 and (i := low.find(t)) >= 0]
    start = max(0, min(hits) - 60) if hits else 0
    if start:
        start = text.rfind(" ", 0, start) + 1
    chunk = text[start:start + n].rsplit(" ", 1)[0]
    return ("... " if start else "") + chunk + " ..."


def render_results(res: pd.DataFrame, query: str, similar_fn, key: str):
    """Entri katalog: tahun di kiri, judul serif, penulis dan prodi, cuplikan abstrak bersorot."""
    for _, r in res.iterrows():
        yr = str(r.get("year", "")) if str(r.get("year", "")) not in ("nan", "None") else ""
        meta = " · ".join(html.escape(str(r[c])) for c in ("program",) if c in r and str(r[c]) not in ("", "nan", "None"))
        abstract = r.get("abstract", "") or ""
        link = _source_url(r.get("url"))
        st.markdown(
            f'<div class="entry"><div class="yr">{html.escape(yr[:4])}</div><div>'
            f'<div class="ttl">{highlight(r["title"], query)}</div>'
            + (f'<p class="meta">{meta}</p>' if meta else "")
            + (f'<p class="snip">{highlight(_snippet(abstract, query), query)}</p>' if abstract else "")
            + (f'<p class="meta"><a href="{link}" target="_blank" rel="noopener noreferrer">Buka sumber asli (tab baru)</a></p>' if link else "")
            + "</div></div>", unsafe_allow_html=True)
        if abstract and len(abstract) > 300:
            with st.expander("Abstrak lengkap"):
                st.markdown(highlight(abstract, query), unsafe_allow_html=True)
        with st.expander("Karya serupa"):
            for _, s in similar_fn(r["doc_id"], 5).iterrows():
                st.markdown(f"- {s['title']}  _(kemiripan {s['skor']:.2f})_")


def _set_query(q: str):
    st.session_state["q_input"] = q


def search_box(placeholder: str = "Ketik topik, kata kunci, atau judul") -> str:
    """Kotak cari dengan tombol: Enter atau klik 'Cari'. Contoh kueri muncul saat kosong."""
    with st.form("cari", border=False):
        c1, c2 = st.columns([5, 1])
        c1.text_input("Kueri", key="q_input", label_visibility="collapsed", placeholder=placeholder)
        c2.form_submit_button("Cari", use_container_width=True, type="primary")
    q = st.session_state.get("q_input", "").strip()
    if not q:
        st.caption("Coba salah satu contoh:")
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            cols[i % 2].button(ex, key=f"ex{i}", on_click=_set_query, args=(ex,), use_container_width=True)
    return q


def run_search_page(df: pd.DataFrame, searchers: dict, similar_fn, suggest_fn=None):
    """Halaman pencarian lengkap. searchers: {nama: fungsi (kueri, k) -> DataFrame ber-kolom skor}."""
    inject_css()
    st.markdown('<div class="hero"><div class="t">Cari penelitian terdahulu sebelum memilih topik</div></div>', unsafe_allow_html=True)
    q = search_box()
    sel_year, sel_prog = sidebar_filters(df)
    if not q:
        years = pd.to_numeric(df.get("year"), errors="coerce").dropna() if "year" in df else pd.Series(dtype=float)
        span = f", tahun {int(years.min())} sampai {int(years.max())}" if len(years) else ""
        st.markdown(f'<p class="count">{len(df):,} karya dalam koleksi{span}.</p>'.replace(",", "."), unsafe_allow_html=True)
        return
    method = st.radio("Metode", list(searchers), horizontal=True) if len(searchers) > 1 else next(iter(searchers))
    if suggest_fn and (sug := suggest_fn(q)):
        st.button(f"Maksud Anda: {sug}?", on_click=_set_query, args=(sug,))
    res = apply_filters(searchers[method](q, 200), sel_year, sel_prog)
    sort = st.selectbox("Urutkan", ["Paling relevan", "Terbaru", "Terlama"]) if "year" in res else "Paling relevan"
    if sort != "Paling relevan":
        res = res.assign(_y=pd.to_numeric(res["year"], errors="coerce")).sort_values("_y", ascending=sort == "Terlama")
    sig = (q, method, sel_year, tuple(sel_prog or ()), sort)
    if st.session_state.get("sig") != sig:
        st.session_state["sig"], st.session_state["n_show"] = sig, 10
    n_show = st.session_state["n_show"]
    st.markdown(f'<p class="count"><b>{len(res):,}</b> karya untuk "{html.escape(q)}"</p>'.replace(",", "."), unsafe_allow_html=True)
    if res.empty:
        st.info("Tidak ada hasil. Coba kata kunci lain atau longgarkan filter.")
        return
    render_results(res.head(n_show), q, similar_fn, method)
    if len(res) > n_show:
        st.button(f"Tampilkan 10 lagi ({n_show} dari {len(res)})", on_click=lambda: st.session_state.update(n_show=n_show + 10))


def show_report(path):
    if path.exists():
        st.markdown(path.read_text(encoding="utf-8"))
    else:
        st.info("Belum ada hasil evaluasi. Jalankan skrip evaluate.py program ini.")
