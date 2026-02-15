from flask import Blueprint, request, jsonify
import db_operations as db
from database import get_connection
from auth import verify_password, create_session, validate_session, delete_session, hash_password

# Create blueprint for authentication routes
auth_routes = Blueprint('auth_routes', __name__)

# ==================== HOSPITAL REGISTRATION ====================

@auth_routes.route('/hospital/register', methods=['POST'])
def register_hospital():
    """Register a new hospital"""
    data = request.get_json()
    
    hospital_id = data.get('hospital_id')
    name = data.get('name')
    password = data.get('password')
    address = data.get('address')
    latitude = data.get('latitude', 0.0)
    longitude = data.get('longitude', 0.0)
    
    if not hospital_id or not password or not name:
        return jsonify({'success': False, 'error': 'Hospital ID, name, and password required'}), 400
        
    # Hash password
    password_hash = hash_password(password)
    
    result = db.create_hospital(
        hospital_id, name, password_hash, address, latitude, longitude
    )
    
    if result.get('success'):
        # Auto-login after registration
        token = create_session(hospital_id, 'hospital')
        return jsonify({
            'success': True, 
            'token': token,
            'user': {
                'id': hospital_id,
                'name': name,
                'type': 'hospital'
            }
        }), 201
    
    return jsonify(result), 400

# ==================== AMBULANCE REGISTRATION ====================

@auth_routes.route('/ambulance/register', methods=['POST'])
def register_ambulance():
    """Register a new ambulance"""
    data = request.get_json()
    
    ambulance_id = data.get('ambulance_id')
    unit_number = data.get('unit_number')
    password = data.get('password')
    hospital_id = data.get('hospital_id')
    driver_name = data.get('driver_name')
    
    if not ambulance_id or not password or not unit_number:
        return jsonify({'success': False, 'error': 'Ambulance ID, unit number, and password required'}), 400
        
    # Hash password
    password_hash = hash_password(password)
    
    result = db.create_ambulance(
        ambulance_id, unit_number, password_hash, hospital_id, driver_name
    )
    
    if result.get('success'):
        # Auto-login after registration
        token = create_session(ambulance_id, 'ambulance')
        return jsonify({
            'success': True, 
            'token': token,
            'user': {
                'id': ambulance_id,
                'name': unit_number,
                'type': 'ambulance',
                'hospital_id': hospital_id
            }
        }), 201
    
    return jsonify(result), 400

# ==================== HOSPITAL LOGIN ====================

@auth_routes.route('/hospital/login', methods=['POST'])
def hospital_login():
    """Hospital login endpoint"""
    data = request.get_json()
    hospital_id = data.get('hospital_id')
    password = data.get('password')
    
    if not hospital_id or not password:
        return jsonify({'success': False, 'error': 'Hospital ID and password required'}), 400
    
    # Get hospital from database
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM hospitals WHERE hospital_id = ? AND is_active = 1', (hospital_id,))
    hospital = cursor.fetchone()
    conn.close()
    
    if not hospital:
        return jsonify({'success': False, 'error': 'Invalid hospital ID or password'}), 401
    
    # Verify password
    if not verify_password(password, hospital['password_hash']):
        return jsonify({'success': False, 'error': 'Invalid hospital ID or password'}), 401
    
    # Create session
    token = create_session(hospital_id, 'hospital')
    
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'id': hospital['hospital_id'],
            'name': hospital['name'],
            'type': 'hospital'
        }
    }), 200

# ==================== AMBULANCE LOGIN ====================

@auth_routes.route('/ambulance/login', methods=['POST'])
def ambulance_login():
    """Ambulance login endpoint"""
    data = request.get_json()
    ambulance_id = data.get('ambulance_id')
    password = data.get('password')
    
    if not ambulance_id or not password:
        return jsonify({'success': False, 'error': 'Ambulance ID and password required'}), 400
    
    # Get ambulance from database
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM ambulances WHERE ambulance_id = ? AND is_active = 1', (ambulance_id,))
    ambulance = cursor.fetchone()
    conn.close()
    
    if not ambulance:
        return jsonify({'success': False, 'error': 'Invalid ambulance ID or password'}), 401
    
    # Verify password
    if not verify_password(password, ambulance['password_hash']):
        return jsonify({'success': False, 'error': 'Invalid ambulance ID or password'}), 401
    
    # Create session
    token = create_session(ambulance_id, 'ambulance')
    
    return jsonify({
        'success': True,
        'token': token,
        'user': {
            'id': ambulance['ambulance_id'],
            'name': ambulance['unit_number'],
            'type': 'ambulance',
            'hospital_id': ambulance['hospital_id']
        }
    }), 200

# ==================== LOGOUT ====================

@auth_routes.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint"""
    data = request.get_json()
    token = data.get('token')
    
    if token:
        delete_session(token)
    
    return jsonify({'success': True}), 200

# ==================== VERIFY SESSION ====================

@auth_routes.route('/verify', methods=['POST'])
def verify():
    """Verify session token"""
    data = request.get_json()
    token = data.get('token')
    
    if not token:
        return jsonify({'success': False, 'error': 'Token required'}), 400
    
    session = validate_session(token)
    
    if not session:
        return jsonify({'success': False, 'error': 'Invalid or expired token'}), 401
    
    return jsonify({
        'success': True,
        'user': {
            'id': session['user_id'],
            'type': session['user_type']
        }
    }), 200
