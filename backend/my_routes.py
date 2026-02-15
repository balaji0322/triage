from flask import Blueprint, request, jsonify
from auth_middleware import require_auth, get_current_user
import db_operations as db

# Create blueprint for user-specific routes
my_routes = Blueprint('my_routes', __name__)

# ==================== USER PROFILE ====================

@my_routes.route('/profile', methods=['GET'])
@require_auth()
def get_my_profile():
    """Get logged-in user's profile"""
    user = get_current_user()
    
    if user['type'] == 'hospital':
        profile = db.get_hospital(user['id'])
    elif user['type'] == 'ambulance':
        profile = db.get_ambulance(user['id'])
    else:
        return jsonify({'error': 'Invalid user type'}), 400
    
    if profile:
        # Remove sensitive data
        if 'password_hash' in profile:
            del profile['password_hash']
        return jsonify({'profile': profile}), 200
    
    return jsonify({'error': 'Profile not found'}), 404

# ==================== MY PATIENTS ====================

@my_routes.route('/patients', methods=['GET'])
@require_auth()
def get_my_patients():
    """Get patients for logged-in user"""
    user = get_current_user()
    
    if user['type'] == 'hospital':
        patients = db.get_hospital_patients(user['id'])
    elif user['type'] == 'ambulance':
        # Get patients transported by this ambulance
        patients = db.get_ambulance_patients(user['id'])
    else:
        return jsonify({'error': 'Invalid user type'}), 400
    
    return jsonify({'patients': patients, 'count': len(patients)}), 200

# ==================== MY TRIAGE RECORDS ====================

@my_routes.route('/triage', methods=['GET'])
@require_auth()
def get_my_triage():
    """Get triage records for logged-in user"""
    user = get_current_user()
    limit = request.args.get('limit', 50, type=int)
    
    if user['type'] == 'hospital':
        records = db.get_triage_by_hospital(user['id'], limit)
    elif user['type'] == 'ambulance':
        records = db.get_triage_by_ambulance(user['id'], limit)
    else:
        return jsonify({'error': 'Invalid user type'}), 400
    
    return jsonify({'triage_records': records, 'count': len(records)}), 200

# ==================== MY STATISTICS ====================

@my_routes.route('/stats', methods=['GET'])
@require_auth()
def get_my_stats():
    """Get statistics for logged-in user"""
    user = get_current_user()
    
    if user['type'] == 'hospital':
        stats = db.get_hospital_stats(user['id'])
        if stats:
            return jsonify(stats), 200
        return jsonify({'error': 'Stats not found'}), 404
    
    elif user['type'] == 'ambulance':
        # Get ambulance-specific stats
        ambulance = db.get_ambulance(user['id'])
        triage_records = db.get_triage_by_ambulance(user['id'], 1000)
        
        stats = {
            'ambulance_id': user['id'],
            'unit_number': ambulance.get('unit_number'),
            'hospital_id': ambulance.get('hospital_id'),
            'status': ambulance.get('status'),
            'total_patients': len(triage_records),
            'high_risk': len([r for r in triage_records if r.get('risk_level') == 'HIGH']),
            'medium_risk': len([r for r in triage_records if r.get('risk_level') == 'MEDIUM']),
            'low_risk': len([r for r in triage_records if r.get('risk_level') == 'LOW'])
        }
        return jsonify(stats), 200
    
    return jsonify({'error': 'Invalid user type'}), 400

# ==================== MY AMBULANCES (Hospital Only) ====================

@my_routes.route('/ambulances', methods=['GET'])
@require_auth('hospital')
def get_my_ambulances():
    """Get ambulances for logged-in hospital"""
    user = get_current_user()
    ambulances = db.get_ambulances_by_hospital(user['id'])
    return jsonify({'ambulances': ambulances, 'count': len(ambulances)}), 200

# ==================== CREATE PATIENT (Auto-assign to logged-in user) ====================

@my_routes.route('/patient/create', methods=['POST'])
@require_auth()
def create_my_patient():
    """Create patient and auto-assign to logged-in user"""
    user = get_current_user()
    data = request.get_json()
    
    # Auto-assign to logged-in user
    if user['type'] == 'hospital':
        data['hospital_id'] = user['id']
    elif user['type'] == 'ambulance':
        data['ambulance_id'] = user['id']
        # Also get ambulance's hospital
        ambulance = db.get_ambulance(user['id'])
        if ambulance:
            data['hospital_id'] = ambulance.get('hospital_id')
    
    result = db.create_patient(
        data['patient_id'],
        data.get('name'),
        data.get('age'),
        data.get('gender'),
        data.get('hospital_id'),
        data.get('ambulance_id')
    )
    
    return jsonify(result), 201 if result.get('success') else 400

# ==================== CREATE TRIAGE (Auto-assign to logged-in user) ====================

@my_routes.route('/triage/create', methods=['POST'])
@require_auth()
def create_my_triage():
    """Create triage record and auto-assign to logged-in user"""
    user = get_current_user()
    data = request.get_json()
    
    # Auto-assign to logged-in user
    if user['type'] == 'hospital':
        data['hospital_id'] = user['id']
    elif user['type'] == 'ambulance':
        data['ambulance_id'] = user['id']
        # Also get ambulance's hospital
        ambulance = db.get_ambulance(user['id'])
        if ambulance:
            data['hospital_id'] = ambulance.get('hospital_id')
    
    result = db.create_triage_record(
        data['triage_id'],
        data['patient_id'],
        data['hospital_id'],
        data.get('ambulance_id'),
        data['risk_level'],
        data['priority'],
        data['confidence'],
        data['symptoms'],
        data['department'],
        data['estimated_wait_time'],
        data.get('vitals'),
        data['clinical_reasoning']
    )
    
    return jsonify(result), 201 if result.get('success') else 400
