import sqlite3
import os

DB_NAME = "forensics.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # CAN bus messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS can_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            arbitration_id TEXT NOT NULL,
            data TEXT NOT NULL,
            channel TEXT,
            decoded_signal TEXT,
            captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # OBD-II diagnostic trouble codes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dtc_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL,
            description TEXT,
            severity TEXT,
            system TEXT,
            captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Vehicle events table (speed, braking, acceleration)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicle_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            value REAL,
            unit TEXT,
            timestamp REAL,
            flag TEXT,
            captured_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Forensic reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT NOT NULL,
            generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            summary TEXT,
            findings TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("Forensics database initialized successfully!")

def save_can_message(timestamp, arbitration_id, data, channel=None, decoded_signal=None):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO can_messages (timestamp, arbitration_id, data, channel, decoded_signal)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, arbitration_id, data, channel, decoded_signal))
    conn.commit()
    conn.close()

def save_dtc_code(code, description=None, severity=None, system=None):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO dtc_codes (code, description, severity, system)
        VALUES (?, ?, ?, ?)
    ''', (code, description, severity, system))
    conn.commit()
    conn.close()

def save_vehicle_event(event_type, value, unit, timestamp, flag=None):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO vehicle_events (event_type, value, unit, timestamp, flag)
        VALUES (?, ?, ?, ?, ?)
    ''', (event_type, value, unit, timestamp, flag))
    conn.commit()
    conn.close()

def get_all_can_messages():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM can_messages ORDER BY timestamp")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_all_dtc_codes():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM dtc_codes")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_all_vehicle_events():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicle_events ORDER BY timestamp")
    rows = cursor.fetchall()
    conn.close()
    return rows

def save_report(report_name, summary, findings):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO reports (report_name, summary, findings)
        VALUES (?, ?, ?)
    ''', (report_name, summary, findings))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
