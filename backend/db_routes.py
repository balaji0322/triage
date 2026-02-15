from flask import Blueprint, request, jsonify
import db_operations as db

# Create blueprint for database routes
db_routes = Blueprint('db_routes', __name__)

# ==================== HOSPITAL ENDPOINTS ====================

@db_routes.route('/hospital/all', methods=['GET'])
def get_all_hospitals():
    """Get all hospitals"""
    hospitals = db.get_all_hospitals()
    return jsonify({'hospitals': hospitals}), 200

@db_routes.route('/hospital/<hospital_id>', methods=['GET'])
def get_hospital_details(hospital_id):
    """Get hospital details"""
    hospital = db.get_hospital(hospital_id)
    if hospital:
        return jsonify(hospital), 200
    return jsonify({'error': 'Hospital not found'}), 404

@db_routes.route('/hospital/<hospital_id>/patients', methods=['GET'])
def get_hospital_patients_endpoint(hospital_id):
    """Get all patients for a hospital"""
    patients = db.get_hospital_patients(hospital_id)
    return jsonify({'patients': patients}), 200

@db_routes.route('/hospital/<hospital_id>/stats', methods=['GET'])
def get_hospital_stats_endpoint(hospital_id):
    """Get hospital statistics"""
    stats = db.get_hospital_stats(hospital_id)
    if stats:
        return jsonify(stats), 200
    return jsonify({'error': 'Hospital not found'}), 404

@db_routes.route('/hospital/<hospital_id>/triage', methods=['GET'])
def get_hospital_triage(hospital_id):
    """Get triage records for hospital"""
    limit = request.args.get('limit', 50, type=int)
    records = db.get_triage_by_hospital(hospital_id, limit)
    return jsonify({'triage_records': records}), 200

# ==================== AMBULANCE ENDPOINTS ====================

@db_routes.route('/ambulance/create', methods=['POST'])
def create_ambulance_endpoint():
    """Create new ambulance"""
    data = request.get_json()
    result = db.create_ambulance(
        data['ambulance_id'],
        data['unit_number'],
        data['hospital_id'],
        data['driver_name']
    )
    return jsonify(result), 201 if result.get('success') else 400

@db_routes.route('/ambulance/<ambulance_id>', methods=['GET'])
def get_ambulance_details(ambulance_id):
    """Get ambulance details"""
    ambulance = db.get_ambulance(ambulance_id)
    if ambulance:
        return jsonify(ambulance), 200
    return jsonify({'error': 'Ambulance not found'}), 404

@db_routes.route('/ambulance/<ambulance_id>/location', methods=['POST'])
def update_ambulance_location_endpoint(ambulance_id):
    """Update ambulance location"""
    data = request.get_json()
    result = db.update_ambulance_location(
        ambulance_id,
        data['latitude'],
        data['longitude'],
        data.get('speed_kmh', 0),
        data.get('heading_degrees', 0)
    )
    return jsonify(result), 200

@db_routes.route('/ambulance/<ambulance_id>/history', methods=['GET'])
def get_ambulance_history_endpoint(ambulance_id):
    """Get ambulance location history"""
    limit = request.args.get('limit', 100, type=int)
    history = db.get_ambulance_history(ambulance_id, limit)
    return jsonify({'history': history}), 200

@db_routes.route('/ambulance/<ambulance_id>/triage', methods=['GET'])
def get_ambulance_triage(ambulance_id):
    """Get triage records for ambulance"""
    limit = request.args.get('limit', 50, type=int)
    records = db.get_triage_by_ambulance(ambulance_id, limit)
    return jsonify({'triage_records': records}), 200

@db_routes.route('/ambulance/by-hospital/<hospital_id>', methods=['GET'])
def get_ambulances_by_hospital_endpoint(hospital_id):
    """Get all ambulances for a hospital"""
    ambulances = db.get_ambulances_by_hospital(hospital_id)
    return jsonify({'ambulances': ambulances}), 200

# ==================== PATIENT ENDPOINTS ====================

@db_routes.route('/patient/create', methods=['POST'])
def create_patient_endpoint():
    """Create new patient"""
    data = request.get_json()
    result = db.create_patient(
        data['patient_id'],
        data.get('name'),
        data.get('age'),
        data.get('gender'),
        data.get('hospital_id'),
        data.get('ambulance_id')
    )
    return jsonify(result), 201 if result.get('success') else 400

@db_routes.route('/patient/<patient_id>', methods=['GET'])
def get_patient_details(patient_id):
    """Get patient details"""
    patient = db.get_patient(patient_id)
    if patient:
        return jsonify(patient), 200
    return jsonify({'error': 'Patient not found'}), 404

# ==================== TRIAGE ENDPOINTS ====================

@db_routes.route('/triage/create', methods=['POST'])
def create_triage_endpoint():
    """Create triage record"""
    data = request.get_json()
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

@db_routes.route('/triage/<triage_id>', methods=['GET'])
def get_triage_details(triage_id):
    """Get triage record"""
    record = db.get_triage_record(triage_id)
    if record:
        return jsonify(record), 200
    return jsonify({'error': 'Triage record not found'}), 404
