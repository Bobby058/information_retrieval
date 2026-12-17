"""Pemuat korpus: CSV, TSV, JSON, JSONL, atau tabel `theses` di SQLite.

Nama kolom dipetakan otomatis lewat daftar alias. Kalau kolom Anda berbeda,
berikan pemetaan manual, misalnya  --col title=judul_skripsi --col abstract=ringkasan
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

ALIASES = {
    "title": ["title", "judul", "judul_id", "title_id", "judul_skripsi", "judul_tugas_akhir"],
    "abstract": ["abstract", "abstrak", "abstract_id", "abstrak_id", "ringkasan"],
    "title_en": ["title_en", "judul_en", "judul_inggris", "english_title", "title_english"],
    "abstract_en": ["abstract_en", "abstrak_en", "abstrak_inggris", "english_abstract", "abstract_english"],
    "keywords": ["keywords", "kata_kunci", "keyword"],
    "author": ["author", "penulis", "nama", "mahasiswa"],
    "year": ["year", "tahun"],
    "program": ["program", "program_studi", "prodi", "jurusan"],
    "url": ["url", "link", "tautan", "source_url", "uri", "handle", "doi", "link_jurnal", "url_jurnal"],
}


def _read_raw(path: Path, table: str) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix in (".sqlite", ".db", ".sqlite3"):
        with sqlite3.connect(path) as con:
            return pd.read_sql_query(f"SELECT * FROM {table}", con)
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix == ".tsv":
        return pd.read_csv(path, sep="\t")
    if suffix == ".jsonl":
        return pd.read_json(path, lines=True)
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):  # {"data": [...]} atau serupa
            data = next(v for v in data.values() if isinstance(v, list))
        return pd.DataFrame(data)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    raise ValueError(f"Format tidak dikenali: {suffix}")


def load_corpus(path: str | Path, table: str = "theses", mapping: dict[str, str] | None = None,
                limit: int | None = None) -> pd.DataFrame:
    """Kembalikan DataFrame dengan kolom baku: doc_id, title, abstract (+ kolom opsional)."""
    path = Path(path)
    raw = _read_raw(path, table)
    lower = {c.lower(): c for c in raw.columns}
    mapping = {k: v for k, v in (mapping or {}).items()}

    out = pd.DataFrame(index=raw.index)
    for std, names in ALIASES.items():
        src = mapping.get(std)
        if src is None:
            src = next((lower[n] for n in names if n in lower), None)
        if src is not None:
            if src not in raw.columns:
                raise KeyError(f"Kolom '{src}' tidak ada. Kolom tersedia: {list(raw.columns)}")
            out[std] = raw[src]

    if "title" not in out:
        raise KeyError(f"Kolom judul tidak ditemukan. Kolom tersedia: {list(raw.columns)}. "
                       "Gunakan --col title=<nama kolom>.")
    for c in out.columns:
        if c in ("title", "abstract", "title_en", "abstract_en", "keywords"):
            out[c] = out[c].fillna("").astype(str).str.strip()
    if "abstract" not in out:
        out["abstract"] = ""

    out = out[out["title"] != ""]
    out = out.drop_duplicates(subset=["title", "abstract"]).reset_index(drop=True)
    if limit:
        out = out.head(limit).copy()
    out.insert(0, "doc_id", range(len(out)))
    return out


def doc_text(row, view: str = "full") -> str:
    """Teks yang diindeks. view: full (judul + abstrak), abstract (abstrak saja), title (judul saja)."""
    title, abstract = row["title"], row.get("abstract", "")
    if view == "abstract":
        return abstract or title
    if view == "title":
        return title
    return f"{title}. {abstract}".strip()
