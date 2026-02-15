class ClinicalRulesEngine:
    """
    Rule-based system that overrides ML when critical conditions detected
    """
    
    @staticmethod
    def evaluate_patient(patient_data):
        """
        Evaluates patient using clinical decision rules
        Returns: dict with override decision, risk level, and reasoning
        """
        
        rules_triggered = []
        override = False
        risk_level = None
        reasoning = []
        department = None
        protocols = []
        
        # Extract patient data safely
        age = patient_data.get('age', 0)
        gender = patient_data.get('gender', '')
        symptoms = str(patient_data.get('symptoms', '')).lower()
        
        vitals = patient_data.get('vitals', {})
        bp_sys = int(vitals.get('blood_pressure_systolic', 120))
        bp_dia = int(vitals.get('blood_pressure_diastolic', 80))
        hr = int(vitals.get('heart_rate', 70))
        temp = float(vitals.get('temperature', 98.6))
        spo2 = int(vitals.get('spo2', 98))
        rr = int(vitals.get('respiratory_rate', 16))
        
        conditions = [c.lower() for c in patient_data.get('pre_existing_conditions', [])]
        
        # =====================================================================
        # RULE 1: CARDIAC EMERGENCY
        # =====================================================================
        cardiac_symptoms = ['chest pain', 'chest pressure', 'chest tightness', 'crushing chest']
        cardiac_radiation = ['arm pain', 'jaw pain', 'left arm', 'shoulder pain', 'radiating']
        cardiac_associated = ['sweating', 'nausea', 'shortness of breath', 'diaphoresis', 'dizzy']
        
        has_chest_pain = any(sym in symptoms for sym in cardiac_symptoms)
        has_radiation = any(rad in symptoms for rad in cardiac_radiation)
        has_associated = any(assoc in symptoms for assoc in cardiac_associated)
        
        cardiac_risk_factors = (
            (gender.lower() == 'male' and age > 40) or
            (gender.lower() == 'female' and age > 50) or
            'diabetes' in conditions or
            'hypertension' in conditions or
            'heart disease' in conditions or
            'hyperlipidemia' in conditions
        )
        
        if has_chest_pain and (has_radiation or has_associated) and cardiac_risk_factors:
            override = True
            risk_level = 'HIGH'
            department = 'Cardiology'
            rules_triggered.append('CARDIAC_EMERGENCY_RULE')
            protocols.append('STEMI Protocol')
            protocols.append('Acute Coronary Syndrome Pathway')
            # Simple reasoning
            simple_reasons = ['chest pain']
            if has_radiation:
                simple_reasons.append('arm pain')
            if 'diabetes' in conditions:
                simple_reasons.append('diabetes')
            if 'hypertension' in conditions:
                simple_reasons.append('high blood pressure')
            reasoning.append(', '.join(simple_reasons).capitalize() + '.')
        
        # =====================================================================
        # RULE 2: STROKE (FAST CRITERIA)
        # =====================================================================
        stroke_symptoms = [
            'facial droop', 'face droop', 'arm weakness', 'leg weakness',
            'speech difficulty', 'slurred speech', 'slurred', 'aphasia',
            'confusion', 'sudden confusion', 'vision loss', 'vision changes',
            'worst headache', 'severe headache', 'sudden headache'
        ]
        has_stroke_symptom = any(sym in symptoms for sym in stroke_symptoms)
        
        if has_stroke_symptom:
            override = True
            risk_level = 'HIGH'
            department = 'Neurology'
            rules_triggered.append('STROKE_PROTOCOL_RULE')
            protocols.append('Code Stroke')
            protocols.append('Acute Stroke Pathway')
            reasoning.append('Stroke symptoms detected.')
        
        # =====================================================================
        # RULE 3: RESPIRATORY DISTRESS
        # =====================================================================
        if spo2 < 92 or rr > 28 or (rr < 10 and age > 12):
            override = True
            risk_level = 'HIGH'
            department = 'Pulmonology'
            rules_triggered.append('RESPIRATORY_DISTRESS_RULE')
            reasoning.append(f'Low oxygen levels, respiratory distress.')
        
        # =====================================================================
        # RULE 4: SEPSIS (SIRS CRITERIA)
        # =====================================================================
        sirs_count = 0
        sirs_details = []
        
        if temp > 101.0 or temp < 96.8:
            sirs_count += 1
            sirs_details.append(f'Temperature {temp}°F')
        if hr > 90:
            sirs_count += 1
            sirs_details.append(f'Heart Rate {hr} BPM')
        if rr > 20:
            sirs_count += 1
            sirs_details.append(f'Respiratory Rate {rr}/min')
        
        infection_signs = ['fever', 'infection', 'weakness', 'confusion', 'chills', 'rigors', 'lethargy']
        has_infection = any(sign in symptoms for sign in infection_signs)
        
        if sirs_count >= 2 and has_infection:
            override = True
            risk_level = 'HIGH'
            department = 'Emergency Department'
            rules_triggered.append('SEPSIS_SIRS_RULE')
            protocols.append('Sepsis Protocol')
            protocols.append('Early Goal-Directed Therapy')
            reasoning.append(
                f'SIRS criteria met ({sirs_count}/4): {", ".join(sirs_details)} '
                f'with signs of infection. Sepsis concern - requires immediate evaluation, '
                f'lactate level, blood cultures, and early antibiotics.'
            )
        
        # =====================================================================
        # RULE 5: BLOOD PRESSURE CRISIS
        # =====================================================================
        if bp_sys >= 180 or bp_dia >= 120:
            override = True
            risk_level = 'HIGH'
            department = 'Emergency Department'
            rules_triggered.append('HYPERTENSIVE_CRISIS_RULE')
            reasoning.append(
                f'Hypertensive crisis: BP {bp_sys}/{bp_dia} mmHg. '
                f'Risk of end-organ damage. Requires immediate evaluation and BP control.'
            )
        
        if bp_sys < 90:
            override = True
            risk_level = 'HIGH'
            department = 'Emergency Department'
            rules_triggered.append('HYPOTENSION_RULE')
            reasoning.append(
                f'Hypotension: BP {bp_sys}/{bp_dia} mmHg. Concern for shock - '
                f'requires immediate fluid resuscitation and cause identification.'
            )
        
        # =====================================================================
        # RULE 6: CARDIAC RHYTHM ABNORMALITIES
        # =====================================================================
        if hr < 40 or hr > 130:
            override = True
            risk_level = 'HIGH'
            department = 'Emergency Department'
            rules_triggered.append('CARDIAC_RHYTHM_RULE')
            reasoning.append(
                f'Critical heart rate: {hr} BPM. '
                f'{"Severe bradycardia" if hr < 40 else "Severe tachycardia"} - '
                f'requires cardiac monitoring and ECG.'
            )
        
        # =====================================================================
        # RULE 7: PEDIATRIC HIGH RISK
        # =====================================================================
        if age < 12:
            if temp > 103.0:
                rules_triggered.append('PEDIATRIC_HIGH_FEVER_RULE')
                if not override:
                    risk_level = 'MEDIUM'
                    department = 'Pediatrics'
                reasoning.append(
                    f'Pediatric high fever: {temp}°F (>103°F). '
                    f'Requires evaluation for serious bacterial infection.'
                )
            
            meningitis_symptoms = ['neck stiffness', 'stiff neck', 'rash', 'petechial', 'purpura', 'irritability']
            has_meningitis_symptom = any(sym in symptoms for sym in meningitis_symptoms)
            
            if has_meningitis_symptom and temp > 100.4:
                override = True
                risk_level = 'HIGH'
                department = 'Pediatric Emergency'
                rules_triggered.append('PEDIATRIC_MENINGITIS_CONCERN')
                protocols.append('Pediatric Meningitis Protocol')
                reasoning.append(
                    'Pediatric meningitis symptoms (fever + neck stiffness/rash) - '
                    'urgent evaluation and possible lumbar puncture required.'
                )
        
        # =====================================================================
        # RULE 8: TRAUMA WITH UNSTABLE VITALS
        # =====================================================================
        trauma_keywords = ['trauma', 'injury', 'accident', 'fall', 'hit', 'collision', 'crash']
        has_trauma = any(keyword in symptoms for keyword in trauma_keywords)
        
        if has_trauma:
            if bp_sys < 100 or hr > 110:
                override = True
                risk_level = 'HIGH'
                department = 'Trauma/Emergency'
                rules_triggered.append('TRAUMA_UNSTABLE_RULE')
                protocols.append('Trauma Activation Protocol')
                reasoning.append(
                    f'Trauma with hemodynamic instability: BP {bp_sys}/{bp_dia}, HR {hr}. '
                    f'Concern for internal bleeding or shock.'
                )
        
        # =====================================================================
        # RULE 9: PREGNANCY COMPLICATIONS
        # =====================================================================
        pregnancy_keywords = ['pregnant', 'pregnancy', 'weeks gestation', 'trimester']
        is_pregnant = any(keyword in symptoms for keyword in pregnancy_keywords)
        
        if is_pregnant:
            ob_emergency = ['bleeding', 'vaginal bleeding', 'severe abdominal pain', 'severe headache']
            has_ob_emergency = any(emerg in symptoms for emerg in ob_emergency)
            
            if has_ob_emergency or bp_sys > 140:
                override = True
                risk_level = 'HIGH'
                department = 'OB/GYN Emergency'
                rules_triggered.append('OB_EMERGENCY_RULE')
                protocols.append('OB Emergency Protocol')
                reasoning.append(
                    'Pregnancy-related emergency condition detected. '
                    'Requires immediate OB evaluation for maternal and fetal well-being.'
                )
        
        # =====================================================================
        # RULE 10: ALTERED MENTAL STATUS
        # =====================================================================
        altered_mental = ['confusion', 'unresponsive', 'unconscious', 'altered', 'lethargic', 'obtunded']
        has_altered_mental = any(status in symptoms for status in altered_mental)
        
        if has_altered_mental and not override:
            override = True
            risk_level = 'HIGH'
            department = 'Emergency Department'
            rules_triggered.append('ALTERED_MENTAL_STATUS_RULE')
            reasoning.append(
                'Altered mental status requires immediate evaluation for '
                'metabolic, infectious, neurologic, or toxic causes.'
            )
        
        # =====================================================================
        
        # =====================================================================
        # NEW RULE 11: SHOCK PATTERN (Multi-Vital Correlation)
        # =====================================================================
        if bp_sys < 90 and hr > 100 and spo2 < 94:
            if not override:
                override = True
                risk_level = 'HIGH'
                department = 'Emergency'
            rules_triggered.append('SHOCK_PATTERN')
            protocols.append('Shock Protocol')
            reasoning.append('Shock pattern: low blood pressure, rapid heart rate, low oxygen.')
        
        # =====================================================================
        # NEW RULE 12: ANAPHYLAXIS
        # =====================================================================
        allergic_symptoms = ['hives', 'rash', 'swelling', 'throat tightness', 'throat swelling', 
                            'difficulty swallowing', 'wheezing', 'itching', 'facial swelling']
        has_allergic = any(sym in symptoms for sym in allergic_symptoms)
        
        breathing_difficulty = any(word in symptoms for word in ['difficulty breathing', 'shortness of breath', 
                                                                  'wheezing', 'stridor', 'cant breathe'])
        
        rapid_onset = any(word in symptoms for word in ['sudden', 'rapid', 'quickly', 'minutes'])
        
        if has_allergic and breathing_difficulty and (rapid_onset or bp_sys < 100):
            override = True
            risk_level = 'HIGH'
            department = 'Emergency'
            rules_triggered.append('ANAPHYLAXIS_RULE')
            protocols.append('Anaphylaxis Protocol')
            protocols.append('Epinephrine Administration')
            reasoning.append('Anaphylaxis: allergic reaction with breathing difficulty.')
        
        # =====================================================================
        # NEW RULE 13: DIABETIC EMERGENCY
        # =====================================================================
        diabetic = 'diabetes' in conditions or 'diabetic' in conditions
        
        hypo_symptoms = ['confusion', 'shakiness', 'sweating', 'weakness', 'dizziness', 'hunger', 'irritability', 'pale']
        has_hypo = sum(1 for sym in hypo_symptoms if sym in symptoms) >= 2
        
        hyper_symptoms = ['excessive thirst', 'frequent urination', 'fruity breath', 'rapid breathing', 'nausea', 'vomiting', 'abdominal pain']
        has_hyper = sum(1 for sym in hyper_symptoms if sym in symptoms) >= 2
        
        if diabetic and (has_hypo or has_hyper):
            override = True
            risk_level = 'HIGH' if has_hyper else 'MEDIUM'
            department = 'Emergency' if has_hyper else 'Endocrinology'
            rules_triggered.append('DIABETIC_EMERGENCY_RULE')
            protocols.append('Diabetic Emergency Protocol')
            if has_hyper:
                reasoning.append('Diabetic emergency: possible DKA.')
            else:
                reasoning.append('Diabetic emergency: possible hypoglycemia.')
        
        # =====================================================================
        # NEW RULE 14: SEVERE BLEEDING/HEMORRHAGE
        # =====================================================================
        bleeding_symptoms = ['heavy bleeding', 'severe bleeding', 'hemorrhage', 'blood loss',
                            'bleeding profusely', 'uncontrolled bleeding', 'pale', 'weak pulse']
        has_bleeding = any(sym in symptoms for sym in bleeding_symptoms)
        
        shock_vitals = bp_sys < 90 or hr > 110
        
        if has_bleeding and shock_vitals:
            override = True
            risk_level = 'HIGH'
            department = 'Trauma'
            rules_triggered.append('SEVERE_BLEEDING_RULE')
            protocols.append('Hemorrhage Control Protocol')
            reasoning.append('Severe bleeding with shock signs.')
        elif has_bleeding:
            if not override:
                risk_level = 'MEDIUM'
                department = 'Emergency'
            rules_triggered.append('BLEEDING_CONCERN')
            reasoning.append('Active bleeding requires evaluation.')

        # RETURN RESULTS
        # =====================================================================
        return {
            'override': override,
            'risk_level': risk_level,
            'department': department,
            'rules_triggered': rules_triggered,
            'protocols': protocols,
            'clinical_reasoning': ' '.join(reasoning) if reasoning else None,
            'confidence': 0.85 if override else None,  # Cap at 85%
            'priority': 'P1-IMMEDIATE' if risk_level == 'HIGH' else 'P2-URGENT' if risk_level == 'MEDIUM' else 'P3-ROUTINE'
        }


# Test function
if __name__ == "__main__":
    # Test case 1: Cardiac emergency
    test_patient = {
        "age": 58,
        "gender": "Male",
        "symptoms": "Severe crushing chest pain radiating to left arm, sweating heavily, nausea",
        "vitals": {
            "blood_pressure_systolic": 165,
            "blood_pressure_diastolic": 105,
            "heart_rate": 118,
            "temperature": 98.2,
            "spo2": 94,
            "respiratory_rate": 22
        },
        "pre_existing_conditions": ["Diabetes", "Hypertension"]
    }
    
    engine = ClinicalRulesEngine()
    result = engine.evaluate_patient(test_patient)
    
    print("Test Result:")
    print(f"Override: {result['override']}")
    print(f"Risk Level: {result['risk_level']}")
    print(f"Rules Triggered: {result['rules_triggered']}")
    print(f"Reasoning: {result['clinical_reasoning']}")