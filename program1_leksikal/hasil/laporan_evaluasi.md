# Laporan evaluasi: Program 1 (leksikal)

- Dokumen: 4921; seed: 42
- Known-item search dengan kueri sintetis (satu dokumen relevan per kueri), kecuali skenario M yang memakai penilaian manual.

## A. Judul dipotong separuh (indeks judul+abstrak)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.905 | 0.995 | 0.945 | 0.957 | 0.995 |
| BM25 | 0.955 | 1.0 | 0.975 | 0.981 | 1.0 |

## B. Lima kata dari abstrak (indeks judul+abstrak)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.85 | 0.995 | 0.894 | 0.918 | 0.995 |
| BM25 | 0.975 | 1.0 | 0.986 | 0.989 | 1.0 |

## C. Judul utuh sebagai kueri, indeks hanya abstrak (celah kosakata alami)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.905 | 0.985 | 0.94 | 0.951 | 0.985 |
| BM25 | 0.915 | 0.98 | 0.944 | 0.953 | 0.98 |

## S. Judul dengan kata diganti sinonim (kosakata berbeda, kamus buatan tangan), n=200

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.965 | 1.0 | 0.981 | 0.986 | 1.0 |
| BM25 | 0.965 | 1.0 | 0.982 | 0.986 | 1.0 |

## E. Judul dengan kata diganti padanan Inggris (campur ID-EN, kamus buatan tangan), n=200

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.985 | 1.0 | 0.992 | 0.994 | 1.0 |
| BM25 | 0.99 | 1.0 | 0.995 | 0.996 | 1.0 |


## Metrik per tingkat overlap kata (kueri sintetis)

| bucket | metode | n_kueri | sukses10 | mrr |
|---|---|---|---|---|
| tinggi (>2/3) | TF-IDF | 940 | 0.998 | 0.958 |
| tinggi (>2/3) | BM25 | 940 | 1.0 | 0.986 |
| sedang (1/3-2/3) | TF-IDF | 56 | 1.0 | 0.89 |
| sedang (1/3-2/3) | BM25 | 56 | 1.0 | 0.89 |
| rendah (<=1/3) | TF-IDF | 4 | 0.25 | 0.031 |
| rendah (<=1/3) | BM25 | 4 | 0.0 | 0.0 |

