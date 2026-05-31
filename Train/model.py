import pandas as pd
import joblib
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVR

# Pastikan modul Sastrawi dan fungsi text_preprocessing dari kode sebelumnya sudah berjalan
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

print("Memuat pustaka NLP dan memulai kalibrasi otomatis...")
factory_stemmer = StemmerFactory()
stemmer = factory_stemmer.create_stemmer()

factory_stopword = StopWordRemoverFactory()
stopword = factory_stopword.create_stop_word_remover()

kamus_gaul = {
    "nyambungin": "hubung", "nyambung": "hubung", "buat": "untuk",
    "ngga": "tidak", "gak": "tidak", "engga": "tidak", "ndak": "tidak",
    "lag": "lambat", "milih": "pilih", "inet": "internet",
    "konek": "koneksi", "kompi": "komputer", "krn": "karena",
    "yg": "yang", "dgn": "dengan", "biar": "agar", "kalo": "jika",
    "utk": "untuk", "bikin": "buat", "pake": "pakai", "pakek": "pakai",
    "kayak": "seperti", "macam": "seperti", "utp": "kabel", "lan": "jaringan",
    "cepet": "cepat", "nyalain": "nyala", "dapet": "dapat"
}

def text_preprocessing(teks):
    teks = teks.lower()
    teks = re.sub(r'[^a-z\s]', ' ', teks)
    kata_kata = teks.split()
    kata_normal = [kamus_gaul.get(kata, kata) for kata in kata_kata]
    teks = ' '.join(kata_normal)
    teks = stopword.remove(teks)
    teks = stemmer.stem(teks)
    return teks

# 1. Baca dataset 4.000 baris terbaru
df = pd.read_csv('dataset_asag.csv')

# 2. Siapkan sebuah kamus (dictionary) kosong untuk menyimpan 20 model
kumpulan_model = {}

print("Memulai proses pelatihan dan serialisasi...")

for q_id in range(1, 21):
    df_soal = df[df['question_id'] == q_id].copy()

    if not df_soal.empty:
        # Bersihkan teks
        X_bersih = df_soal['student_answer'].apply(text_preprocessing)
        y = df_soal['score']

        # Latih TF-IDF
        vektorizer = TfidfVectorizer(ngram_range=(1, 2))
        X_vektor = vektorizer.fit_transform(X_bersih)

        # Latih SVR menggunakan parameter optimal hasil GridSearch sebelumnya
        model_svr = SVR(kernel='rbf', C=50.0, gamma='scale', epsilon=0.01)
        model_svr.fit(X_vektor, y)

        # Simpan pasangan TF-IDF dan SVR ke dalam kamus
        kumpulan_model[q_id] = {
            'vectorizer': vektorizer,
            'model': model_svr
        }
        print(f"Model Soal {q_id} berhasil disimpan.")

# 3. Simpan seluruh kamus ke dalam satu file fisik
joblib.dump(kumpulan_model, 'asag_model.pkl')

print("\nSukses! File 'asag_model.pkl' telah diunduh.")