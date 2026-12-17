# Mini Search Engine: Repositori Tugas Akhir dan Skripsi (dua program)

Dua program terpisah di atas korpus yang sama (dataset skripsi UI), keduanya berbahasa Python, masing-masing
dengan pipeline utuh (praproses, indexing, retrieval, antarmuka pencarian) dan evaluasi terukur.

| | Program 1: `program1_leksikal/` | Program 2: `program2_dense/` |
|---|---|---|
| Peran | Baseline leksikal, pengganti web Laravel + React | Pendekatan modern |
| Metode | TF-IDF dan BM25 (matriks sparse) | Sentence embedding (`multilingual-e5-small`) + indeks vektor FAISS |
| Fitur UI | filter tahun/prodi, sorotan kata, saran ejaan, karya serupa (cosine TF-IDF) | filter tahun/prodi, sorotan kata, karya serupa (tetangga FAISS) |

Kode bersama (pemuat korpus, praproses, metrik, kueri sintetis, uji permutasi) ada di `ir_common/`.
`TEMPLATE_laporan_hasil.md` adalah kerangka narasi laporan yang diisi dari hasil. `bandingkan.py` menggabungkan hasil kedua program menjadi satu laporan perbandingan.

## Persiapan

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Salin `database.sqlite` dari backend lama ke `data/` (isinya tabel `theses` dengan 4.921 skripsi). CSV/TSV/JSON/JSONL/parquet
juga bisa. Kolom dikenali otomatis; jika beda, tambahkan `--col title=nama_kolom --col abstract=nama_kolom`.

## Menjalankan

```bash
# antarmuka (jalankan dari folder proyek agar tema .streamlit terbaca)
streamlit run program1_leksikal/app.py -- --data data/database.sqlite
streamlit run program2_dense/app.py     -- --data data/database.sqlite
streamlit run app_bandingkan.py         -- --data data/database.sqlite   # BM25 dan Dense berdampingan (untuk demo)

# evaluasi (gunakan --data, --n, --seed, --limit yang SAMA untuk kedua program)
python program1_leksikal/evaluate.py --data data/database.sqlite --n 200 --manual data/queries_manual.csv
python program2_dense/evaluate.py    --data data/database.sqlite --n 200 --manual data/queries_manual.csv
python bandingkan.py                  # menghasilkan laporan_perbandingan.md

pytest -q tests
```

Program 2 mengunduh model sekitar 470 MB pada run pertama dan menyimpan embedding di `program2_dense/index/`.

## Analisis kueri dan dokumen berkosakata beda

- **C**: kueri = judul utuh, indeks = abstrak saja (kesenjangan kosakata alami).
- **S** dan **E**: judul dengan kata diganti sinonim Indonesia atau padanan Inggris dari kamus tangan (`ir_common/sinonim.py`), dibuat otomatis dari korpus. Kamus bisa Anda tambah.
- **D**: kueri judul bahasa Inggris terhadap korpus Indonesia, aktif jika korpus punya kolom judul Inggris.
- **M**: kueri manual berqrels (sinonim, parafrasa, lintas bahasa). Isi `data/queries_manual.csv` dari templatnya, minimal 30 kueri.
- Metrik per tingkat overlap kata kueri-dokumen, serta daftar kueri tempat Dense jauh lebih baik atau lebih buruk dari BM25.

## Cara membaca hasil dengan jujur

- Skenario A sampai D adalah kueri sintetis known-item (satu dokumen relevan per kueri). Ini bukan penilaian manusia dan
  cenderung menguntungkan metode leksikal karena kueri dibuat dari kata dokumen itu sendiri. Skenario M paling kuat untuk
  klaim kosakata berbeda.
- Satu seed berarti satu undian kueri; ulangi dengan `--seed` lain. p-value berasal dari uji permutasi berpasangan.
- `--encoder hashing` (Program 2) hanya penyulih n-gram karakter untuk uji tanpa model. Itu bukan dense retrieval sungguhan,
  jangan dimasukkan ke laporan.
- `IndexFlatIP` eksak, cukup untuk ribuan dokumen. Hanya judul dan abstrak yang diindeks.

## Skrip bantu

| Skrip | Fungsi |
|---|---|
| `statistik_korpus.py` | jumlah dokumen, panjang, kosakata, perkiraan dokumen Inggris, sebaran tahun dan prodi |
| `cek_data_pribadi.py` | pemindaian kasar email, telepon, NIK, NPM, dan kolom nama orang (alat bantu, bukan jaminan) |
| `uji_parameter_bm25.py` | sensitivitas BM25 terhadap k1 dan b (seed 7, terpisah dari seed evaluasi 42) |
| `ukur_waktu.py` | waktu bangun indeks dan median waktu per kueri |
| `bandingkan.py` | menggabungkan hasil kedua program, uji permutasi, daftar kueri menang dan kalah |

## Reproduksibilitas dan kepatuhan

- Seed tetap: evaluasi memakai `--seed 42` (bawaan), penyetelan parameter memakai seed 7, uji permutasi memakai seed 0.
  Embedding dan FAISS deterministik untuk model dan data yang sama. Kunci versi pustaka dengan `pip freeze > requirements-lock.txt`.
- Tidak ada crawling: korpus berasal dari dataset publik yang diunduh, jadi tidak ada keterlibatan `robots.txt`.
  Bila Anda menambah korpus hasil crawling, patuhi `robots.txt` situs tersebut.
- Data pribadi: jalankan `cek_data_pribadi.py`. Kolom nama penulis, bila ada, diputuskan tampil atau tidak di `ir_common/ui.py`.
- `.gitignore` mengecualikan `.venv`, indeks embedding, dan berkas database agar tidak ikut ke repositori. Lisensi data menentukan
  apakah berkas data boleh dibagikan.
