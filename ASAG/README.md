# Sistem Penilaian Jawaban Singkat Otomatis (ASAG) & LMS

Repositori ini memuat sistem evaluasi esai otomatis berbasis kecerdasan buatan dan antarmuka Learning Management System (LMS). Proyek ini dibagi menjadi dua modul utama: ruang eksperimen Machine Learning dan peladen aplikasi web.

## Persiapan Lingkungan Kerja

Untuk menghindari bentrokan versi pustaka di sistem operasi Anda, kita akan menggunakan lingkungan virtual yang terisolasi.

1. Buka terminal di direktori utama repositori ini.
2. Buat lingkungan virtual baru dengan perintah:
   `python -m venv .venv`
3. Aktifkan lingkungan virtual tersebut:
   * Windows: `.\.venv\Scripts\activate`
   * Mac/Linux: `source .venv/bin/activate`
4. Instal seluruh pustaka yang dibutuhkan secara serentak:
   `pip install -r ASAG/requirements.txt`

## 1. Pelatihan Model AI (Folder `Train`)

Modul ini berfokus pada prapemrosesan teks (Sastrawi), ekstraksi fitur (TF-IDF), dan penyesuaian parameter (*Hyperparameter Tuning*) untuk model Support Vector Regression (SVR).

* Pindahkan posisi terminal Anda ke dalam folder ML:
  `cd Train`
* Jalankan skrip evaluasi untuk memulai proses pelatihan:
  `python gridsearchCV.py`
* Mesin akan membaca `dataset_asag.csv`, mencari parameter bobot terbaik, dan pada akhirnya mencetak berkas `asag_model.pkl`. Berkas PKL inilah yang akan menjadi "otak" bagi sistem web di tahap selanjutnya.

## 2. Menjalankan Aplikasi Web LMS (Folder `ASAG`)

Modul ini adalah aplikasi peladen FastAPI yang menyediakan antarmuka pengguna untuk siswa dan guru, serta mengintegrasikan model SVR yang sudah dilatih.

* Pindah ke folder aplikasi web:
  `cd ../ASAG`
* Pastikan servis basis data MariaDB di komputer Anda (seperti Laragon atau XAMPP) sudah berjalan.
* Nyalakan peladen web menggunakan Uvicorn:
    `cd ASAG`
    `uvicorn main:app --host 0.0.0.0 --port 8000 --reload`
* Buka peramban web Anda dan akses alamat `http://localhost:8000`.

## Catatan Dev
Pastikan Anda tidak mengunggah folder `.venv` atau folder `__pycache__` ke repositori publik (tambahkan ke dalam `.gitignore`) karena ukurannya bisa sangat besar dan isinya berbeda untuk setiap sistem operasi.
