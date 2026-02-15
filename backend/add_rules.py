# Script to add new clinical rules to clinical_rules.py

import re

# Read the current file
with open('p:/Triage/backend/clinical_rules.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the insertion point (before "# RETURN RESULTS")
insertion_marker = "        # ====================================================================="
return_marker = "\n        # RETURN RESULTS"

# New rules to add
new_rules = '''
        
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
'''

# Find the last occurrence of the marker before RETURN RESULTS
parts = content.split(return_marker)
if len(parts) == 2:
    new_content = parts[0] + new_rules + return_marker + parts[1]
    
    # Write back
    with open('p:/Triage/backend/clinical_rules.py', 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ Successfully added 4 new clinical rules!")
    print("   - Shock Pattern Detection")
    print("   - Anaphylaxis")
    print("   - Diabetic Emergency")
    print("   - Severe Bleeding/Hemorrhage")
else:
    print("❌ Could not find insertion point")
