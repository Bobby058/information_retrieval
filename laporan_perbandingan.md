# Perbandingan leksikal vs dense

Kueri identik di kedua program. Uji: permutasi berpasangan 10.000 kali pada MRR per kueri.

## Skenario A (n=200)

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.905 | 0.995 | 0.945 | 0.957 | 0.995 |
| BM25 | 0.955 | 1.0 | 0.975 | 0.981 | 1.0 |
| Dense | 0.825 | 0.99 | 0.894 | 0.918 | 0.99 |



| pasangan | selisih MRR | p |
|---|---|---|
| Dense vs BM25 | -0.081 | 0.0001 |
| Dense vs TF-IDF | -0.051 | 0.0014 |
| BM25 vs TF-IDF | 0.03 | 0.0013 |


Kueri tempat Dense jauh lebih baik dari BM25:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| pengaruh geometri pahat one stage shoulder micro sambungan aa1100 | 1.0 | 3.0 | 1.0 |
| analysis bitcoin | 1.0 | 3.0 | 1.0 |
| matematika fumigasi faktor | 1.0 | 2.0 | 1.0 |
| quality aplikasi pandemi covid dki | 1.0 | 2.0 | 1.0 |


Kueri tempat BM25 jauh lebih baik dari Dense:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| evaluasi berkelanjutan metode sistem | nan | 1.0 | 1.0 |
| anak peredaran penggunaan | nan | 1.0 | 1.0 |
| teks taufiq al hakim | 8.0 | 1.0 | 1.0 |
| pengaruh beton ulang ultrasonik | 7.0 | 1.0 | 1.0 |
| sistem kontrol berkapasitas kw kerja air | 5.0 | 1.0 | 1.0 |

## Skenario B (n=200)

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.85 | 0.995 | 0.894 | 0.918 | 0.995 |
| BM25 | 0.975 | 1.0 | 0.986 | 0.989 | 1.0 |
| Dense | 0.215 | 0.435 | 0.271 | 0.31 | 0.435 |



| pasangan | selisih MRR | p |
|---|---|---|
| Dense vs BM25 | -0.714 | 0.0001 |
| Dense vs TF-IDF | -0.623 | 0.0001 |
| BM25 vs TF-IDF | 0.092 | 0.0001 |


Kueri tempat Dense jauh lebih baik dari BM25:

_tidak ada_


Kueri tempat BM25 jauh lebih baik dari Dense:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| primer care kuesioner memengaruhi tahun | nan | 1.0 | 1.0 |
| produksi penilitian mm terbawa masuk | nan | 1.0 | 1.0 |
| berada pola kambar utang membuka | nan | 1.0 | 1.0 |
| frekuensi saluran bahan kali perbedaan | nan | 1.0 | 1.0 |
| rendah target kementerian indonesia sekunder | nan | 1.0 | 1.0 |

## Skenario C (n=200)

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.905 | 0.985 | 0.94 | 0.951 | 0.985 |
| BM25 | 0.915 | 0.98 | 0.944 | 0.953 | 0.98 |
| Dense | 0.87 | 0.985 | 0.918 | 0.935 | 0.985 |



| pasangan | selisih MRR | p |
|---|---|---|
| Dense vs BM25 | -0.026 | 0.1207 |
| Dense vs TF-IDF | -0.022 | 0.207 |
| BM25 vs TF-IDF | 0.004 | 0.7347 |


Kueri tempat Dense jauh lebih baik dari BM25:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| Analysis on Blockchain Algorithm Used in Bitcoin System | 1.0 | nan | 0.2 |
| Rage against the machines: does foreign automation harm developing countries? Study case of Indonesia-Japan | 1.0 | nan | 0.08 |
| Deteksi Kanker Kolorektal menggunakan Convolutional Neural Network dengan Pendekatan Transfer Learning | 2.0 | nan | 0.33 |
| The impact of change duration of education on environmental health behavior: empirical from a longer school year in Indonesia | 3.0 | nan | 0.17 |
| Pengaruh puasa terhadap biomarker anti-ageing PGC-1a dengan kelinci New Zealand White sebagai model | 1.0 | 3.0 | 0.42 |


Kueri tempat BM25 jauh lebih baik dari Dense:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| Evaluasi model bisnis pada startup berkelanjutan dengan metode sistem dinamis | nan | 1.0 | 0.38 |
| Telaah Pengetahuan dan Sikap Remaja Kota Depok Mengenai Keluarga Berencana (KB) di Era Pandemi Covid - 19 | nan | 1.0 | 0.92 |
| Pengaruh umur pada beton daur ulang terhadap cepat rambat gelombang ultrasonik | nan | 2.0 | 0.78 |
| Studi optimasi waktu temper setelah proses anil-normalisasi terhadap kekerasan dan sifat mekanis baja HSLA untuk mengurangi potensi terjadinya delay crack pada material | 9.0 | 3.0 | 0.53 |
| Studi Perbandingan Biaya Tahap Konstruksi pada Penerapan Dinding Beton Pracetak dan Bata Ringan untuk Konstruksi Dinding Perimeter: Studi Kasus Proyek Gedung di Jakarta | 4.0 | 1.0 | 0.47 |

## Skenario E (n=200)

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.985 | 1.0 | 0.992 | 0.994 | 1.0 |
| BM25 | 0.99 | 1.0 | 0.995 | 0.996 | 1.0 |
| Dense | 0.98 | 1.0 | 0.99 | 0.993 | 1.0 |



| pasangan | selisih MRR | p |
|---|---|---|
| Dense vs BM25 | -0.005 | 0.4919 |
| Dense vs TF-IDF | -0.003 | 1.0 |
| BM25 vs TF-IDF | 0.002 | 1.0 |


Kueri tempat Dense jauh lebih baik dari BM25:

_tidak ada_


Kueri tempat BM25 jauh lebih baik dari Dense:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| analysis effect management modal kerja profitabilitas perusahaan kasus perusahaan manufaktur terdaftar bursa efek indonesia tahun | 2.0 | 1.0 | 0.79 |
| development system penilaian esai automatic simple ujian language jepang algorithm winnowing algorithm ascii hashing | 2.0 | 1.0 | 0.62 |

## Skenario S (n=200)

| metode | sukses@1 | sukses@10 | mrr | ndcg@10 | recall@10 |
|---|---|---|---|---|---|
| TF-IDF | 0.965 | 1.0 | 0.981 | 0.986 | 1.0 |
| BM25 | 0.965 | 1.0 | 0.982 | 0.986 | 1.0 |
| Dense | 0.965 | 1.0 | 0.98 | 0.985 | 1.0 |



| pasangan | selisih MRR | p |
|---|---|---|
| Dense vs BM25 | -0.002 | 0.8581 |
| Dense vs TF-IDF | -0.001 | 0.8589 |
| BM25 vs TF-IDF | 0.0 | 1.0 |


Kueri tempat Dense jauh lebih baik dari BM25:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| dampak geometri pahat probeless one stage shoulder pengelasan micro friction stir spot welding fssw sambungan pelat tipis aa1100 | 1.0 | 3.0 | 0.94 |
| pendeteksian kanker kolorektal convolutional neural network pendekatan transfer learning | 1.0 | 2.0 | 0.89 |
| peran gamification meningkatkan brand engagement perangkat lunak shopee | 1.0 | 2.0 | 0.75 |


Kueri tempat BM25 jauh lebih baik dari Dense:

| kueri | peringkat Dense | peringkat BM25 | overlap |
|---|---|---|---|
| pengoptimalan waktu temper proses anil normalisasi kekerasan sifat mekanis baja hsla mengurangi potensi terjadinya delay crack material | 3.0 | 1.0 | 0.94 |
| dampak variasi kedalaman downcomer proses air entrainment vertical plunging water jet downcomer tercelup ketinggian jet cm permukaan air variasi diameter downcomer diameter nozzel | 3.0 | 1.0 | 0.94 |
| dampak umur beton daur ulang cepat rambat gelombang ultrasonik | 3.0 | 2.0 | 0.89 |
| kajian dampak pengelolaan modal kerja profitabilitas perusahaan kasus perusahaan manufaktur terdaftar bursa efek indonesia tahun | 2.0 | 1.0 | 0.79 |

## Kesenjangan kosakata: metrik per tingkat overlap kata (semua kueri sintetis)

| bucket | metode | n_kueri | sukses10 | mrr |
|---|---|---|---|---|
| tinggi (>2/3) | TF-IDF | 940 | 0.998 | 0.958 |
| tinggi (>2/3) | BM25 | 940 | 1.0 | 0.986 |
| sedang (1/3-2/3) | TF-IDF | 56 | 1.0 | 0.89 |
| sedang (1/3-2/3) | BM25 | 56 | 1.0 | 0.89 |
| rendah (<=1/3) | TF-IDF | 4 | 0.25 | 0.031 |
| rendah (<=1/3) | BM25 | 4 | 0.0 | 0.0 |
| tinggi (>2/3) | Dense | 940 | 0.876 | 0.81 |
| sedang (1/3-2/3) | Dense | 56 | 0.982 | 0.83 |
| rendah (<=1/3) | Dense | 4 | 1.0 | 0.708 |

