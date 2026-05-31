from fastapi import FastAPI, Request, Form, HTTPException, Response
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
import bcrypt
import jwt
import datetime
import database
import joblib
import re
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

app = FastAPI()
templates = Jinja2Templates(directory="templates")

SECRET_KEY = "kunci_rahasia_super_aman_untuk_lms_tkj"

# ==========================================
# 1. INISIALISASI MODEL AI
# ==========================================
print("Memuat model AI ke dalam memori...")
try:
    kumpulan_model = joblib.load('asag_model.pkl')
    print("Model berhasil dimuat!")
except Exception as e:
    print(f"Gagal memuat model. Pastikan file pkl ada di folder yang sama. Error: {e}")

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
    "utk": "untuk", "bikin": "buat", "pake": "pakai", "pakek": "pakai"
}

def bersihkan_teks(teks):
    teks = teks.lower()
    teks = re.sub(r'[^a-z\s]', ' ', teks)
    kata = [kamus_gaul.get(k, k) for k in teks.split()]
    teks = stopword.remove(' '.join(kata))
    return stemmer.stem(teks)

# ==========================================
# 2. FUNGSI KEAMANAN & AUTENTIKASI
# ==========================================
def hash_password(password: str):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed_password: str):
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def buat_token_jwt(username: str, role: str):
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def validasi_sesi_siswa(request: Request):
    token = request.cookies.get("akses_token")
    if not token:
        raise HTTPException(status_code=401, detail="Silakan login terlebih dahulu.")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except Exception:
        raise HTTPException(status_code=401, detail="Sesi tidak valid atau kadaluarsa.")

# ==========================================
# 3. RUTE API ENDPOINT
# ==========================================
@app.post("/register")
async def proses_register(nama_lengkap: str = Form(...), username: str = Form(...), password: str = Form(...), role: str = Form(...)):
    password_aman = hash_password(password)
    conn = database.get_db_connection()
    
    if not conn:
        raise HTTPException(status_code=500, detail="Gagal menghubungi server MariaDB. Pastikan XAMPP/MySQL menyala.")

    cursor = conn.cursor()
    try:
        sql = "INSERT INTO users (nama_lengkap, username, password_hash, role) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (nama_lengkap, username, password_aman, role))
        conn.commit()
        # return {"pesan": "Registrasi berhasil, silakan login!"}
        return RedirectResponse(url="/login?status=success", status_code=303)
        
    except Exception as e:
        conn.rollback()
        print(f"ERROR SAAT REGISTRASI: {e}") # Cetak ke layar terminal IDE
        raise HTTPException(status_code=400, detail=f"Gagal Registrasi: {str(e)}")
        
    finally:
        cursor.close()
        conn.close()

@app.post("/login")
async def proses_login(response: Response, username: str = Form(...), password: str = Form(...)):
    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not user or not verify_password(password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Kredensial salah.")
    
    token = buat_token_jwt(user['username'], user['role'])
    response.set_cookie(key="akses_token", value=token, httponly=True)
    return {"pesan": "Login sukses, token disimpan di cookie.", "role": user['role']}

# Rute Inti: Penilaian AI
@app.post("/api/submit-jawaban")
async def nilai_jawaban_otomatis(
    request: Request, 
    soal_id: int = Form(...), 
    teks_jawaban: str = Form(...)
):
    # 1. Pastikan yang memanggil API adalah pengguna sah
    user_data = validasi_sesi_siswa(request)
    username = user_data['sub']

    # 2. Ambil ID pengguna dari database berdasarkan username di token
    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
    user_db = cursor.fetchone()
    
    if not user_db:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="User tidak ditemukan di sistem.")
        
    user_id = user_db['id']

    # 3. Panggil alat peramal (TF-IDF & SVR) spesifik untuk nomor soal tersebut
    alat = kumpulan_model.get(soal_id)
    if not alat:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=400, detail=f"Model AI untuk soal nomor {soal_id} belum tersedia.")

    # 4. Pemrosesan Bahasa Alami & Penilaian
    jawab_bersih = bersihkan_teks(teks_jawaban)
    vektor = alat['vectorizer'].transform([jawab_bersih])
    skor_mentah = alat['model'].predict(vektor)[0]
    
    # Batasi skor dari 1.0 hingga 5.0 sesuai rubrik, lalu ubah ke skala 100
    skor_final_svr = float(min(max(skor_mentah, 1.0), 5.0))
    nilai_ratusan = (skor_final_svr / 5.0) * 100

    # 5. Rekam ke Database
    try:
        sql = "INSERT INTO jawaban_siswa (user_id, soal_id, teks_jawaban, skor_ai) VALUES (%s, %s, %s, %s)"
        cursor.execute(sql, (user_id, soal_id, teks_jawaban, skor_final_svr))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Gagal menyimpan ke database.")
    finally:
        cursor.close()
        conn.close()

    return {
        "pesan": "Evaluasi berhasil",
        "teks_dianalisis": jawab_bersih,
        "skor_svr": round(skor_final_svr, 2),
        "nilai_akhir": round(nilai_ratusan, 2)
    }

@app.get("/register")
async def tampilkan_register(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")

@app.get("/login")
async def tampilkan_login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/mulai-kuis/{kuis_id}")
async def mulai_kuis(request: Request, kuis_id: int):
    try:
        validasi_sesi_siswa(request)
    except Exception:
        return RedirectResponse(url="/login", status_code=303)

    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Ambil info judul kuis
    cursor.execute("SELECT * FROM kuis WHERE id = %s", (kuis_id,))
    kuis_info = cursor.fetchone()
    
    # Ambil seluruh 20 soal untuk kuis ini
    cursor.execute("SELECT id, teks_soal FROM soal WHERE kuis_id = %s", (kuis_id,))
    daftar_soal = cursor.fetchall()
    
    cursor.close()
    conn.close()

    if not kuis_info or not daftar_soal:
        raise HTTPException(status_code=404, detail="Data kuis tidak ditemukan.")

    return templates.TemplateResponse(
        request=request, 
        name="kuis.html", 
        context={
            "kuis": kuis_info,
            "daftar_soal": daftar_soal
        }
    )

@app.get("/")
async def halaman_utama(request: Request):
    """Mengalihkan localhost:8000 langsung berdasarkan status login."""
    try:
        # Memeriksa apakah token kuki pengguna masih aktif
        user_data = validasi_sesi_siswa(request)
        if user_data.get('role') == 'guru':
            return RedirectResponse(url="/rekap-guru", status_code=303)
        return RedirectResponse(url="/dashboard-siswa", status_code=303)
    except Exception:
        # Jika belum login atau token ga valid, lempar ke gerbang login
        return RedirectResponse(url="/login", status_code=303)


@app.get("/dashboard-siswa")
async def tampilkan_dashboard_siswa(request: Request):
    """Menampilkan dasbor dinamis dengan data langsung dari MariaDB."""
    try:
        user_data = validasi_sesi_siswa(request)
        username = user_data['sub']
    except Exception:
        return RedirectResponse(url="/login", status_code=303)

    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # 1. Ambil ID dan Nama Lengkap Siswa
    cursor.execute("SELECT id, nama_lengkap FROM users WHERE username = %s", (username,))
    user_db = cursor.fetchone()
    
    if not user_db:
        cursor.close()
        conn.close()
        return RedirectResponse(url="/login", status_code=303)
        
    # 2. Ambil semua kuis yang aktif
    cursor.execute("SELECT * FROM kuis WHERE status = 'tersedia'")
    semua_kuis = cursor.fetchall()
    
    # 3. Cari kuis yang sudah dikerjakan siswa
    sql_riwayat = """
        SELECT k.id, k.judul_kuis, AVG(j.skor_ai) * 20 as nilai_akhir 
        FROM jawaban_siswa j
        JOIN soal s ON j.soal_id = s.id
        JOIN kuis k ON s.kuis_id = k.id
        WHERE j.user_id = %s
        GROUP BY k.id, k.judul_kuis
    """
    cursor.execute(sql_riwayat, (user_db['id'],))
    riwayat_kuis = cursor.fetchall()
    
    cursor.close()
    conn.close()

    # 4. Filter kuis yang belum pernah disentuh oleh siswa
    id_dikerjakan = [r['id'] for r in riwayat_kuis]
    kuis_tersedia = [k for k in semua_kuis if k['id'] not in id_dikerjakan]

    # Pastikan "request": request masuk ke dalam kamus konteks Jinja2
    return templates.TemplateResponse(
        request=request, 
        name="dashboard_siswa.html", 
        context={
            "request": request,
            "nama_siswa": user_db['nama_lengkap'],
            "kuis_tersedia": kuis_tersedia,
            "riwayat_kuis": riwayat_kuis
        }
    )

@app.get("/detail-kuis/{kuis_id}")
async def tampilkan_detail_kuis(request: Request, kuis_id: int):
    try:
        user_data = validasi_sesi_siswa(request)
        username = user_data['sub']
    except Exception:
        return RedirectResponse(url="/login", status_code=303)

    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Ambil ID siswa yang sedang aktif
    cursor.execute("SELECT id, nama_lengkap FROM users WHERE username = %s", (username,))
    user_db = cursor.fetchone()
    
    # Ambil judul kuis untuk header halaman
    cursor.execute("SELECT judul_kuis FROM kuis WHERE id = %s", (kuis_id,))
    kuis_info = cursor.fetchone()
    
    # Tarik kombinasi data soal, jawaban, skor asli, dan kunci guru
    sql_detail = """
        SELECT s.teks_soal, s.kunci_referensi, j.teks_jawaban, j.skor_ai, (j.skor_ai * 20) as nilai_soal
        FROM soal s
        JOIN jawaban_siswa j ON s.id = j.soal_id
        WHERE s.kuis_id = %s AND j.user_id = %s
    """
    cursor.execute(sql_detail, (kuis_id, user_db['id']))
    detail_jawaban = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return templates.TemplateResponse(
        request=request, 
        name="detail_siswa.html", 
        context={
            "request": request,
            "nama_siswa": user_db['nama_lengkap'],
            "judul_kuis": kuis_info['judul_kuis'] if kuis_info else "Detail Kuis",
            "detail_jawaban": detail_jawaban
        }
    )

@app.get("/rekap-guru")
async def tampilkan_rekap_guru(request: Request):
    try:
        user_data = validasi_sesi_siswa(request)
        if user_data['role'] != 'guru':
            return RedirectResponse(url="/dashboard-siswa", status_code=303)
    except Exception:
        return RedirectResponse(url="/login", status_code=303)

    conn = database.get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Menghitung nilai akhir siswa (skor AI 1-5 dikali 20)
    sql_rekap = """
        SELECT u.nama_lengkap, k.judul_kuis, AVG(j.skor_ai) * 20 as nilai_akhir
        FROM users u
        JOIN jawaban_siswa j ON u.id = j.user_id
        JOIN soal s ON j.soal_id = s.id
        JOIN kuis k ON s.kuis_id = k.id
        GROUP BY u.nama_lengkap, k.judul_kuis
        ORDER BY nilai_akhir DESC
    """
    cursor.execute(sql_rekap)
    rekap_nilai = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return templates.TemplateResponse(
        request=request, 
        name="rekap_guru.html", 
        context={"rekap_nilai": rekap_nilai}
    )