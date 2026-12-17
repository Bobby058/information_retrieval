# Mini Search Engine: Repositori Tugas Akhir dan Skripsi (dua program)

Dua program Python terpisah di atas korpus yang sama (dataset skripsi UI, 4.921 karya), masing-masing dengan pipeline utuh
(praproses, indexing, retrieval, antarmuka pencarian) dan evaluasi terukur.

| | Program 1: `program1_leksikal/` | Program 2: `program2_dense/` |
|---|---|---|
| Metode | TF-IDF dan BM25 (matriks sparse) | Sentence embedding (`intfloat/multilingual-e5-small`) + indeks vektor FAISS |
| Fitur UI | filter, sorotan kata, saran ejaan, karya serupa | filter, sorotan kata, karya serupa |

Kode bersama (pemuat korpus, praproses, metrik, kueri sintetis, uji permutasi) ada di `ir_common/`.

---

## Cara menjalankan dari awal (Windows, PowerShell)

Semua perintah dijalankan di PowerShell, di dalam folder proyek (folder yang berisi `ir_common`, `program1_leksikal`, dan `README.md`).

### 0. Prasyarat

- **Python 3.10 sampai 3.13, versi 64-bit.** Cek:
  ```powershell
  python --version
  python -c "import struct; print(struct.calcsize('P')*8)"   # harus tercetak 64
  ```
  Jika Python belum ada, pasang dari python.org dan centang **Add python.exe to PATH**.
- RAM bebas minimal sekitar 4 GB, dan ruang disk sekitar 2 GB (model embedding 471 MB ditambah pustaka).
- Koneksi internet pada run pertama (mengunduh pustaka dan model dari Hugging Face).

### 1. Masuk ke folder proyek

```powershell
cd "C:\Users\<nama-anda>\Downloads\mini-search-engine-2-program"
```

Ganti path sesuai lokasi folder Anda. Jika folder berada di dalam folder lain (misalnya `...\proyek`), masuk sampai folder yang berisi `ir_common`.

### 2. Buat dan aktifkan lingkungan virtual

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Setelah aktif, awal baris prompt berubah menjadi `(.venv)`. **Jangan lanjut kalau tanda itu belum ada.**
Jika muncul pesan soal *execution policy*:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\activate
```

Setiap kali membuka PowerShell baru, ulangi `.venv\Scripts\activate` dari folder proyek.

### 3. Pasang dependensi

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Proses ini beberapa menit (`sentence-transformers` dan `faiss-cpu` cukup besar). Selalu pakai `python -m pip`
agar paket masuk ke venv yang aktif.

### 4. Letakkan data

Salin database ke `data\database.sqlite` (tabel `theses`, 4.921 karya). Format CSV, TSV, JSON, JSONL, dan parquet juga bisa.
Kolom dikenali otomatis; jika berbeda, tambahkan mis. `--col title=judul_skripsi --col abstract=abstrak`.

Berkas data **tidak** ikut ke repositori (`.gitignore`).

### 5. Cek instalasi dengan tes

```powershell
python -m pytest -q tests
```

Harus lulus (11 tes). Tes tidak mengunduh model.

### 6. Statistik korpus dan pemeriksaan data pribadi

```powershell
python statistik_korpus.py --data data/database.sqlite
python cek_data_pribadi.py --data data/database.sqlite
```

### 7. Jalankan aplikasi pencarian

Cara paling andal di PowerShell adalah mengisi variabel lingkungan lebih dulu, lalu menjalankan Streamlit:

```powershell
$env:MSE_DATA = "data/database.sqlite"
python -m streamlit run program1_leksikal/app.py     # Program 1: TF-IDF dan BM25
python -m streamlit run program2_dense/app.py        # Program 2: dense + FAISS
python -m streamlit run app_bandingkan.py            # BM25 dan Dense berdampingan (untuk demo)
```

Browser terbuka di `http://localhost:8501`. Hentikan dengan **Ctrl+C**. Jalankan satu aplikasi pada satu waktu.
Program 2 pada run pertama mengunduh model (sekitar 470 MB) lalu menghitung embedding 4.921 karya, sekitar **10 menit** pada laptop
biasa; hasilnya disimpan di `program2_dense/index/` sehingga run berikutnya cepat.

Alternatif tanpa variabel lingkungan: `python -m streamlit run program1_leksikal/app.py -- --data data/database.sqlite`.

### 8. Jalankan evaluasi

Gunakan `--data`, `--n`, dan `--seed` yang sama untuk kedua program. Jalankan **satu per satu**, dan tutup aplikasi Streamlit lebih dulu
(menghemat RAM).

```powershell
python program1_leksikal/evaluate.py --data data/database.sqlite --n 200
python program2_dense/evaluate.py    --data data/database.sqlite --n 200
python bandingkan.py
```

Hasil:

| Berkas | Isi |
|---|---|
| `program1_leksikal/hasil/` dan `program2_dense/hasil/` | ringkasan dan CSV per program |
| `laporan_perbandingan.md` | perbandingan dua program: tabel metrik, uji permutasi, bucket overlap, kueri menang dan kalah |

Seed bawaan 42. Opsi `--manual data/queries_manual.csv` menambahkan kueri manual berqrels (isi dari `data/queries_manual_template.csv`).

### 9. Skrip tambahan

```powershell
python uji_parameter_bm25.py --data data/database.sqlite    # grid k1 dan b, seed 7
python ukur_waktu.py --data data/database.sqlite            # waktu indeks dan waktu per kueri
```

Untuk mengukur pembuatan embedding dari nol, hapus cache dulu: `Remove-Item -Recurse -Force program2_dense\index`
(perintah `rmdir /s /q` hanya untuk Command Prompt).

### 10. Masalah yang sering muncul

| Pesan | Penyebab dan solusi |
|---|---|
| `No module named 'numpy'` / `'sentence_transformers'` | venv belum aktif atau dependensi belum terpasang. Aktifkan `.venv`, lalu `python -m pip install -r requirements.txt`. |
| `streamlit : The term 'streamlit' is not recognized` | Pakai `python -m streamlit run ...` dengan venv aktif. |
| `MemoryError` atau pesan OpenBLAS saat evaluasi | RAM habis. Tutup Streamlit dan proses Python lain (`taskkill /F /IM python.exe`), pastikan Python 64-bit, jalankan evaluasi satu per satu. |
| `rmdir /s /q ... Remove-Item : A positional parameter cannot be found` | Anda memakai PowerShell. Pakai `Remove-Item -Recurse -Force <folder>`. |
| Unduhan model gagal atau lambat | Periksa internet. Peringatan "unauthenticated requests to the HF Hub" aman diabaikan. |
| Tampilan tidak terang atau tema tidak terbaca | Jalankan Streamlit dari folder proyek (agar `.streamlit/config.toml` terbaca). |

### 11. Menyimpan ke Git

```powershell
git init
git branch -M main
git add .
git commit -m "pesan commit"
```

Tiap anggota meng-commit bagiannya dari akunnya sendiri (`git config user.name` dan `git config user.email`).

---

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
