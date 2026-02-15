from flask import Flask, request, jsonify
from flask_cors import CORS
from inference import TriageInferenceEngine
import traceback

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize the triage engine
triage_engine = TriageInferenceEngine()

# Try to load ML model (optional, falls back to rules)
try:
    triage_engine.load_ml_model()
    print("✓ ML model loaded successfully")
except Exception as e:
    print(f"⚠ ML model not available: {e}")
    print("✓ Using rules-based inference")

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Triage System',
        'version': '2.0'
    }), 200

@app.route('/api/triage/analyze', methods=['POST'])
def analyze_triage():
    """
    Main triage analysis endpoint
    """
    try:
        # Get patient data from request
        patient_data = request.get_json()
        
        if not patient_data:
            return jsonify({'error': 'No patient data provided'}), 400
        
        # Validate required fields
        required_fields = ['patient_id', 'age', 'gender', 'symptoms', 'vitals']
        missing_fields = [field for field in required_fields if field not in patient_data]
        
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate vitals
        required_vitals = ['blood_pressure_systolic', 'blood_pressure_diastolic', 
                          'heart_rate', 'temperature', 'spo2', 'respiratory_rate']
        vitals = patient_data.get('vitals', {})
        missing_vitals = [v for v in required_vitals if v not in vitals]
        
        if missing_vitals:
            return jsonify({
                'error': f'Missing vital signs: {", ".join(missing_vitals)}'
            }), 400
        
        print(f"\n{'='*70}")
        print(f"ANALYZING PATIENT: {patient_data.get('patient_id')}")
        print(f"Age: {patient_data.get('age')}, Gender: {patient_data.get('gender')}")
        print(f"Symptoms: {patient_data.get('symptoms')[:100]}...")
        print(f"BP: {vitals.get('blood_pressure_systolic')}/{vitals.get('blood_pressure_diastolic')}")
        print(f"HR: {vitals.get('heart_rate')}, Temp: {vitals.get('temperature')}°F")
        print(f"SpO2: {vitals.get('spo2')}%, RR: {vitals.get('respiratory_rate')}")
        print(f"{'='*70}\n")
        
        # Perform analysis
        result = triage_engine.analyze_patient(patient_data)
        
        # Log result
        print(f"RESULT: {result['classification']['risk_level']} Risk")
        print(f"Department: {result['department']['primary']}")
        print(f"Confidence: {result['classification']['confidence']:.2%}")
        print(f"Source: {result.get('source', 'unknown')}\n")
        
        return jsonify(result), 200
        
    except Exception as e:
        # Log detailed error
        print(f"\n{'='*70}")
        print("ERROR IN TRIAGE ANALYSIS:")
        print(traceback.format_exc())
        print(f"{'='*70}\n")
        
        return jsonify({
            'error': 'Analysis failed',
            'message': str(e),
            'details': traceback.format_exc() if app.debug else None
        }), 500

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """
    Get dashboard statistics
    """
    # Mock data for now - you can replace with real database queries
    stats = {
        'queue': {
            'high': 2,
            'medium': 5,
            'low': 3,
            'total': 10,
            'avgWait': 15
        },
        'deptLoad': [
            {'name': 'Emergency', 'capacity': 78},
            {'name': 'Cardiology', 'capacity': 45},
            {'name': 'General Medicine', 'capacity': 62},
            {'name': 'Neurology', 'capacity': 30}
        ],
        'systemMetrics': {
            'avgAnalysisTime': 850,  # milliseconds
            'accuracy': 0.94,
            'patientsToday': 47
        }
    }
    
    return jsonify(stats), 200

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🏥 AI-POWERED SMART PATIENT TRIAGE SYSTEM")
    print("="*70)
    print("\nBackend Server Starting...")
    print("✓ Flask initialized")
    print("✓ CORS enabled")
    print("✓ Triage engine ready")
    print(f"\n🌐 Server running on: http://localhost:5000")
    print(f"📡 API endpoint: http://localhost:5000/api/triage/analyze")
    print(f"💚 Health check: http://localhost:5000/api/health")
    print("\nPress CTRL+C to stop the server\n")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)