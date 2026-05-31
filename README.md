# ASAG-SVR: Sistem Penilaian Esai Otomatis & LMS Terintegrasi

Repositori ini memuat implementasi **Automated Short Answer Grading (ASAG)** yang diintegrasikan langsung dengan antarmuka **Learning Management System (LMS)**. Proyek ini dikembangkan sebagai bentuk eksplorasi nyata penerapan Machine Learning di bidang Pendidikan Teknologi Informasi, khususnya untuk mendukung efisiensi evaluasi akademis.

---

## Latar Belakang

Mengevaluasi jawaban uraian singkat secara manual selalu menjadi tantangan besar dalam dunia pendidikan. Seorang pengajar dapat menghabiskan waktu berjam-jam hanya untuk mengoreksi lembar jawaban siswa pada satu mata pelajaran. Selain memakan waktu, penilaian manual rentan terhadap bias subjektivitas pengajar. Sistem ASAG hadir untuk menyelesaikan kendala ini dengan mengotomatisasi proses evaluasi menggunakan teknologi **Pemrosesan Bahasa Alami (Natural Language Processing / NLP)**.

Proyek ini mengimplementasikan algoritma **Support Vector Regression (SVR)** sebagai inti mesin penilaian. SVR sangat unggul dalam memproses data teks berdimensi tinggi, seperti matriks ekstraksi fitur TF-IDF. Berbeda dengan algoritma klasifikasi biasa, SVR memprediksi nilai dalam bentuk angka kontinu. Hal ini membuat mesin dapat memberikan skor yang sangat spesifik dan akurat berdasarkan tingkat kemiripan semantik antara jawaban siswa dengan kunci referensi guru.

---

## Data

Sistem ini dibangun di atas dua fondasi data utama:

1. **Dataset Sintesis Generatif AI**
   Untuk melatih mesin agar mampu memahami berbagai variasi pemikiran siswa, model SVR dilatih menggunakan dataset yang disintesis memanfaatkan kecerdasan buatan generatif. Dataset ini mencakup rentang pola pikir yang komprehensif, mulai dari jawaban sempurna, jawaban parsial, hingga jawaban keliru. Pendekatan ini memastikan model memiliki penalaran bahasa yang matang sebelum dihadapkan pada siswa asli.

2. **Basis Data Relasional (MariaDB)**
   Seluruh operasional LMS seperti manajemen pengguna (guru dan siswa), bank soal, penjadwalan kuis, dan rekam jejak penilaian AI dikelola secara terpusat dan permanen.

---

## Panduan Instalasi dan Penggunaan

### 1. Persiapan Basis Data
Nyalakan peladen MariaDB/MySQL lokal Anda (misalnya menggunakan *Laragon*, *XAMPP*, atau *DBeaver*). Buat basis data baru bernama `lms_asag` dan impor berkas `lms_asag.sql` yang tersedia di repositori ini. Skema tabel dan data kuis demo akan otomatis terisi.

### 2. Persiapan Lingkungan Virtual
Buka terminal di direktori utama repositori ini, lalu buat lingkungan virtual untuk mengisolasi pustaka Python.

Untuk membuat lingkungan virtual:
```bash
python -m venv .venv
```

**Aktivasi di Windows:**
```bash
.\.venv\Scripts\activate
```

**Aktivasi di Mac/Linux:**
```bash
source .venv/bin/activate
```

**Instalasi pustaka pendukung:**
```bash
pip install -r ASAG/requirements.txt
```

### 3. Melatih Mesin Evaluator (Folder `Train`)
Aplikasi LMS membutuhkan model AI yang sudah dilatih. Masuk ke direktori pelatihan dan eksekusi skrip untuk memulai proses *hyperparameter tuning* dan mencetak model evaluasi akhir (`asag_model.pkl`):
```bash
cd Train
python gridsearchCV.py
```

### 4. Menjalankan Server LMS (Folder `ASAG`)
Setelah berkas model berhasil dicetak, jalankan peladen web **FastAPI** untuk mengakses antarmuka LMS:
```bash
cd ../ASAG
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Akses alamat http://localhost:8000 melalui peramban web Anda. Anda siap melakukan demonstrasi sistem sebagai siswa maupun guru.
