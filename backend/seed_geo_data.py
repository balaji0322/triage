from database import get_connection, init_database
from auth import hash_password

def seed_geo_data():
    """Seed database with geo-tagged hospitals and ambulances"""
    print("🌱 Seeding Geo-Location Data...")
    
    # Reset Database first to ensure clean state
    conn = get_connection()
    cursor = conn.cursor()
    
    # Clear existing data
    tables = ['emergency_alerts', 'ambulance_locations', 'triage_records', 'patients', 'ambulances', 'hospitals']
    for table in tables:
        cursor.execute(f'DELETE FROM {table}')
    
    # 1. Insert Hospitals (Bangalore Grid)
    hospitals = [
        # Central Bangalore
        ('HOSP-001', 'City General Hospital', hash_password('hospital001'), 'MG Road, Bangalore', 12.9716, 77.5946, 150),
        # North Bangalore
        ('HOSP-002', 'Metro Medical Center', hash_password('hospital002'), 'Yeshwanthpur, Bangalore', 13.0100, 77.5500, 200),
        # South-East Bangalore
        ('HOSP-003', 'Sunrise Trauma Center', hash_password('hospital003'), 'Koramangala, Bangalore', 12.9100, 77.6400, 120)
    ]
    
    cursor.executemany('''
        INSERT INTO hospitals (hospital_id, name, password_hash, address, latitude, longitude, capacity, current_load, is_active)
        VALUES (?, ?, ?, ?, ?, ?, ?, 0, 1)
    ''', hospitals)
    print("✅ Created 3 Hospitals")
    
    # 2. Insert Ambulances (Placed near hospitals)
    ambulances = [
        # AMB-001 near City General
        ('AMB-001', 'KA-01-AB-1001', hash_password('ambulance001'), 'HOSP-001', 'John Doe', 12.9720, 77.5950),
        # AMB-002 near Metro Medical
        ('AMB-002', 'KA-02-CD-2002', hash_password('ambulance002'), 'HOSP-002', 'Jane Smith', 13.0080, 77.5510),
        # AMB-003 near Sunrise
        ('AMB-003', 'KA-03-EF-3003', hash_password('ambulance003'), 'HOSP-003', 'Mike Johnson', 12.9150, 77.6380)
    ]
    
    cursor.executemany('''
        INSERT INTO ambulances (ambulance_id, unit_number, password_hash, hospital_id, driver_name, status, 
                               current_latitude, current_longitude, speed_kmh, is_active)
        VALUES (?, ?, ?, ?, ?, 'IDLE', ?, ?, 0, 1)
    ''', ambulances)
    print("✅ Created 3 Ambulances")
    
    conn.commit()
    conn.close()
    
    print("\n📝 CREDENTIALS:")
    print("----------------------------------------------------------------")
    print("1. CENTRAL | Hosp: HOSP-001 / hospital001 | Amb: AMB-001 / ambulance001")
    print("2. NORTH   | Hosp: HOSP-002 / hospital002 | Amb: AMB-002 / ambulance002")
    print("3. SOUTH   | Hosp: HOSP-003 / hospital003 | Amb: AMB-003 / ambulance003")
    print("----------------------------------------------------------------")

if __name__ == '__main__':
    seed_geo_data()
