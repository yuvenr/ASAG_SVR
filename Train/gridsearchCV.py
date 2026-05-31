import pandas as pd
import re
import math
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVR
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import mean_squared_error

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

df = pd.read_csv('dataset_asag.csv')

# 1. Mendefinisikan kombinasi racikan parameter untuk dicoba paksa oleh komputer
param_grid = {
    'C': [0.1, 1.0, 10.0, 50.0],
    'gamma': ['scale', 'auto', 0.1, 0.01],
    'epsilon': [0.01, 0.1, 0.2]
}

print("\n=== REKAP AKURASI SETELAH TUNING OTOMATIS ===")
for q_id in range(1, 21):
    df_soal = df[df['question_id'].astype(str) == str(q_id)].copy()
    df_soal = df_soal.dropna(subset=['student_answer'])
    
    if not df_soal.empty:
        X_bersih = df_soal['student_answer'].apply(text_preprocessing)
        y = df_soal['score']
        
        vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        X_vektor = vectorizer.fit_transform(X_bersih)
        X_train, X_test, y_train, y_test = train_test_split(X_vektor, y, test_size=0.2, random_state=42)
        
        # 2. Menjalankan pencarian otomatis (GridSearchCV)
        grid_search = GridSearchCV(
            SVR(kernel='rbf'), 
            param_grid, 
            cv=3, 
            scoring='neg_mean_squared_error',
            n_jobs=-1
        )
        grid_search.fit(X_train, y_train)
        
        # 3. Merekam model dengan tuning paling sempurna
        model_terbaik = grid_search.best_estimator_
        prediksi_test = model_terbaik.predict(X_test)
        rmse = math.sqrt(mean_squared_error(y_test, prediksi_test))
        print(f"Soal {q_id:02d} | RMSE: {rmse:.2f} (C={model_terbaik.C}, Epsilon={model_terbaik.epsilon})")

print("\n=== UJI COBA MODEL ASAG ===")
pilihan_soal = input("Masukkan ID Soal yang ingin diuji (angka 1 sampai 20): ")
df_soal_pilihan = df[df['question_id'].astype(str) == pilihan_soal].copy()

if not df_soal_pilihan.empty:
    teks_soal_asli = df_soal_pilihan['question_text'].iloc[0]
    print(f"\nPERTANYAAN: {teks_soal_asli}")
    
    X_bersih_pilihan = df_soal_pilihan['student_answer'].apply(text_preprocessing)
    y_pilihan = df_soal_pilihan['score']
    
    vectorizer_final = TfidfVectorizer(ngram_range=(1, 2))
    X_vektor_final = vectorizer_final.fit_transform(X_bersih_pilihan)
    
    grid_search_final = GridSearchCV(SVR(kernel='rbf'), param_grid, cv=3, scoring='neg_mean_squared_error', n_jobs=-1)
    grid_search_final.fit(X_vektor_final, y_pilihan)
    model_produksi = grid_search_final.best_estimator_
    
    jawaban_user = input("\nSilakan ketikkan jawaban Anda: ")
    jawab_bersih = text_preprocessing(jawaban_user)
    vektor_baru = vectorizer_final.transform([jawab_bersih])
    
    skor_prediksi = model_produksi.predict(vektor_baru)[0]
    skor_final = min(max(skor_prediksi, 1.0), 5.0)
    
    print("\n=== HASIL PENILAIAN MESIN ===")
    print(f"Teks Diproses : '{jawab_bersih}'")
    print(f"Prediksi Skor : {skor_final:.2f} / 5.00")
