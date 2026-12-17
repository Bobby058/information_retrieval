"""Alur evaluasi bersama untuk kedua program. Setiap program hanya menyediakan `make_engine(df, view)`.

Engine wajib punya: .searchers (dict nama -> fungsi (kueri, k) -> (indeks, skor)), .doc_tokens, .pre
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from .corpus import load_corpus
from .evaluation import (manual_queries, overlap_buckets, paired_permutation, run_queries, summarize,
                         synthetic_queries, wins_losses)
from .preprocess import Preprocessor


def md(df: pd.DataFrame, index: bool = True) -> str:
    d = df.reset_index() if index else df
    head = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return head + "".join("| " + " | ".join(str(v) for v in row) + " |\n" for row in d.itertuples(index=False))


def base_parser(description: str) -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=description)
    ap.add_argument("--data", required=True, help="CSV/TSV/JSON/JSONL/parquet atau SQLite (tabel theses)")
    ap.add_argument("--table", default="theses")
    ap.add_argument("--col", action="append", help="pemetaan kolom, mis. title=judul_skripsi")
    ap.add_argument("--limit", type=int, default=None, help="pakai N dokumen pertama saja (uji cepat)")
    ap.add_argument("--n", type=int, default=200, help="jumlah kueri sintetis per skenario")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--manual", help="CSV kueri manual berqrels (lihat data/queries_manual_template.csv)")
    ap.add_argument("--out", default=None, help="folder keluaran (default: hasil/ di folder program)")
    return ap


def parse_cols(items):
    return dict(it.split("=", 1) for it in (items or []))


def scenarios(df, n, seed, manual):
    """Daftar (kode, judul, view indeks, kueri). Kueri dibuat dengan stemmer 'none' agar identik di kedua program."""
    pre = Preprocessor("none")
    has_abs = (df["abstract"] != "").any()
    has_en = "title_en" in df and (df["title_en"] != "").any()
    out = [("A", "A. Judul dipotong separuh (indeks judul+abstrak)", "full", synthetic_queries(df, pre, "judul_setengah", n, seed))]
    if has_abs:
        out += [("B", "B. Lima kata dari abstrak (indeks judul+abstrak)", "full", synthetic_queries(df, pre, "abstrak_5kata", n, seed)),
                ("C", "C. Judul utuh sebagai kueri, indeks hanya abstrak (celah kosakata alami)", "abstract",
                 synthetic_queries(df, pre, "judul_penuh", n, seed))]
    if has_en:
        out.append(("D", "D. Judul bahasa Inggris sebagai kueri, korpus Indonesia (lintas bahasa)", "full",
                    synthetic_queries(df, pre, "judul_en", n, seed)))
    for code, title, kind in [("S", "S. Judul dengan kata diganti sinonim (kosakata berbeda, kamus buatan tangan)", "sinonim"),
                              ("E", "E. Judul dengan kata diganti padanan Inggris (campur ID-EN, kamus buatan tangan)", "inggris_kamus")]:
        sq = synthetic_queries(df, pre, kind, n, seed)
        if len(sq) >= 20:
            out.append((code, f"{title}, n={len(sq)}", "full", sq))
    if manual:
        mq = manual_queries(manual, df)
        if len(mq):
            out.append(("M", f"M. Kueri manual berqrels ({len(mq)} kueri)", "full", mq))
    return [x for x in out if len(x[3])]


def evaluate_program(a, make_engine, program_name: str, default_out: Path):
    out = Path(a.out) if a.out else default_out
    out.mkdir(parents=True, exist_ok=True)
    df = load_corpus(a.data, a.table, parse_cols(a.col), a.limit)
    print(f"Korpus: {len(df)} dokumen")
    engines, all_pq = {}, []
    report = [f"# Laporan evaluasi: {program_name}\n", f"- Dokumen: {len(df)}; seed: {a.seed}",
              "- Known-item search dengan kueri sintetis (satu dokumen relevan per kueri), kecuali skenario M "
              "yang memakai penilaian manual.\n"]
    for code, title, view, q in scenarios(df, a.n, a.seed, a.manual):
        if view not in engines:
            t0 = time.time()
            engines[view] = make_engine(df, view)
            print(f"Indeks '{view}' siap ({time.time() - t0:.1f} dtk)")
        e = engines[view]
        pq = run_queries(q, e.searchers, e.pre, e.doc_tokens)
        pq["skenario"] = code
        all_pq.append(pq)
        s = summarize(pq)
        print(f"\n== {title} (n={len(q)}) ==\n{s}")
        report += [f"## {title}\n", f"Jumlah kueri: {len(q)}\n", md(s)]
    big = pd.concat(all_pq)
    big.to_csv(out / "per_kueri.csv", index=False)
    pd.concat({t: summarize(p) for t, p in big.groupby("skenario")}, names=["skenario"]).to_csv(out / "ringkasan.csv")
    report += ["\n## Metrik per tingkat overlap kata (kueri sintetis)\n",
               md(overlap_buckets(big[big["skenario"] != "M"]), index=False)]
    (out / "laporan_evaluasi.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"\nHasil ditulis di {out}")
