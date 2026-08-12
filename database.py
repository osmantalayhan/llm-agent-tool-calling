import sqlite3
import random
import string

DB_NAME = "airport.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS flights (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            departure TEXT,
            destination TEXT,
            date TEXT,
            price REAL,
            available_seats INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reservations (
            pnr TEXT PRIMARY KEY,
            flight_id INTEGER,
            passenger_name TEXT,
            status TEXT,
            FOREIGN KEY(flight_id) REFERENCES flights(id)
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM flights")
    if cursor.fetchone()[0] == 0:
        flights = [
            ("İstanbul", "Londra", "2026-08-10", 250.0, 5),
            ("İstanbul", "New York", "2026-08-11", 750.0, 2),
            ("Ankara", "Berlin", "2026-08-12", 180.0, 10),
            ("Londra", "İstanbul", "2026-08-15", 220.0, 0)
        ]
        cursor.executemany('''
            INSERT INTO flights (departure, destination, date, price, available_seats) 
            VALUES (?, ?, ?, ?, ?)
        ''', flights)
        conn.commit()
    
    conn.close()

def generate_pnr():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

if __name__ == "__main__":
    init_db()
    print("Veritabanı ve örnek veriler başarıyla oluşturuldu.")
