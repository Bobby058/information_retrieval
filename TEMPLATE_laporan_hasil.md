# Template: Hasil dan Pembahasan (Mesin Pencari Skripsi, topik b)

`laporan_perbandingan.md` dihasilkan otomatis oleh `bandingkan.py` (tabel dan uji saja). Dokumen ini kerangka narasi
yang Anda isi dengan angka dari file itu. Bagian bertanda [ISI] harus diganti.

## 1. Korpus dan lisensi
- Sumber: dataset skripsi UI di Hugging Face, [ISI: URL]. Lisensi: [ISI: salin dari halaman dataset].
- Jumlah dokumen: [ISI] (judul + abstrak). Bahasa: [ISI: ID saja / ID + EN]. Deduplikasi: judul + abstrak identik dibuang.

## 2. Sistem yang dibandingkan
- Program 1 (baseline leksikal): TF-IDF (sublinear tf, cosine) dan BM25 (k1 = 1,2; b = 0,75), stopword ID+EN, stemmer [ISI: none/light/Sastrawi].
- Program 2 (modern): sentence embedding [ISI: nama model] + FAISS IndexFlatIP (embedding L2-normal, jadi inner product = cosine).

## 3. Metode evaluasi
- Metrik: Sukses@1, Sukses@10, MRR, nDCG@10, Recall@10. Uji signifikansi: permutasi berpasangan 10.000 kali pada MRR (dua sisi).
- Skenario kueri sintetis (known-item, satu dokumen relevan): A judul dipotong separuh; B lima kata abstrak;
  C judul utuh dengan indeks hanya abstrak; S judul dengan kata diganti sinonim; E judul dengan kata diganti padanan Inggris;
  D judul Inggris (jika ada). Skenario M: [ISI: jumlah] kueri manual dengan penilaian manual (jika dibuat).
- Keterbatasan wajib disebut: kueri sintetis dibuat dari kata dokumen sendiri sehingga menguntungkan leksikal; kamus S dan E
  dibuat tangan dengan cakupan terbatas; satu seed ([ISI]) berarti satu undian kueri.

## 4. Hasil
[ISI: tempel tabel ringkasan tiap skenario dari laporan_perbandingan.md]

| Skenario | Metode terbaik (MRR) | Dense vs BM25: selisih MRR | p |
|---|---|---|---|
| A | [ISI] | [ISI] | [ISI] |
| B | [ISI] | [ISI] | [ISI] |
| C | [ISI] | [ISI] | [ISI] |
| S | [ISI] | [ISI] | [ISI] |
| E | [ISI] | [ISI] | [ISI] |
| M | [ISI] | [ISI] | [ISI] |

## 5. Analisis kasus: kueri dan dokumen berkosakata beda
- Pola umum dari tabel overlap kata: [ISI: pada overlap rendah, metode mana yang unggul dan berapa selisihnya].
- Kasus 1 (Dense menang): kueri "[ISI]"; dokumen relevan "[ISI]"; peringkat Dense [ISI] vs BM25 [ISI]; penyebab: [ISI: mis. sinonim, lintas bahasa].
- Kasus 2 (Dense menang): [ISI]
- Kasus 3 (BM25 menang): kueri "[ISI]"; penyebab: [ISI: mis. istilah teknis atau nama diri yang tidak dipahami embedding].
- Kasus 4 (keduanya gagal): [ISI]
Ambil kasus dari bagian "Kueri tempat Dense jauh lebih baik dari BM25" dan sebaliknya di laporan_perbandingan.md, lalu buka dokumennya untuk memastikan penyebabnya.

## 6. Biaya komputasi
- Waktu membangun indeks: BM25 [ISI] dtk; embedding + FAISS [ISI] dtk. Median waktu kueri: BM25 [ISI] ms; Dense [ISI] ms. Ukuran indeks: [ISI].

## 7. Keterbatasan dan pembahasan etika
- Evaluasi sintetis; kamus kecil; IndexFlatIP eksak (tidak diuji skala besar); hanya judul dan abstrak.
- Bias: [ISI: mis. korpus satu kampus, dominasi bidang tertentu]. Privasi: nama penulis dan pembimbing pada data [ISI: ditampilkan/tidak].

## 8. Kesimpulan
[ISI: satu paragraf. Nyatakan kapan dense membantu, kapan tidak, dan apakah hybrid layak dicoba sebagai lanjutan.]
