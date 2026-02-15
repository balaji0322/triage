from database import get_connection
import json
from datetime import datetime

# ==================== HOSPITAL OPERATIONS ====================

def create_hospital(hospital_id, name, password_hash, address, latitude, longitude, capacity=100):
    """Create a new hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO hospitals (hospital_id, name, password_hash, address, latitude, longitude, capacity, current_load, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, 1)
        ''', (hospital_id, name, password_hash, address, latitude, longitude, capacity))
        
        conn.commit()
        return {'success': True, 'hospital_id': hospital_id}
    except sqlite3.IntegrityError:
        return {'success': False, 'error': 'Hospital ID already exists'}
    finally:
        conn.close()

def get_hospital(hospital_id):
    """Get hospital by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM hospitals WHERE hospital_id = ?', (hospital_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def get_all_hospitals():
    """Get all hospitals"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM hospitals ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_hospital_patients(hospital_id):
    """Get all patients for a hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.*, t.risk_level, t.priority, t.created_at as triage_time
        FROM patients p
        LEFT JOIN triage_records t ON p.patient_id = t.patient_id
        WHERE p.hospital_id = ?
        ORDER BY t.created_at DESC
    ''', (hospital_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_hospital_stats(hospital_id):
    """Get hospital statistics"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            h.name,
            h.capacity,
            h.current_load,
            COUNT(DISTINCT p.id) as total_patients,
            COUNT(DISTINCT CASE WHEN t.risk_level = 'HIGH' THEN t.id END) as high_risk,
            COUNT(DISTINCT CASE WHEN t.risk_level = 'MEDIUM' THEN t.id END) as medium_risk,
            COUNT(DISTINCT CASE WHEN t.risk_level = 'LOW' THEN t.id END) as low_risk
        FROM hospitals h
        LEFT JOIN patients p ON h.hospital_id = p.hospital_id
        LEFT JOIN triage_records t ON p.patient_id = t.patient_id
        WHERE h.hospital_id = ?
        GROUP BY h.hospital_id
    ''', (hospital_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

# ==================== AMBULANCE OPERATIONS ====================

def create_ambulance(ambulance_id, unit_number, password_hash, hospital_id, driver_name):
    """Create a new ambulance"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO ambulances (ambulance_id, unit_number, password_hash, hospital_id, driver_name, status, is_active)
            VALUES (?, ?, ?, ?, ?, 'IDLE', 1)
        ''', (ambulance_id, unit_number, password_hash, hospital_id, driver_name))
        
        conn.commit()
        return {'success': True, 'ambulance_id': ambulance_id}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def get_ambulance(ambulance_id):
    """Get ambulance by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM ambulances WHERE ambulance_id = ?', (ambulance_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def update_ambulance_location(ambulance_id, latitude, longitude, speed_kmh=0, heading_degrees=0):
    """Update ambulance location"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Update current location in ambulances table
    cursor.execute('''
        UPDATE ambulances 
        SET current_latitude = ?, current_longitude = ?, speed_kmh = ?, updated_at = CURRENT_TIMESTAMP
        WHERE ambulance_id = ?
    ''', (latitude, longitude, speed_kmh, ambulance_id))
    
    # Insert into location history
    cursor.execute('''
        INSERT INTO ambulance_locations (ambulance_id, latitude, longitude, speed_kmh, heading_degrees)
        VALUES (?, ?, ?, ?, ?)
    ''', (ambulance_id, latitude, longitude, speed_kmh, heading_degrees))
    
    conn.commit()
    conn.close()
    
    return {'success': True}

# ==================== ALERT OPERATIONS ====================

def create_alert(alert_id, sender_id, receiver_id, severity, message, latitude, longitude, patient_id=None):
    """Create a new emergency alert"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO emergency_alerts 
            (alert_id, sender_id, receiver_id, severity, message, latitude, longitude, patient_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (alert_id, sender_id, receiver_id, severity, message, latitude, longitude, patient_id))
        
        conn.commit()
        return {'success': True, 'alert_id': alert_id}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def get_hospital_alerts(hospital_id, limit=50):
    """Get alerts for a hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.*, amb.unit_number as ambulance_unit
        FROM emergency_alerts a
        JOIN ambulances amb ON a.sender_id = amb.ambulance_id
        WHERE a.receiver_id = ?
        ORDER BY a.created_at DESC
        LIMIT ?
    ''', (hospital_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def update_alert_status(alert_id, status):
    """Update alert status"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE emergency_alerts SET status = ? WHERE alert_id = ?
    ''', (status, alert_id))
    
    conn.commit()
    conn.close()
    
    return {'success': True}

def get_ambulance_history(ambulance_id, limit=100):
    """Get ambulance location history"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM ambulance_locations 
        WHERE ambulance_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (ambulance_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_ambulances_by_hospital(hospital_id):
    """Get all ambulances for a hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM ambulances WHERE hospital_id = ?', (hospital_id,))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

# ==================== PATIENT OPERATIONS ====================

def create_patient(patient_id, name, age, gender, hospital_id=None, ambulance_id=None):
    """Create a new patient"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO patients (patient_id, name, age, gender, hospital_id, ambulance_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (patient_id, name, age, gender, hospital_id, ambulance_id))
        
        conn.commit()
        return {'success': True, 'patient_id': patient_id}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def get_patient(patient_id):
    """Get patient by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM patients WHERE patient_id = ?', (patient_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def assign_patient_to_hospital(patient_id, hospital_id):
    """Assign patient to hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('UPDATE patients SET hospital_id = ? WHERE patient_id = ?', (hospital_id, patient_id))
    conn.commit()
    conn.close()
    
    return {'success': True}

def assign_patient_to_ambulance(patient_id, ambulance_id):
    """Assign patient to ambulance"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('UPDATE patients SET ambulance_id = ? WHERE patient_id = ?', (ambulance_id, patient_id))
    conn.commit()
    conn.close()
    
    return {'success': True}

def get_ambulance_patients(ambulance_id):
    """Get all patients transported by an ambulance"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.*, t.risk_level, t.priority, t.created_at as triage_time
        FROM patients p
        LEFT JOIN triage_records t ON p.patient_id = t.patient_id
        WHERE p.ambulance_id = ?
        ORDER BY t.created_at DESC
    ''', (ambulance_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

# ==================== TRIAGE OPERATIONS ====================

def create_triage_record(triage_id, patient_id, hospital_id, ambulance_id, risk_level, 
                        priority, confidence, symptoms, department, estimated_wait_time, 
                        vitals, clinical_reasoning):
    """Create a new triage record"""
    conn = get_connection()
    cursor = conn.cursor()
    
    vitals_json = json.dumps(vitals) if vitals else None
    
    try:
        cursor.execute('''
            INSERT INTO triage_records 
            (triage_id, patient_id, hospital_id, ambulance_id, risk_level, priority, 
             confidence, symptoms, department, estimated_wait_time, vitals_json, clinical_reasoning)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (triage_id, patient_id, hospital_id, ambulance_id, risk_level, priority, 
              confidence, symptoms, department, estimated_wait_time, vitals_json, clinical_reasoning))
        
        conn.commit()
        return {'success': True, 'triage_id': triage_id}
    except Exception as e:
        return {'success': False, 'error': str(e)}
    finally:
        conn.close()

def get_triage_record(triage_id):
    """Get triage record by ID"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM triage_records WHERE triage_id = ?', (triage_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        record = dict(row)
        if record.get('vitals_json'):
            record['vitals'] = json.loads(record['vitals_json'])
        return record
    return None

def get_triage_by_hospital(hospital_id, limit=50):
    """Get all triage records for a hospital"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT t.*, p.name, p.age, p.gender
        FROM triage_records t
        JOIN patients p ON t.patient_id = p.patient_id
        WHERE t.hospital_id = ?
        ORDER BY t.created_at DESC
        LIMIT ?
    ''', (hospital_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    records = []
    for row in rows:
        record = dict(row)
        if record.get('vitals_json'):
            record['vitals'] = json.loads(record['vitals_json'])
        records.append(record)
    
    return records

def get_triage_by_ambulance(ambulance_id, limit=50):
    """Get all triage records for an ambulance"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT t.*, p.name, p.age, p.gender
        FROM triage_records t
        JOIN patients p ON t.patient_id = p.patient_id
        WHERE t.ambulance_id = ?
        ORDER BY t.created_at DESC
        LIMIT ?
    ''', (ambulance_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    records = []
    for row in rows:
        record = dict(row)
        if record.get('vitals_json'):
            record['vitals'] = json.loads(record['vitals_json'])
        records.append(record)
    
    return records
