import sqlite3
import json
from datetime import datetime
from pathlib import Path

# Database file path
DB_PATH = Path(__file__).parent / 'triage.db'

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

def init_database():
    """Initialize database with schema"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Table 1: Hospitals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hospitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(200) NOT NULL,
            password_hash TEXT,
            address TEXT,
            latitude REAL,
            longitude REAL,
            capacity INTEGER DEFAULT 100,
            current_load INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table 2: Ambulances
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ambulances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ambulance_id VARCHAR(50) UNIQUE NOT NULL,
            unit_number VARCHAR(50) NOT NULL,
            password_hash TEXT,
            hospital_id VARCHAR(50),
            driver_name VARCHAR(100),
            status VARCHAR(20) DEFAULT 'IDLE',
            current_latitude REAL,
            current_longitude REAL,
            speed_kmh REAL DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id)
        )
    ''')
    
    # Table 3: Patients
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(200),
            age INTEGER,
            gender VARCHAR(20),
            hospital_id VARCHAR(50),
            ambulance_id VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id),
            FOREIGN KEY (ambulance_id) REFERENCES ambulances(ambulance_id)
        )
    ''')
    
    # Table 4: Triage Records
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS triage_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            triage_id VARCHAR(50) UNIQUE NOT NULL,
            patient_id VARCHAR(50) NOT NULL,
            hospital_id VARCHAR(50) NOT NULL,
            ambulance_id VARCHAR(50),
            risk_level VARCHAR(20),
            priority VARCHAR(20),
            confidence REAL,
            symptoms TEXT,
            department VARCHAR(100),
            estimated_wait_time VARCHAR(50),
            vitals_json TEXT,
            clinical_reasoning TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id),
            FOREIGN KEY (ambulance_id) REFERENCES ambulances(ambulance_id)
        )
    ''')
    
    # Table 5: Ambulance Locations (Tracking History)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ambulance_locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ambulance_id VARCHAR(50) NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            speed_kmh REAL,
            heading_degrees REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ambulance_id) REFERENCES ambulances(ambulance_id)
        )
    ''')

    # Table 6: Emergency Alerts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emergency_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_id VARCHAR(50) UNIQUE NOT NULL,
            sender_id VARCHAR(50) NOT NULL,
            receiver_id VARCHAR(50) NOT NULL,
            patient_id VARCHAR(50),
            severity VARCHAR(20),
            message TEXT,
            status VARCHAR(20) DEFAULT 'PENDING',
            latitude REAL,
            longitude REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES ambulances(ambulance_id),
            FOREIGN KEY (receiver_id) REFERENCES hospitals(hospital_id)
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ Database initialized successfully")

def seed_sample_data():
    """Insert sample data for testing"""
    from auth import hash_password
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM hospitals")
    if cursor.fetchone()[0] > 0:
        print("ℹ️  Sample data already exists")
        conn.close()
        return
    
    # Insert Hospitals with passwords
    hospitals = [
        ('HOSP-001', 'City General Hospital', hash_password('hospital001'), '123 Main St, Bangalore', 12.9716, 77.5946, 150, 0, 1),
        ('HOSP-002', 'Metro Medical Center', hash_password('hospital002'), '456 Park Ave, Bangalore', 12.9800, 77.6000, 200, 0, 1)
    ]
    
    cursor.executemany('''
        INSERT INTO hospitals (hospital_id, name, password_hash, address, latitude, longitude, capacity, current_load, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', hospitals)
    
    # Insert Ambulances with passwords
    ambulances = [
        ('AMB-001', 'KA-01-AB-1234', hash_password('ambulance001'), 'HOSP-001', 'John Doe', 'IDLE', 12.9516, 77.5746, 0, 1),
        ('AMB-002', 'KA-01-CD-5678', hash_password('ambulance002'), 'HOSP-001', 'Jane Smith', 'IDLE', 12.9716, 77.5946, 0, 1),
        ('AMB-003', 'KA-01-EF-9012', hash_password('ambulance003'), 'HOSP-002', 'Mike Johnson', 'IDLE', 12.9800, 77.6000, 0, 1)
    ]
    
    cursor.executemany('''
        INSERT INTO ambulances (ambulance_id, unit_number, password_hash, hospital_id, driver_name, status, 
                               current_latitude, current_longitude, speed_kmh, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', ambulances)
    
    conn.commit()
    conn.close()
    
    print("✅ Sample data inserted successfully")
    print("\n📝 Sample Credentials:")
    print("   Hospital: HOSP-001 / hospital001")
    print("   Hospital: HOSP-002 / hospital002")
    print("   Ambulance: AMB-001 / ambulance001")
    print("   Ambulance: AMB-002 / ambulance002")
    print("   Ambulance: AMB-003 / ambulance003")

def reset_database():
    """Drop all tables and reinitialize (for testing)"""
    conn = get_connection()
    cursor = conn.cursor()
    
    tables = ['ambulance_locations', 'triage_records', 'patients', 'ambulances', 'hospitals']
    for table in tables:
        cursor.execute(f'DROP TABLE IF EXISTS {table}')
    
    conn.commit()
    conn.close()
    
    print("✅ Database reset")
    init_database()
    seed_sample_data()

if __name__ == '__main__':
    print("\n" + "="*70)
    print("DATABASE INITIALIZATION")
    print("="*70 + "\n")
    
    init_database()
    seed_sample_data()
    
    print("\n" + "="*70)
    print("DATABASE READY")
    print("="*70 + "\n")
