import mysql.connector
from mysql.connector import Error

print("Mencoba menghubungi MariaDB...")

try:
    # Sesuaikan konfigurasi di bawah jika ada yang berbeda di XAMPP Anda
    koneksi = mysql.connector.connect(
        host='localhost',
        port=3306,
        database='lms_asag',
        user='root',
        password='', # Sesuaikan dengan password root Anda jika ada
        collation='utf8mb4_general_ci' 
    ) 
    
    if koneksi.is_connected():
        info_server = koneksi.get_server_info()
        print(f"\n[SUKSES] Terhubung ke MariaDB versi: {info_server}")
        
        kursor = koneksi.cursor()
        kursor.execute("SELECT database();")
        nama_db = kursor.fetchone()
        print(f"[SUKSES] Berhasil masuk ke dalam database: {nama_db[0]}")
        
        kursor.execute("SHOW TABLES;")
        tabel = kursor.fetchall()
        print(f"[INFO] Tabel yang tersedia: {tabel}")
        
        kursor.close()
        koneksi.close()

except Error as e:
    print("\n[GAGAL TERHUBUNG]")
    print(f"Kode Error Resmi: {e}")
    print("Saran: Periksa kembali port XAMPP, ejaan nama database, atau password root Anda.")