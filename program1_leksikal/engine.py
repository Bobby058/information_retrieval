"""Program 1: mesin pencari leksikal (TF-IDF dan BM25). Pengganti web Laravel + React."""
from __future__ import annotations

import difflib
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ir_common.corpus import doc_text  # noqa: E402
from ir_common.preprocess import Preprocessor  # noqa: E402
from program1_leksikal.lexical import BM25Retriever, TfidfRetriever  # noqa: E402

METHODS = ["BM25", "TF-IDF"]


class LexicalEngine:
    def __init__(self, df: pd.DataFrame, stemmer: str = "none", view: str = "full"):
        self.df = df
        self.pre = Preprocessor(stemmer=stemmer)
        texts = [doc_text(r, view) for _, r in df.iterrows()]
        self.retrievers = {"TF-IDF": TfidfRetriever(self.pre).fit(texts), "BM25": BM25Retriever(self.pre).fit(texts)}
        self.searchers = {m: r.search for m, r in self.retrievers.items()}
        self.doc_tokens = [set(self.pre(t)) for t in texts]

    def search(self, query: str, method: str = "BM25", k: int = 10) -> pd.DataFrame:
        idx, scores = self.retrievers[method].search(query, k)
        out = self.df.iloc[[int(i) for i in idx]].copy()
        out["skor"] = [float(s) for s in scores]
        return out

    def suggest(self, query: str) -> str | None:
        """Saran ejaan: kata yang tidak ada di kosakata diganti kata terdekat (difflib)."""
        vocab = self.retrievers["BM25"].vec.vocabulary_
        words, changed = query.split(), False
        for i, w in enumerate(words):
            t = w.lower()
            if t not in vocab and len(t) > 3 and self.pre(t):
                m = difflib.get_close_matches(t, vocab.keys(), n=1, cutoff=0.8)
                if m:
                    words[i], changed = m[0], True
        return " ".join(words) if changed else None

    def similar(self, doc_id: int, k: int = 5) -> pd.DataFrame:
        """Karya serupa: cosine antar vektor TF-IDF."""
        X = self.retrievers["TF-IDF"].X
        sims = (X @ X[int(doc_id)].T).toarray().ravel()
        sims[int(doc_id)] = -1
        top = sims.argsort()[::-1][:k]
        out = self.df.iloc[top].copy()
        out["skor"] = sims[top]
        return out
