-- Skrip Inisialisasi Database LMS ASAG

CREATE DATABASE IF NOT EXISTS lms_asag;
USE lms_asag;

-- 1. Tabel Pengguna (Guru dan Siswa)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nama_lengkap VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('siswa', 'guru') NOT NULL
);

-- 2. Tabel Induk Kuis
CREATE TABLE IF NOT EXISTS kuis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    judul_kuis VARCHAR(255) NOT NULL,
    durasi_menit INT NOT NULL,
    status VARCHAR(50) DEFAULT 'tersedia'
);

-- 3. Tabel Soal (Berelasi dengan Kuis)
CREATE TABLE IF NOT EXISTS soal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kuis_id INT NOT NULL,
    teks_soal TEXT NOT NULL,
    kunci_referensi TEXT NOT NULL,
    FOREIGN KEY (kuis_id) REFERENCES kuis(id) ON DELETE CASCADE
);

-- 4. Tabel Jawaban dan Nilai AI (Berelasi dengan Users dan Soal)
CREATE TABLE IF NOT EXISTS jawaban_siswa (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    soal_id INT NOT NULL,
    teks_jawaban TEXT NOT NULL,
    skor_ai FLOAT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (soal_id) REFERENCES soal(id) ON DELETE CASCADE
);

-- ==========================================
-- SUNTIKAN DATA DEMO KUIS DAN SOAL
-- ==========================================

INSERT IGNORE INTO kuis (id, judul_kuis, durasi_menit, status) VALUES 
(1, 'Evaluasi Jaringan Dasar TKJ', 60, 'tersedia'),
(2, 'Demo', 10, 'tersedia');

INSERT IGNORE INTO soal (id, kuis_id, teks_soal, kunci_referensi) VALUES 
(1, 1, 'Apa fungsi utama dari router dalam jaringan komputer?', 'Router berfungsi untuk menghubungkan beberapa jaringan dan merutekan paket data di antara jaringan tersebut.'),
(2, 1, 'Jelaskan perbedaan mendasar antara Switch dan Hub!', 'Switch bekerja pada layer data link dengan meneruskan data berdasarkan MAC address ke port tujuan secara spesifik, sedangkan Hub bekerja pada physical layer dengan menyebarkan data ke seluruh port secara buta (broadcast).'),
(3, 1, 'Apa kegunaan dari layanan DHCP pada jaringan?', 'Layanan DHCP digunakan untuk mendistribusikan konfigurasi alamat IP, subnet mask, dan parameter jaringan lainnya secara otomatis.'),
(4, 1, 'Mengapa perintah ping sering digunakan dalam jaringan?', 'Perintah ping digunakan untuk memverifikasi konektivitas jaringan dari ujung ke ujung antara dua perangkat node menggunakan protokol ICMP echo request.'),
(5, 1, 'Jelaskan fungsi dari DNS (Domain Name System)!', 'DNS berfungsi untuk menerjemahkan nama domain yang mudah diingat manusia menjadi alamat IP numerik yang dipahami komputer.'),
(6, 1, 'Apa tujuan utama dari proses subnetting?', 'Tujuan utama subnetting adalah untuk memecah sebuah jaringan besar menjadi beberapa subjaringan yang lebih kecil agar lebih efisien.'),
(7, 1, 'Jelaskan karakteristik fisik dari Topologi Star!', 'Karakteristik utama topologi Star adalah semua node terhubung ke satu titik pusat atau perangkat sentral seperti switch.'),
(8, 1, 'Kapan kita harus menggunakan kabel UTP jenis crossover?', 'Kabel crossover digunakan untuk menghubungkan dua perangkat jaringan yang sejenis secara langsung tanpa melalui switch.'),
(9, 1, 'Apa fungsi dasar dari sebuah firewall?', 'Firewall berfungsi sebagai sistem keamanan yang memonitor dan mengontrol lalu lintas jaringan masuk dan keluar.'),
(10, 1, 'Apa perbedaan IP Address dan MAC Address?', 'IP Address adalah alamat logis untuk rute paket antar jaringan, sedangkan MAC Address adalah alamat fisik bawaan kartu jaringan.'),
(11, 1, 'Jelaskan konsep dasar dari VLAN!', 'VLAN adalah metode segmentasi jaringan logis pada switch yang memisahkan lalu lintas tanpa terbatas letak fisik.'),
(12, 1, 'Apa fungsi dari sebuah Gateway?', 'Gateway berfungsi sebagai perangkat titik keluar masuk yang menghubungkan jaringan lokal dengan jaringan luar atau internet.'),
(13, 1, 'Mengapa routing protokol dinamis digunakan?', 'Routing protokol dinamis digunakan untuk membangun, memelihara, dan memperbarui tabel routing secara otomatis berdasar kondisi jaringan.'),
(14, 1, 'Apa keunggulan menggunakan kabel Fiber Optik?', 'Fiber optik mentransmisikan sinyal data melalui pulsa cahaya sehingga kebal terhadap interferensi elektromagnetik dan lebih cepat.'),
(15, 1, 'Apa yang dimaksud dengan Bandwidth?', 'Bandwidth adalah kapasitas throughput teoretis maksimum saluran komunikasi untuk mentransmisikan data dalam satuan waktu.'),
(16, 1, 'Apa fungsi utama dari Access Point?', 'Access Point berfungsi sebagai pemancar sinyal nirkabel yang menjembatani perangkat wireless dengan jaringan kabel.'),
(17, 1, 'Jelaskan fungsi dari Proxy Server!', 'Proxy Server bertindak sebagai perantara yang meneruskan permintaan klien ke server tujuan di internet untuk keamanan atau caching.'),
(18, 1, 'Apa kegunaan dari perintah tracert?', 'Perintah tracert digunakan untuk menganalisis jalur lompatan routing yang dilewati paket data dari sumber ke tujuan.'),
(19, 1, 'Jelaskan kegunaan NAT (Network Address Translation)!', 'NAT berfungsi menerjemahkan alamat IP private jaringan internal menjadi IP public yang bisa dikenali di internet.'),
(20, 1, 'Apa fungsi lapisan Transport pada OSI Layer?', 'Lapisan transport berfungsi memastikan pengiriman data ujung ke ujung bebas dari kesalahan menggunakan TCP atau UDP.'),
(21, 2, 'Mengapa perintah ping sering digunakan dalam jaringan?', 'Perintah ping digunakan untuk memeriksa konektivitas jaringan antar perangkat menggunakan protokol ICMP.'),
(22, 2, 'Jelaskan fungsi dari DNS (Domain Name System)!', 'DNS berfungsi menerjemahkan nama domain menjadi alamat IP numerik untuk routing.'),
(23, 2, 'Kapan kita harus menggunakan kabel UTP jenis crossover?', 'Digunakan untuk menghubungkan dua perangkat jaringan yang sejenis secara langsung.');
