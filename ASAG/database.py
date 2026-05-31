import mysql.connector
from mysql.connector import Error

# buat dan jalankan terlebih dahulu skema database untuk ASAG
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            port=3306,       
            database='lms_asag',
            user='root',
            password='', # Sesuaikan dengan password root Anda jika ada
        collation='utf8mb4_general_ci'        
        )
        
        if connection.is_connected(): 
            return connection
    except Error as e:
        print(f"Error Database Detail: {e}") 
        return None