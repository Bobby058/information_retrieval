import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ir_common.corpus import load_corpus
from ir_common.evaluation import metrics, paired_permutation, synthetic_queries
from ir_common.preprocess import Preprocessor
from ir_common.textutil import highlight
from program1_leksikal.engine import LexicalEngine
from program2_dense.engine import DenseEngine

DOCS = [
    ("Klasifikasi sentimen ulasan film menggunakan naive bayes", "Penelitian ini mengklasifikasikan opini pengguna terhadap film dengan algoritma naive bayes."),
    ("Sistem pakar diagnosis penyakit padi", "Aplikasi berbasis aturan untuk mendiagnosis hama dan penyakit tanaman padi."),
    ("Rancang bangun aplikasi presensi mahasiswa berbasis QR code", "Sistem absensi kuliah memakai kode QR dan aplikasi android."),
    ("Prediksi harga saham dengan LSTM", "Model jaringan syaraf tiruan untuk meramalkan harga saham harian."),
    ("Deteksi hoaks berita online dengan TF-IDF dan SVM", "Klasifikasi berita palsu menggunakan fitur TF-IDF."),
    ("Analisis kepuasan pengguna e-learning", "Survei kepuasan mahasiswa terhadap platform pembelajaran daring."),
]


@pytest.fixture(scope="module")
def df():
    d = pd.DataFrame(DOCS, columns=["title", "abstract"])
    d.insert(0, "doc_id", range(len(d)))
    return d


@pytest.fixture(scope="module")
def lex(df):
    return LexicalEngine(df)


@pytest.fixture(scope="module")
def dense(df):
    return DenseEngine(df, encoder="hashing")


def test_preprocess():
    p = Preprocessor()
    assert p("Penelitian ini membahas Sistem 2024 dan the model") == ["membahas", "sistem", "model"]
    assert Preprocessor("light")("pengolahan") != ["pengolahan"]


def test_bm25_finds_exact_terms(lex):
    idx, scores = lex.retrievers["BM25"].search("diagnosis penyakit padi", 3)
    assert idx[0] == 1 and scores[0] > 0


def test_tfidf_unmatched_query_returns_nothing(lex):
    idx, _ = lex.retrievers["TF-IDF"].search("zzzzqqqq", 3)
    assert len(idx) == 0


def test_dense_faiss_ranks_self_first(dense):
    idx, scores = dense.dense.search("Prediksi harga saham dengan LSTM", 3)
    assert idx[0] == 3 and 0.5 < scores[0] <= 1.0001


def test_metrics():
    m = metrics([4, 2, 9], {2})
    assert m["sukses@1"] == 0 and m["sukses@10"] == 1 and m["mrr"] == 0.5
    assert m["ndcg@10"] == pytest.approx(1 / np.log2(3))
    assert metrics([1, 2], {7})["mrr"] == 0.0


def test_permutation_test():
    a = np.ones(50)
    b = np.zeros(50)
    assert paired_permutation(a, b) < 0.01
    assert paired_permutation(a, a) == 1.0


def test_synthetic_queries_have_ground_truth(df):
    pre = Preprocessor()
    q = synthetic_queries(df, pre, "abstrak_5kata", 3, seed=1)
    for _, r in q.iterrows():
        assert len(r["query"].split()) == 5 and len(r["relevant"]) == 1


def test_loader_sqlite_and_alias(tmp_path):
    p = tmp_path / "x.sqlite"
    with sqlite3.connect(p) as con:
        con.execute("CREATE TABLE theses (id INTEGER, title TEXT, abstract TEXT)")
        con.executemany("INSERT INTO theses VALUES (?,?,?)", [(1, "A judul", "abs"), (2, "A judul", "abs"), (3, "B", None)])
    d = load_corpus(p)
    assert len(d) == 2 and list(d["doc_id"]) == [0, 1]
    csv = tmp_path / "y.csv"
    pd.DataFrame({"judul_skripsi": ["Satu"], "ringkasan": ["dua"]}).to_csv(csv, index=False)
    assert load_corpus(csv, mapping={"title": "judul_skripsi", "abstract": "ringkasan"}).loc[0, "title"] == "Satu"
    with pytest.raises(KeyError):
        load_corpus(tmp_path / "z.csv" if False else _bad_csv(tmp_path))


def _bad_csv(tmp_path):
    p = tmp_path / "bad.csv"
    pd.DataFrame({"foo": [1]}).to_csv(p, index=False)
    return p


def test_similar_and_suggest(lex, dense):
    assert 1 not in list(lex.similar(1, 3)["doc_id"]) and len(lex.similar(1, 3)) == 3
    assert 3 not in list(dense.similar(3, 3)["doc_id"]) and len(dense.similar(3, 3)) == 3
    assert lex.suggest("diagnosiss penyakit padi") == "diagnosis penyakit padi"
    assert lex.suggest("diagnosis penyakit padi") is None


def test_highlight_escapes_html():
    out = highlight("<script>x</script> sentimen film", "sentimen")
    assert "<script>" not in out and "<mark>sentimen</mark>" in out


def test_synonym_queries_differ_from_title():
    d = pd.DataFrame([("Klasifikasi sentimen ulasan aplikasi pengguna", "x y z"),
                      ("Prediksi harga saham dengan sistem pakar", "x y z")] * 1, columns=["title", "abstract"])
    d.insert(0, "doc_id", range(len(d)))
    q = synthetic_queries(d, Preprocessor(), "sinonim", 5, seed=1)
    assert len(q) == 2 and all("penggolongan" in x or "peramalan" in x for x in q["query"])
    e = synthetic_queries(d, Preprocessor(), "inggris_kamus", 5, seed=1)
    assert any("classification" in x for x in e["query"])
