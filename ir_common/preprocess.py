"""Praproses teks: case folding, tokenisasi, stopword (Indonesia dan Inggris), stemming opsional."""
from __future__ import annotations

import re
from functools import lru_cache

STOPWORDS = set("""
ada adalah adanya agar akan antara apa apakah atas atau bagi bahwa banyak beberapa belum berbagai berdasarkan
bisa dalam dan dapat dari daripada dengan di dilakukan dua guna hal hanya harus hasil hingga ia ini itu jadi jika
juga kami karena ke kepada ketika kita lain lalu lebih maka masih melakukan melalui memiliki mengenai menggunakan
menjadi menunjukkan merupakan mereka namun oleh pada para penelitian per perlu pula saat saja sangat satu sebagai
sebelum sebuah secara sedang sehingga selain selama semua serta sesuai setelah setiap suatu sudah tanpa telah tentang
terdapat terhadap tersebut tetapi tidak untuk yaitu yakni yang studi bertujuan tujuan digunakan
a an and are as at be been by for from has have in into is it its of on or that the their this to was were which with
using used study research results based paper show shows can also than these those such
""".split())

_TOKEN = re.compile(r"[^\W_]+", re.UNICODE)


def _light_stem(w: str) -> str:
    """Stemmer ringan tanpa kamus (cadangan bila Sastrawi tidak terpasang)."""
    for suf in ("nya", "kan", "lah", "kah", "an", "i"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            w = w[: -len(suf)]
            break
    for pre in ("meng", "meny", "mem", "men", "me", "peng", "peny", "pem", "pen", "pe", "ber", "ter", "di", "ke", "se"):
        if len(w) > len(pre) + 3 and w.startswith(pre):
            w = w[len(pre):]
            break
    return w


def _make_stemmer(kind: str):
    if kind == "none":
        return lambda w: w
    if kind == "sastrawi":
        try:
            from Sastrawi.Stemmer.StemmerFactory import StemmerFactory  # type: ignore
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("Sastrawi belum terpasang: pip install PySastrawi") from e
        stem = StemmerFactory().create_stemmer().stem
        return lru_cache(maxsize=None)(stem)
    if kind == "light":
        return lru_cache(maxsize=None)(_light_stem)
    raise ValueError(f"stemmer tidak dikenal: {kind}")


class Preprocessor:
    def __init__(self, stemmer: str = "none", remove_stopwords: bool = True, min_len: int = 2):
        self.stemmer_name = stemmer
        self._stem = _make_stemmer(stemmer)
        self.remove_stopwords = remove_stopwords
        self.min_len = min_len

    def __call__(self, text: str) -> list[str]:
        tokens = _TOKEN.findall(text.lower())
        out = []
        for t in tokens:
            if len(t) < self.min_len or t.isdigit():
                continue
            if self.remove_stopwords and t in STOPWORDS:
                continue
            out.append(self._stem(t))
        return out
