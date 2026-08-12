import sqlite3
import json
from database import DB_NAME, generate_pnr

def search_flights(departure: str, destination: str) -> str:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, date, price, available_seats 
        FROM flights 
        WHERE departure = ? AND destination = ? COLLATE NOCASE
    ''', (departure, destination))
    
    results = cursor.fetchall()
    conn.close()
    
    if not results:
        return json.dumps({"error": f"{departure} konumundan {destination} konumuna uçuş bulunamadı."})
    
    flights = []
    for row in results:
        flights.append({
            "flight_id": row[0],
            "date": row[1],
            "price_usd": row[2],
            "available_seats": row[3]
        })
    return json.dumps({"flights": flights})

def book_ticket(flight_id: int, passenger_name: str) -> str:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('SELECT available_seats FROM flights WHERE id = ?', (flight_id,))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return json.dumps({"error": "Geçersiz uçuş numarası."})
        
    available_seats = result[0]
    if available_seats <= 0:
        conn.close()
        return json.dumps({"error": "Üzgünüz, bu uçuşta boş koltuk kalmamıştır."})
    
    pnr = generate_pnr()
    cursor.execute('UPDATE flights SET available_seats = available_seats - 1 WHERE id = ?', (flight_id,))
    cursor.execute('''
        INSERT INTO reservations (pnr, flight_id, passenger_name, status) 
        VALUES (?, ?, ?, ?)
    ''', (pnr, flight_id, passenger_name, "Confirmed"))
    
    conn.commit()
    conn.close()
    
    return json.dumps({
        "status": "success",
        "pnr_code": pnr,
        "message": f"{passenger_name} adına bilet başarıyla oluşturuldu."
    })

def check_reservation(pnr_code: str) -> str:
    """PNR kodu ile rezervasyon durumunu sorgular."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.passenger_name, r.status, f.departure, f.destination, f.date
        FROM reservations r
        JOIN flights f ON r.flight_id = f.id
        WHERE r.pnr = ?
    ''', (pnr_code,))
    
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        return json.dumps({"error": "Bu PNR koduna ait rezervasyon bulunamadı."})
        
    return json.dumps({
        "pnr_code": pnr_code,
        "passenger_name": result[0],
        "reservation_status": result[1],
        "departure": result[2],
        "destination": result[3],
        "date": result[4]
    })

available_functions = {
    "search_flights": search_flights,
    "book_ticket": book_ticket,
    "check_reservation": check_reservation
}

tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "search_flights",
            "description": "İki şehir arasındaki müsait uçuşları arar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "departure": {"type": "string", "description": "Kalkış şehri (örn. İstanbul)"},
                    "destination": {"type": "string", "description": "Varış şehri (örn. Londra)"}
                },
                "required": ["departure", "destination"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "book_ticket",
            "description": "Bir uçuş için bilet alır ve benzersiz bir PNR kodu oluşturur.",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_id": {"type": "integer", "description": "Bilet alınacak uçuşun numarası (ID)"},
                    "passenger_name": {"type": "string", "description": "Yolcunun tam adı"}
                },
                "required": ["flight_id", "passenger_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_reservation",
            "description": "PNR kodu kullanarak rezervasyon durumunu ve detaylarını sorgular.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pnr_code": {"type": "string", "description": "6 haneli PNR kodu"}
                },
                "required": ["pnr_code"]
            }
        }
    }
]
