"""Evaluasi: metrik, kueri sintetis known-item, kueri manual berqrels, uji permutasi, bucket tumpang-tindih kata."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

K = 10


def metrics(ranked: list[int], relevant: set[int]) -> dict:
    """Metrik satu kueri. `relevant` boleh berisi lebih dari satu dokumen (biner)."""
    hits = [1 if d in relevant else 0 for d in ranked[:K]]
    first = next((i + 1 for i, h in enumerate(hits) if h), None)
    dcg = sum(h / math.log2(i + 2) for i, h in enumerate(hits))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), K)))
    return {
        "sukses@1": float(hits[:1] == [1]),
        "sukses@10": float(first is not None),
        "mrr": 1.0 / first if first else 0.0,
        "ndcg@10": dcg / idcg if idcg else 0.0,
        "recall@10": sum(hits) / len(relevant) if relevant else 0.0,
        "rank": first if first else np.nan,
    }


# ---------------------------------------------------------------- kueri sintetis
def synthetic_queries(df: pd.DataFrame, pre, kind: str, n: int, seed: int) -> pd.DataFrame:
    """kind:
      judul_setengah : judul dengan separuh kata dibuang (urutan dipertahankan)
      abstrak_5kata  : 5 kata isi acak dari abstrak
      judul_penuh    : judul utuh (dipakai bersama indeks 'abstrak saja' agar ada celah kosakata)
      sinonim        : judul dengan kata kamus diganti sinonim Indonesia (kosakata sengaja berbeda)
      inggris_kamus  : judul dengan kata kamus diganti padanan Inggris (campur Indonesia-Inggris)
      judul_en       : judul bahasa Inggris (lintas bahasa; butuh kolom title_en)
    Dokumen relevan satu-satunya = dokumen sumber kueri (known-item search).
    """
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(df))
    rows = []
    for i in order:
        r = df.iloc[int(i)]
        if kind == "judul_setengah":
            words = pre(r["title"])
            if len(words) < 4:
                continue
            keep = sorted(rng.choice(len(words), size=max(2, len(words) // 2), replace=False))
            q = " ".join(words[j] for j in keep)
        elif kind == "abstrak_5kata":
            words = sorted(set(pre(r.get("abstract", ""))))
            if len(words) < 8:
                continue
            q = " ".join(rng.choice(words, size=5, replace=False))
        elif kind == "judul_penuh":
            if not r.get("abstract"):
                continue
            q = r["title"]
        elif kind in ("sinonim", "inggris_kamus"):
            from .sinonim import KAMUS
            words = pre(r["title"])
            col = 0 if kind == "sinonim" else 1
            swapped = [(KAMUS[w][col] if w in KAMUS and KAMUS[w][col] else None) for w in words]
            n_swap = sum(x is not None for x in swapped)
            if len(words) < 3 or n_swap < (1 if kind == "sinonim" else 2):
                continue
            q = " ".join(x if x else w for x, w in zip(swapped, words))
        elif kind == "judul_en":
            if not r.get("title_en"):
                continue
            q = r["title_en"]
        else:
            raise ValueError(kind)
        rows.append({"query": q, "relevant": {int(r["doc_id"])}})
        if len(rows) >= n:
            break
    return pd.DataFrame(rows)


def manual_queries(path: str | Path, df: pd.DataFrame) -> pd.DataFrame:
    """CSV: kolom query, relevant_title, tipe. Satu kueri boleh punya beberapa baris (beberapa dokumen relevan)."""
    m = pd.read_csv(path)
    title_to_id = {t.strip().lower(): int(i) for t, i in zip(df["title"], df["doc_id"])}
    rows, missing = {}, []
    for _, r in m.iterrows():
        if not isinstance(r.get("query"), str) or not isinstance(r.get("relevant_title"), str):
            continue
        d = title_to_id.get(r["relevant_title"].strip().lower())
        if d is None:
            missing.append(r["relevant_title"])
            continue
        e = rows.setdefault(r["query"], {"query": r["query"], "relevant": set(), "tipe": r.get("tipe", "")})
        e["relevant"].add(d)
    if missing:
        print(f"[peringatan] {len(missing)} judul relevan tidak ditemukan di korpus, dilewati: {missing[:3]}")
    return pd.DataFrame(list(rows.values()))


# ---------------------------------------------------------------- menjalankan
def overlap_ratio(query_terms: list[str], doc_terms: set[str]) -> float:
    q = set(query_terms)
    return len(q & doc_terms) / len(q) if q else 0.0


def run_queries(queries: pd.DataFrame, searchers: dict, pre, doc_tokens: list[set]) -> pd.DataFrame:
    """searchers: {nama metode: fungsi (kueri, k) -> (indeks, skor)}."""
    rows = []
    for qi, q in queries.iterrows():
        rel = q["relevant"]
        ov = float(np.mean([overlap_ratio(pre(q["query"]), doc_tokens[d]) for d in rel]))
        for m, fn in searchers.items():
            idx, _ = fn(q["query"], K)
            rows.append({"qid": qi, "query": q["query"], "metode": m, "overlap": ov,
                         **metrics([int(i) for i in idx], rel)})
    return pd.DataFrame(rows)


def summarize(per_query: pd.DataFrame) -> pd.DataFrame:
    cols = ["sukses@1", "sukses@10", "mrr", "ndcg@10", "recall@10"]
    return per_query.groupby("metode", sort=False)[cols].mean().round(3)


def overlap_buckets(per_query: pd.DataFrame) -> pd.DataFrame:
    """Metrik per bucket tumpang-tindih kata kueri dengan dokumen target (proksi kesenjangan kosakata)."""
    bins = [-0.01, 0.34, 0.67, 1.0]
    labels = ["rendah (<=1/3)", "sedang (1/3-2/3)", "tinggi (>2/3)"]
    d = per_query.copy()
    d["bucket"] = pd.cut(d["overlap"], bins=bins, labels=labels)
    g = d.groupby(["bucket", "metode"], observed=True, sort=False)
    out = g.agg(n_kueri=("qid", "size"), sukses10=("sukses@10", "mean"), mrr=("mrr", "mean")).round(3)
    return out.reset_index()


def paired_permutation(a: np.ndarray, b: np.ndarray, n: int = 10000, seed: int = 0) -> float:
    """Uji permutasi berpasangan (sign-flip) dua sisi atas selisih rata-rata per kueri."""
    diff = np.asarray(a, float) - np.asarray(b, float)
    obs = abs(diff.mean())
    if np.allclose(diff, 0):
        return 1.0
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n, len(diff)))
    perm = np.abs((signs * diff).mean(axis=1))
    return float((np.sum(perm >= obs - 1e-12) + 1) / (n + 1))


def wins_losses(per_query: pd.DataFrame, a: str, b: str, top: int = 5):
    """Kueri tempat metode a jauh lebih baik dari b (selisih peringkat), dan sebaliknya."""
    pv = per_query.pivot(index="qid", columns="metode", values="rank")
    qtext = per_query.drop_duplicates("qid").set_index("qid")["query"]
    ov = per_query.drop_duplicates("qid").set_index("qid")["overlap"]
    big = 1000.0  # tidak ditemukan di top-10 dianggap sangat buruk
    ra, rb = pv[a].fillna(big), pv[b].fillna(big)
    d = (rb - ra)
    def pick(s):
        return pd.DataFrame({"kueri": qtext[s.index], f"peringkat {a}": pv.loc[s.index, a],
                             f"peringkat {b}": pv.loc[s.index, b], "overlap": ov[s.index].round(2)})
    return pick(d[d > 0].sort_values(ascending=False).head(top)), pick(d[d < 0].sort_values().head(top))
