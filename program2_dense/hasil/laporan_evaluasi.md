# Laporan evaluasi: Program 2 (dense + FAISS)

- Dokumen: 4921; seed: 42
- Known-item search dengan kueri sintetis (satu dokumen relevan per kueri), kecuali skenario M yang memakai penilaian manual.

## A. Judul dipotong separuh (indeks judul+abstrak)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| Dense | 0.825 | 0.99 | 0.894 | 0.918 | 0.99 |

## B. Lima kata dari abstrak (indeks judul+abstrak)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| Dense | 0.215 | 0.435 | 0.271 | 0.31 | 0.435 |

## C. Judul utuh sebagai kueri, indeks hanya abstrak (celah kosakata alami)

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| Dense | 0.87 | 0.985 | 0.918 | 0.935 | 0.985 |

## S. Judul dengan kata diganti sinonim (kosakata berbeda, kamus buatan tangan), n=200

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| Dense | 0.965 | 1.0 | 0.98 | 0.985 | 1.0 |

## E. Judul dengan kata diganti padanan Inggris (campur ID-EN, kamus buatan tangan), n=200

Jumlah kueri: 200

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| Dense | 0.98 | 1.0 | 0.99 | 0.993 | 1.0 |


## Metrik per tingkat overlap kata (kueri sintetis)

| bucket | metode | n_kueri | sukses10 | mrr |
|---|---|---|---|---|
| tinggi (>2/3) | Dense | 940 | 0.876 | 0.81 |
| sedang (1/3-2/3) | Dense | 56 | 0.982 | 0.83 |
| rendah (<=1/3) | Dense | 4 | 1.0 | 0.708 |

