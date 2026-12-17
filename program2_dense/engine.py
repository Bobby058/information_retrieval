"""Program 2: dense retrieval (sentence embedding + indeks vektor FAISS)."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ir_common.corpus import doc_text  # noqa: E402
from ir_common.preprocess import Preprocessor  # noqa: E402
from program2_dense.dense import DenseRetriever, make_encoder  # noqa: E402

METHODS = ["Dense"]


class DenseEngine:
    def __init__(self, df: pd.DataFrame, encoder="intfloat/multilingual-e5-small", view: str = "full", cache_dir=None):
        self.df = df
        texts = [doc_text(r, view) for _, r in df.iterrows()]
        enc = make_encoder(encoder) if isinstance(encoder, str) else encoder
        self.dense = DenseRetriever(enc, cache_dir, tag=view).fit(texts)
        self.searchers = {"Dense": self.dense.search}
        # tokenizer hanya dipakai untuk mengukur overlap kata pada analisis kosakata, bukan untuk pencarian
        self.pre = Preprocessor("none")
        self.doc_tokens = [set(self.pre(t)) for t in texts]
        self.encoder_name = enc.name

    def search(self, query: str, k: int = 10) -> pd.DataFrame:
        idx, scores = self.dense.search(query, k)
        out = self.df.iloc[[int(i) for i in idx]].copy()
        out["skor"] = [float(s) for s in scores]
        return out

    def similar(self, doc_id: int, k: int = 5) -> pd.DataFrame:
        """Karya serupa: tetangga terdekat di indeks FAISS."""
        vec = self.dense.index.reconstruct(int(doc_id)).reshape(1, -1)
        scores, idx = self.dense.index.search(vec, k + 1)
        keep = [(int(i), float(s)) for i, s in zip(idx[0], scores[0]) if int(i) != int(doc_id)][:k]
        out = self.df.iloc[[i for i, _ in keep]].copy()
        out["skor"] = [s for _, s in keep]
        return out
