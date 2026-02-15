from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from clinical_rules import ClinicalRulesEngine
from document_processor import DocumentProcessor
import os 
import base64
from dotenv import load_dotenv
# import database
# from db_routes import db_routes
# from auth_routes import auth_routes
# from my_routes import my_routes
# from alert_routes import alert_routes

load_dotenv()
app = Flask(__name__)

# Initialize clinical rules engine
clinical_engine = ClinicalRulesEngine()

# Enable CORS
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"],
    }
})
doc_processor = DocumentProcessor(gemini_api_key='[ENCRYPTION_KEY]')

# Initialize database
# database.init_database()

# Register database routes
# app.register_blueprint(db_routes, url_prefix='/api')

# Register authentication routes
# app.register_blueprint(auth_routes, url_prefix='/api/auth')

# Register user-specific routes
# app.register_blueprint(my_routes, url_prefix='/api/my')

# Register alert routes
# app.register_blueprint(alert_routes, url_prefix='/api/alerts')


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'AI Triage System'}), 200

@app.route('/api/triage/analyze', methods=['POST', 'OPTIONS'])
def analyze_triage():
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        
        print("\n" + "="*70)
        print("RECEIVED REQUEST:")
        # Parse age safely
        try:
            age = int(data.get('age', 0))
        except (ValueError, TypeError):
            age = 0
            
        print(f"Patient ID: {data.get('patient_id')}")
        print(f"Age: {age}, Gender: {data.get('gender')}")
        print(f"Symptoms: {data.get('symptoms', '')[:100]}")
        
        # Get vitals
        vitals = data.get('vitals', {})
        bp_sys = int(vitals.get('blood_pressure_systolic', 120))
        hr = int(vitals.get('heart_rate', 70))
        temp = float(vitals.get('temperature', 98.6))
        spo2 = int(vitals.get('spo2', 98))
        
        print(f"Vitals: BP {bp_sys}, HR {hr}, Temp {temp}, SpO2 {spo2}")
        
        # ===================================================================
        # STEP 1: CLINICAL RULES EVALUATION (Evidence-Based Medicine)
        # ===================================================================
        print("\n🔍 Evaluating clinical decision rules...")
        clinical_eval = clinical_engine.evaluate_patient(data)
        
        if clinical_eval['override']:
            # Clinical rules detected a critical condition - use that assessment
            print(f"⚠️  CLINICAL OVERRIDE: {clinical_eval['rules_triggered']}")
            risk_level = clinical_eval['risk_level']
            priority = clinical_eval['priority']
            department = clinical_eval['department']
            confidence = clinical_eval['confidence']
            protocols = clinical_eval['protocols']
            clinical_reasoning = clinical_eval['clinical_reasoning']
            
            # Set wait time based on priority
            if priority == 'P1-IMMEDIATE':
                wait_time = '0-15 minutes'
            elif priority == 'P2-URGENT':
                wait_time = '15-30 minutes'
            else:
                wait_time = '30-90 minutes'
            
            # Build factors from clinical reasoning
            factors = clinical_eval['rules_triggered']
            
            # Set normalized risk probabilities for HIGH risk from clinical rules
            risk_probs = {'high': 75, 'medium': 20, 'low': 5}
            
            print(f"✅ Clinical Assessment: {risk_level} RISK - {priority}")
        
        else:
            # No critical clinical rules triggered - use scoring algorithm
            print("📊 Using vital signs scoring algorithm...")
            
            # Simple risk calculation
            risk_score = 0
            factors = []
            
            # Check vitals
            if bp_sys >= 180 or bp_sys < 90:
                risk_score += 30
                factors.append(f"Critical blood pressure: {bp_sys} mmHg")
            elif bp_sys >= 140:
                risk_score += 15
                factors.append(f"Elevated blood pressure: {bp_sys} mmHg")
            
            if hr > 120 or hr < 50:
                risk_score += 30
                factors.append(f"Abnormal heart rate: {hr} BPM")
            elif hr > 100:
                risk_score += 15
                factors.append(f"Elevated heart rate: {hr} BPM")
            
            if temp >= 103:
                risk_score += 25
                factors.append(f"High fever: {temp}°F")
            elif temp >= 100.4:
                risk_score += 15
                factors.append(f"Fever: {temp}°F")
            
            if spo2 < 92:
                risk_score += 30
                factors.append(f"Low oxygen: {spo2}%")
            elif spo2 < 95:
                risk_score += 10
                factors.append(f"Borderline oxygen: {spo2}%")
            
            # Check symptoms with expanded vocabulary
            symptoms_text = str(data.get('symptoms', '')).lower()
            
            # HIGH RISK KEYWORDS (+40 points)
            high_risk_keywords = [
                'chest pain', 'heart attack', 'stroke', 'unconscious', 'unresponsive', 
                'not breathing', 'severe bleeding', 'heavy bleeding', 'head injury', 
                'seizure', 'convulsing', 'blue', 'cyanosis', 'poison', 'overdose', 
                'suicide', 'hanging', 'drowning', 'burn', 'explosion', 'crushed',
                'amputation', 'paralysis', 'slurred', 'facial droop', 'severe pain',
                'thunderclap headache', 'worst headache', 'stabbing', 'tearing',
                'vomiting blood', 'black stool', 'respiratory distress', 'choking'
            ]
            
            # MEDIUM RISK KEYWORDS (+20 points)
            medium_risk_keywords = [
                'difficulty breathing', 'shortness of breath', 'fainted', 'syncope',
                'moderate pain', 'broken', 'fracture', 'dislocation', 'cut', 
                'laceration', 'abdominal pain', 'pregnancy', 'bleeding', 'asthma',
                'allergic', 'swelling', 'confusion', 'lethargic', 'dehydrated',
                'high fever', 'vomiting', 'diarrhea', 'kidney stone', 'gallstone',
                'migraine', 'vision loss', 'eye injury', 'palpitations'
            ]
            
            # LOW RISK KEYWORDS (+10 points)
            low_risk_keywords = [
                'pain', 'fever', 'cough', 'cold', 'flu', 'sore throat', 'earache',
                'sprain', 'strain', 'rash', 'itching', 'nausea', 'dizzy', 'weakness',
                'headache', 'constipation', 'urinary', 'burning'
            ]
            
            # Calculate symptom score
            if any(word in symptoms_text for word in high_risk_keywords):
                risk_score += 40
                factors.append("Critical symptoms detected")
            
            if any(word in symptoms_text for word in medium_risk_keywords):
                risk_score += 20
                if "Critical symptoms detected" not in factors:
                    factors.append("Moderate risk symptoms")
                    
            if any(word in symptoms_text for word in low_risk_keywords) and risk_score < 20:
                risk_score += 10
                factors.append("Mild symptoms present")
            
            # Age factor
            # age variable already parsed safely above
            if age > 65:
                risk_score += 5
                factors.append(f"Elderly patient (age {age})")
            
            # Pre-existing conditions
            conditions = data.get('pre_existing_conditions', [])
            if conditions:
                risk_score += len(conditions) * 5
                factors.append(f"Pre-existing: {', '.join(conditions)}")
            
            # Determine risk level
            if risk_score >= 50:
                risk_level = 'HIGH'
                priority = 'P1-IMMEDIATE'
                wait_time = '0-15 minutes'
                department = 'Emergency'
                confidence = 0.82
                # Normalize risk probabilities to sum to 100%
                risk_probs = {'high': 75, 'medium': 20, 'low': 5}
            elif risk_score >= 20:
                risk_level = 'MEDIUM'
                priority = 'P2-URGENT'
                wait_time = '30-90 minutes'
                department = 'General Medicine'
                confidence = 0.78
                # Normalize risk probabilities to sum to 100%
                risk_probs = {'high': 15, 'medium': 70, 'low': 15}
            else:
                risk_level = 'LOW'
                priority = 'P3-ROUTINE'
                wait_time = '2-4 hours'
                department = 'Primary Care'
                confidence = 0.75
                # Normalize risk probabilities to sum to 100%
                risk_probs = {'high': 5, 'medium': 15, 'low': 80}
            
            protocols = []
            clinical_reasoning = None
            
            print(f"✅ Score-Based Assessment: {risk_level} RISK (score: {risk_score})")
        
        # ===================================================================
        # STEP 2: BUILD RESPONSE
        # ===================================================================
        
        # Build contributing factors with proper structure
        contributing_factors = []
        if not factors:
            factors = ['Normal vital signs and routine symptoms']
        
        total_factors = len(factors)
        for i, factor in enumerate(factors[:5]):
            # Calculate influence and cap at 85% (AI can't be 100% certain)
            base_influence = (total_factors - i) / sum(range(1, total_factors + 1))
            capped_influence = min(base_influence * 0.85, 0.85)  # Cap at 85%
            
            contributing_factors.append({
                'factor': factor,
                'influence': round(capped_influence, 2),
                'category': 'vital' if any(word in factor.lower() for word in ['pressure', 'heart', 'oxygen', 'fever']) else 'symptom'
            })
        
        # Recommended actions
        if risk_level == 'HIGH':
            actions = [
                'Immediate physician evaluation required',
                'Continuous vital sign monitoring',
                'Prepare for emergency intervention',
                'IV access if needed',
                'Alert specialist on call'
            ]
            if not protocols:
                protocols = ['Emergency Protocol', 'Rapid Assessment']
        elif risk_level == 'MEDIUM':
            actions = [
                'Physician evaluation within 1 hour',
                'Monitor vital signs every 30 minutes',
                'Basic diagnostic workup',
                'Reassess if condition worsens'
            ]
            if not protocols:
                protocols = ['Standard Care Protocol']
        else:
            actions = [
                'Routine medical evaluation',
                'Standard vital signs check',
                'Patient education and counseling',
                'Schedule follow-up if needed'
            ]
            protocols = []
        
        # Clinical reasoning - use clinical rules output if available, otherwise create simple explanation
        if clinical_reasoning:
            # Clinical rules provided detailed reasoning - simplify it
            final_reasoning = clinical_reasoning
        else:
            # Build simple, clean reasoning from factors
            simple_factors = []
            for factor in factors[:3]:
                # Extract key info from factor strings
                if 'blood pressure' in factor.lower():
                    if 'critical' in factor.lower() or int(bp_sys) >= 180:
                        simple_factors.append('severe hypertension')
                    else:
                        simple_factors.append('elevated blood pressure')
                elif 'heart rate' in factor.lower():
                    if 'abnormal' in factor.lower():
                        simple_factors.append('irregular heart rhythm')
                    else:
                        simple_factors.append('elevated heart rate')
                elif 'fever' in factor.lower() or 'temperature' in factor.lower():
                    simple_factors.append('fever')
                elif 'oxygen' in factor.lower():
                    simple_factors.append('low oxygen levels')
                elif 'chest pain' in factor.lower() or 'critical symptoms' in factor.lower():
                    simple_factors.append('chest pain')
                elif 'elderly' in factor.lower():
                    simple_factors.append(f'age {age}')
                elif 'pre-existing' in factor.lower():
                    conditions_list = data.get('pre_existing_conditions', [])
                    if conditions_list:
                        simple_factors.extend([c.lower() for c in conditions_list[:2]])
            
            if simple_factors:
                final_reasoning = ', '.join(simple_factors).capitalize() + '.'
            else:
                final_reasoning = 'Routine presentation with normal vital signs.'
        
        # Build complete response
        result = {
            'analysis_timestamp': datetime.now().isoformat(),
            'patient_id': data.get('patient_id', 'UNKNOWN'),
            'classification': {
                'risk_level': risk_level,
                'priority': priority,
                'confidence': confidence,
                'estimated_wait_time': wait_time
            },
            'department': {
                'primary': department,
                'secondary': 'Specialist Consult' if risk_level == 'HIGH' else None,
                'reasoning': f'Based on risk assessment and symptom presentation'
            },
            'contributing_factors': contributing_factors,
            'clinical_reasoning': final_reasoning,
            'recommended_actions': actions,
            'risk_probabilities': {
                'high': risk_probs['high'] / 100.0,
                'medium': risk_probs['medium'] / 100.0,
                'low': risk_probs['low'] / 100.0
            },
            'protocols': protocols,
            'source': 'rules_based_engine',
            'vitals_analysis': {
                'blood_pressure': f'{bp_sys}/{vitals.get("blood_pressure_diastolic", 80)} mmHg',
                'heart_rate': f'{hr} BPM',
                'temperature': f'{temp}°F',
                'spo2': f'{spo2}%'
            }
        }
        
        print(f"\n✅ ANALYSIS COMPLETE: {risk_level} RISK")
        print("="*70 + "\n")
        
        return jsonify(result), 200
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        
        print("\n" + "="*70)
        print("❌ ERROR IN ANALYSIS:")
        print(error_trace)
        print("="*70 + "\n")
        
        return jsonify({
            'error': 'Analysis failed',
            'message': str(e),
            'trace': error_trace
        }), 500
@app.route('/api/document/upload', methods=['POST', 'OPTIONS'])
def upload_document():
    """
    Upload and process medical document
    Accepts: multipart/form-data or JSON with base64
    Returns: Extracted patient data
    """
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        print("\n" + "="*70)
        print("📄 DOCUMENT UPLOAD REQUEST RECEIVED")
        print("="*70 + "\n")
        
        # Handle multipart form data
        if 'file' in request.files:
            file = request.files['file']
            file_type = file.content_type
            file_data = file.read()
            
            print(f"File: {file.filename}")
            print(f"Type: {file_type}")
            print(f"Size: {len(file_data)} bytes")
            
        # Handle JSON with base64
        elif request.is_json:
            data = request.get_json()
            file_data = data.get('file_data', '')
            file_type = data.get('file_type', 'application/pdf')
            
            print(f"Type: {file_type}")
            print(f"Base64 length: {len(file_data)} chars")
            
        else:
            return jsonify({'error': 'No file provided'}), 400
        
        # Process document
        extracted_data = doc_processor.process_document(file_data, file_type)
        
        if 'error' in extracted_data:
            return jsonify(extracted_data), 400
        
        print("✅ Document processed successfully\n")
        
        return jsonify({
            'success': True,
            'message': 'Document processed successfully',
            'patient_data': extracted_data
        }), 200
        
    except Exception as e:
        import traceback
        print(f"\n❌ ERROR: {e}")
        print(traceback.format_exc())
        
        return jsonify({
            'error': 'Document processing failed',
            'message': str(e)
        }), 500

@app.route('/api/document/analyze', methods=['POST', 'OPTIONS'])
def analyze_from_document():
    """
    Upload document, extract data, and perform triage analysis in one step
    """
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        # Step 1: Extract data from document
        if 'file' in request.files:
            file = request.files['file']
            file_data = file.read()
            file_type = file.content_type
        else:
            data = request.get_json()
            file_data = data.get('file_data', '')
            file_type = data.get('file_type', 'application/pdf')
        
        print("\n" + "="*70)
        print("📄 DOCUMENT → TRIAGE PIPELINE")
        print("="*70 + "\n")
        
        # Extract patient data
        patient_data = doc_processor.process_document(file_data, file_type)
        
        if 'error' in patient_data:
            return jsonify(patient_data), 400
        
        # Step 2: Perform triage analysis
        from inference import TriageInferenceEngine
        engine = TriageInferenceEngine()
        
        triage_result = engine.analyze_patient(patient_data)
        
        print("✅ COMPLETE PIPELINE SUCCESS")
        print(f"Risk Level: {triage_result['classification']['risk_level']}")
        print("="*70 + "\n")
        
        return jsonify({
            'success': True,
            'extracted_data': patient_data,
            'triage_result': triage_result
        }), 200
        
    except Exception as e:
        import traceback
        print(f"\n❌ ERROR: {e}")
        print(traceback.format_exc())
        
        return jsonify({
            'error': 'Pipeline failed',
            'message': str(e)
        }), 500


if __name__ == '__main__':
    print("\n" + "="*70)
    print("🏥 AI TRIAGE SYSTEM - BACKEND SERVER")
    print("="*70)
    print("\n✅ Server starting...")
    print("✅ CORS enabled")
    print("\n🌐 URL: http://localhost:5000")
    print("📡 API: http://localhost:5000/api")
    print("\n💡 Test: curl http://localhost:5000/api/health")
    print("\n✋ Press CTRL+C to stop")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)