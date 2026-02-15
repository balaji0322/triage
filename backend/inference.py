import numpy as np
import pickle
from clinical_rules import ClinicalRulesEngine

class TriageInferenceEngine:
    """
    Combines ML model predictions with clinical rules for triage decisions
    """
    
    def __init__(self):
        self.rules_engine = ClinicalRulesEngine()
        # ML model will be loaded when you train it
        self.ml_model = None
        self.feature_scaler = None
        self.label_encoders = None
        
    def load_ml_model(self, model_path='model.pkl', scaler_path='scaler.pkl', encoders_path='encoders.pkl'):
        """Load trained ML model and preprocessing objects"""
        try:
            with open(model_path, 'rb') as f:
                self.ml_model = pickle.load(f)
            with open(scaler_path, 'rb') as f:
                self.feature_scaler = pickle.load(f)
            with open(encoders_path, 'rb') as f:
                self.label_encoders = pickle.load(f)
            print("✓ ML model loaded successfully")
            return True
        except FileNotFoundError:
            print("⚠ ML model not found - using rules-based inference only")
            return False
    
    def extract_features(self, patient_data):
        """Extract and engineer features from patient data"""
        
        # Basic demographics
        age = patient_data.get('age', 0)
        gender = patient_data.get('gender', 'Unknown')
        
        # Vitals
        vitals = patient_data.get('vitals', {})
        bp_sys = vitals.get('blood_pressure_systolic', 120)
        bp_dia = vitals.get('blood_pressure_diastolic', 80)
        hr = vitals.get('heart_rate', 70)
        temp = vitals.get('temperature', 98.6)
        spo2 = vitals.get('spo2', 98)
        rr = vitals.get('respiratory_rate', 16)
        
        # Pre-existing conditions
        conditions = patient_data.get('pre_existing_conditions', [])
        has_diabetes = 1 if 'Diabetes' in conditions else 0
        has_hypertension = 1 if 'Hypertension' in conditions else 0
        has_asthma = 1 if 'Asthma' in conditions else 0
        has_heart_disease = 1 if 'Heart Disease' in conditions else 0
        has_kidney_disease = 1 if 'Kidney Disease' in conditions else 0
        has_cancer = 1 if 'Cancer' in conditions else 0
        has_immunocomp = 1 if 'Immunocompromised' in conditions else 0
        
        # Derived features
        risk_factor_count = sum([has_diabetes, has_hypertension, has_heart_disease, has_kidney_disease])
        
        # Cardiac risk score
        cardiac_risk = 0
        if (gender == 'Male' and age > 40) or (gender == 'Female' and age > 50):
            cardiac_risk += 1
        cardiac_risk += has_diabetes + has_hypertension + (has_heart_disease * 2)
        
        # SIRS count
        sirs_count = 0
        if temp > 101.0 or temp < 96.8:
            sirs_count += 1
        if hr > 90:
            sirs_count += 1
        if rr > 20:
            sirs_count += 1
        
        # Vital sign categories
        bp_critical = 1 if (bp_sys >= 180 or bp_sys < 90) else 0
        hr_abnormal = 1 if (hr < 60 or hr > 100) else 0
        spo2_low = 1 if spo2 < 95 else 0
        temp_abnormal = 1 if (temp >= 100.4 or temp < 96.8) else 0
        
        # Return feature array
        features = np.array([
            age, 1 if gender == 'Male' else 0,
            bp_sys, bp_dia, hr, temp, spo2, rr,
            has_diabetes, has_hypertension, has_asthma, has_heart_disease,
            has_kidney_disease, has_cancer, has_immunocomp,
            risk_factor_count, cardiac_risk, sirs_count,
            bp_critical, hr_abnormal, spo2_low, temp_abnormal
        ]).reshape(1, -1)
        
        return features
    
    def predict_with_ml(self, patient_data):
        """Use ML model to predict risk level"""
        if self.ml_model is None:
            return None
        
        try:
            features = self.extract_features(patient_data)
            
            # Scale features
            if self.feature_scaler:
                features_scaled = self.feature_scaler.transform(features)
            else:
                features_scaled = features
            
            # Predict
            risk_probs = self.ml_model.predict_proba(features_scaled)[0]
            risk_pred = self.ml_model.predict(features_scaled)[0]
            
            # Map to risk levels (assuming classes are ordered: HIGH, LOW, MEDIUM)
            risk_classes = self.ml_model.classes_
            risk_prob_dict = dict(zip(risk_classes, risk_probs))
            
            return {
                'risk_level': risk_pred,
                'probabilities': {
                    'HIGH': risk_prob_dict.get('HIGH', 0),
                    'MEDIUM': risk_prob_dict.get('MEDIUM', 0),
                    'LOW': risk_prob_dict.get('LOW', 0)
                },
                'confidence': float(max(risk_probs))
            }
        except Exception as e:
            print(f"ML prediction error: {e}")
            return None
    
    def analyze_patient(self, patient_data):
        """
        Main triage analysis function combining rules and ML
        """
        
        # Step 1: Check clinical rules first
        rules_result = self.rules_engine.evaluate_patient(patient_data)
        
        # Step 2: If critical rule triggered, use rule-based decision
        if rules_result['override']:
            return self._format_response(patient_data, rules_result, source='clinical_rules')
        
        # Step 3: Otherwise, use ML model
        ml_result = self.predict_with_ml(patient_data)
        
        if ml_result:
            return self._format_response(patient_data, ml_result, source='ml_model')
        else:
            # Fallback: use conservative rule-based approach
            return self._format_fallback_response(patient_data)
    
    def _format_response(self, patient_data, prediction, source):
        """Format the final triage response"""
        
        risk_level = prediction.get('risk_level', 'MEDIUM')
        confidence = prediction.get('confidence', 0.85)
        
        # Determine priority
        priority_map = {
            'HIGH': 'P1-IMMEDIATE',
            'MEDIUM': 'P2-URGENT',
            'LOW': 'P3-ROUTINE'
        }
        priority = priority_map.get(risk_level, 'P2-URGENT')
        
        # Determine department
        department = prediction.get('department')
        if not department:
            department = self._determine_department(patient_data, risk_level)
        
        # Generate clinical reasoning
        clinical_reasoning = prediction.get('clinical_reasoning')
        if not clinical_reasoning:
            clinical_reasoning = self._generate_reasoning(patient_data, prediction, source)
        
        # Contributing factors
        contributing_factors = self._identify_contributing_factors(patient_data, prediction)
        
        # Recommended actions
        recommended_actions = self._generate_recommendations(patient_data, risk_level, department)
        
        return {
            'patient_id': patient_data.get('patient_id', 'Unknown'),
            'classification': {
                'risk_level': risk_level,
                'priority': priority,
                'confidence': float(confidence),
                'estimated_wait_time': self._estimate_wait_time(risk_level)
            },
            'department': {
                'primary': department,
                'secondary': None
            },
            'contributing_factors': contributing_factors,
            'clinical_reasoning': clinical_reasoning,
            'recommended_actions': recommended_actions,
            'risk_probabilities': prediction.get('probabilities', {
                'HIGH': 0.0,
                'MEDIUM': 0.0,
                'LOW': 0.0
            }),
            'protocols': prediction.get('protocols', []),
            'source': source,
            'rules_triggered': prediction.get('rules_triggered', [])
        }
    
    def _determine_department(self, patient_data, risk_level):
        """Determine appropriate department based on symptoms and risk"""
        symptoms = str(patient_data.get('symptoms', '')).lower()
        
        if risk_level == 'HIGH':
            return 'Emergency Department'
        
        # Symptom-based department mapping
        if any(word in symptoms for word in ['chest pain', 'heart', 'cardiac']):
            return 'Cardiology'
        elif any(word in symptoms for word in ['stroke', 'weakness', 'headache', 'seizure']):
            return 'Neurology'
        elif any(word in symptoms for word in ['breathing', 'cough', 'asthma', 'shortness']):
            return 'Pulmonology'
        elif any(word in symptoms for word in ['abdominal', 'stomach', 'nausea']):
            return 'Gastroenterology'
        elif patient_data.get('age', 18) < 18:
            return 'Pediatrics'
        else:
            return 'General Medicine'
    
    def _generate_reasoning(self, patient_data, prediction, source):
        """Generate clinical reasoning explanation"""
        risk_level = prediction.get('risk_level', 'MEDIUM')
        age = patient_data.get('age', 0)
        vitals = patient_data.get('vitals', {})
        
        reasoning_parts = []
        
        if source == 'clinical_rules':
            reasoning_parts.append("Clinical decision rules triggered based on presentation.")
        else:
            reasoning_parts.append("AI model analysis of symptoms and vital signs.")
        
        # Add vital sign commentary
        if vitals.get('blood_pressure_systolic', 120) > 140:
            reasoning_parts.append("Elevated blood pressure noted.")
        if vitals.get('heart_rate', 70) > 100:
            reasoning_parts.append("Tachycardia present.")
        if vitals.get('spo2', 98) < 95:
            reasoning_parts.append("Oxygen saturation below normal.")
        
        # Add risk factor commentary
        conditions = patient_data.get('pre_existing_conditions', [])
        if len(conditions) > 0:
            reasoning_parts.append(f"Multiple risk factors present: {', '.join(conditions)}.")
        
        return ' '.join(reasoning_parts)
    
    def _identify_contributing_factors(self, patient_data, prediction):
        """Identify top contributing factors to the classification"""
        factors = []
        
        symptoms = patient_data.get('symptoms', '')
        vitals = patient_data.get('vitals', {})
        age = patient_data.get('age', 0)
        conditions = patient_data.get('pre_existing_conditions', [])
        
        # Symptoms (highest weight)
        if symptoms:
            factors.append({
                'factor': f"Primary complaint: {symptoms[:50]}...",
                'influence': 0.40,
                'category': 'symptom'
            })
        
        # Vital signs
        hr = vitals.get('heart_rate', 70)
        if hr > 100 or hr < 60:
            factors.append({
                'factor': f"Abnormal heart rate: {hr} BPM",
                'influence': 0.25,
                'category': 'vital'
            })
        
        bp_sys = v