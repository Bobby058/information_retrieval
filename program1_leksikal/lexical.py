"""Baseline leksikal: TF-IDF (cosine) dan BM25, keduanya di atas matriks jarang (sparse)."""
from __future__ import annotations

import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.preprocessing import normalize


def _topk(scores: np.ndarray, k: int):
    """Indeks dan skor top-k dari vektor skor; dokumen berskor 0 tidak dikembalikan."""
    k = min(k, scores.shape[0])
    idx = np.argpartition(-scores, k - 1)[:k]
    idx = idx[np.argsort(-scores[idx], kind="stable")]
    idx = idx[scores[idx] > 0]
    return idx, scores[idx]


class TfidfRetriever:
    name = "TF-IDF"

    def __init__(self, preprocess):
        self.vec = TfidfVectorizer(analyzer=preprocess, sublinear_tf=True)
        self.X = None

    def fit(self, texts: list[str]):
        self.X = self.vec.fit_transform(texts)  # baris sudah L2-normal
        return self

    def search(self, query: str, k: int = 10):
        q = self.vec.transform([query])
        scores = (self.X @ q.T).toarray().ravel()
        return _topk(scores, k)


class BM25Retriever:
    """BM25 Okapi: idf = ln(1 + (N - df + 0.5) / (df + 0.5)); k1 = 1.2, b = 0.75."""
    name = "BM25"

    def __init__(self, preprocess, k1: float = 1.2, b: float = 0.75):
        self.vec = CountVectorizer(analyzer=preprocess)
        self.k1, self.b = k1, b
        self.W = None

    def fit(self, texts: list[str]):
        tf = self.vec.fit_transform(texts).tocsr().astype(np.float64)
        n = tf.shape[0]
        df = np.bincount(tf.indices, minlength=tf.shape[1])
        self.idf = np.log(1.0 + (n - df + 0.5) / (df + 0.5))
        dl = np.asarray(tf.sum(axis=1)).ravel()
        avgdl = dl.mean() if dl.mean() > 0 else 1.0
        # bobot per entri: idf * tf (k1+1) / (tf + k1 (1 - b + b dl/avgdl))
        rows = np.repeat(np.arange(n), np.diff(tf.indptr))
        denom = tf.data + self.k1 * (1 - self.b + self.b * dl[rows] / avgdl)
        data = self.idf[tf.indices] * tf.data * (self.k1 + 1) / denom
        self.W = sparse.csr_matrix((data, tf.indices, tf.indptr), shape=tf.shape)
        return self

    def search(self, query: str, k: int = 10):
        q = self.vec.transform([query])
        q.data[:] = 1.0  # istilah kueri berulang tidak dihitung ganda
        scores = (self.W @ q.T).toarray().ravel()
        return _topk(scores, k)
