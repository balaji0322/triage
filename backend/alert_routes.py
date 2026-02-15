from flask import Blueprint, request, jsonify
from auth_middleware import require_auth, get_current_user
import db_operations as db
import uuid

# Create blueprint for alert routes
alert_routes = Blueprint('alert_routes', __name__)

# ==================== CREATE ALERT ====================

@alert_routes.route('/create', methods=['POST'])
@require_auth('ambulance')
def create_alert():
    """Create a new emergency alert (Ambulance only)"""
    user = get_current_user()
    data = request.get_json()
    
    sender_id = user['id']
    receiver_id = data.get('hospital_id')
    severity = data.get('severity', 'HIGH')
    message = data.get('message')
    latitude = data.get('latitude')
    longitude = data.get('longitude')
    patient_id = data.get('patient_id')
    
    if not receiver_id or not message:
        return jsonify({'success': False, 'error': 'Hospital ID and message required'}), 400
    
    # Generate unique alert ID
    alert_id = f"ALERT-{uuid.uuid4().hex[:8].upper()}"
    
    result = db.create_alert(
        alert_id, sender_id, receiver_id, severity, message, latitude, longitude, patient_id
    )
    
    if result.get('success'):
        return jsonify(result), 201
    return jsonify(result), 400

# ==================== GET HOSPITAL ALERTS ====================

@alert_routes.route('/hospital', methods=['GET'])
@require_auth('hospital')
def get_hospital_alerts():
    """Get alerts for logged-in hospital"""
    user = get_current_user()
    limit = request.args.get('limit', 50, type=int)
    
    alerts = db.get_hospital_alerts(user['id'], limit)
    
    return jsonify({'alerts': alerts, 'count': len(alerts)}), 200

# ==================== UPDATE ALERT STATUS ====================

@alert_routes.route('/<alert_id>/status', methods=['PUT'])
@require_auth('hospital')
def update_alert_status(alert_id):
    """Update alert status (Hospital only)"""
    data = request.get_json()
    status = data.get('status')
    
    if not status:
        return jsonify({'success': False, 'error': 'Status required'}), 400
        
    result = db.update_alert_status(alert_id, status)
    
    return jsonify(result), 200
