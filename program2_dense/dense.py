"""Dense retrieval: sentence embedding + indeks vektor FAISS.

Dua encoder:
  - SentenceTransformerEncoder : model sungguhan (default intfloat/multilingual-e5-small).
  - HashingEncoder             : penyulih deterministik TANPA model, hanya untuk uji offline dan
                                 pengembangan. Ia berbasis n-gram karakter sehingga BUKAN
                                 pemahaman semantik. Jangan dipakai untuk laporan hasil.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

DEFAULT_MODEL = "intfloat/multilingual-e5-small"


class SentenceTransformerEncoder:
    def __init__(self, model_name: str = DEFAULT_MODEL, batch_size: int = 64, max_seq_length: int = 256):
        from sentence_transformers import SentenceTransformer  # impor lambat, ditunda
        self.name = model_name
        self.model = SentenceTransformer(model_name)
        self.model.max_seq_length = max_seq_length
        self.batch_size = batch_size
        # keluarga E5 wajib memakai awalan "query: " dan "passage: "
        self._e5 = "e5" in model_name.lower()

    def _enc(self, texts, prefix):
        if self._e5:
            texts = [prefix + t for t in texts]
        v = self.model.encode(texts, batch_size=self.batch_size, show_progress_bar=len(texts) > 200,
                              normalize_embeddings=True, convert_to_numpy=True)
        return v.astype(np.float32)

    def encode_docs(self, texts):
        return self._enc(texts, "passage: ")

    def encode_queries(self, texts):
        return self._enc(texts, "query: ")


class HashingEncoder:
    name = "hashing-char-ngram (penyulih uji, bukan model semantik)"

    def __init__(self, dim: int = 512):
        from sklearn.feature_extraction.text import HashingVectorizer
        self.dim = dim
        self.vec = HashingVectorizer(n_features=dim, analyzer="char_wb", ngram_range=(3, 5),
                                     alternate_sign=False, norm="l2", lowercase=True)

    def _enc(self, texts):
        return self.vec.transform(list(texts)).toarray().astype(np.float32)

    encode_docs = _enc
    encode_queries = _enc


def make_encoder(kind: str):
    if kind == "hashing":
        return HashingEncoder()
    return SentenceTransformerEncoder(kind)


class DenseRetriever:
    """Embedding dokumen dinormalisasi L2, disimpan di IndexFlatIP FAISS (inner product = cosine)."""
    name = "Dense"

    def __init__(self, encoder, cache_dir: str | Path | None = None, tag: str = "full"):
        self.encoder = encoder
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.tag = tag
        self.index = None

    def _cache_path(self, texts):
        h = hashlib.sha1(("\x1f".join(texts)).encode("utf-8")).hexdigest()[:12]
        model = "".join(c if c.isalnum() else "_" for c in self.encoder.name)[:40]
        return self.cache_dir / f"emb_{model}_{self.tag}_{len(texts)}_{h}.npy"

    def fit(self, texts: list[str]):
        import faiss
        emb = None
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            p = self._cache_path(texts)
            if p.exists():
                emb = np.load(p)
        if emb is None:
            emb = self.encoder.encode_docs(texts)
            if self.cache_dir:
                np.save(p, emb)
        self.emb = np.ascontiguousarray(emb, dtype=np.float32)
        self.index = faiss.IndexFlatIP(self.emb.shape[1])
        self.index.add(self.emb)
        return self

    def search(self, query: str, k: int = 10):
        q = np.ascontiguousarray(self.encoder.encode_queries([query]), dtype=np.float32)
        scores, idx = self.index.search(q, min(k, self.index.ntotal))
        return idx[0], scores[0]
