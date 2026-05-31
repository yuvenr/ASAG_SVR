## 1. Library yang Perlu Diinstal (Installation)

Jalankan perintah berikut di terminal untuk menginstal package yang dibutuhkan:

```bash
# Menginstal Sastrawi untuk stemming Bahasa Indonesia
pip install Sastrawi

# Menginstal Scikit-Learn untuk SVR dan GridSearchCV
pip install scikit-learn

# Menginstal Pandas dan NumPy untuk manipulasi data
pip install pandas numpy
```

## 2. Menjalankan Evaluasi dengan gridsearchCV
Dataset akan diuji dan mendapatkan hasil parameter terbaik untuk memperoleh akurasi tertinggi dengan mengacu nilai RMSE teerendah (parameter C dan Epsilon)

## 3. Menyimpan Model Hasil Evaluasi

Jalankan model.py dengan konfigurasi parameter sesuai hasil GridSearchCV yang telah dikalkulasi sebelumnya