# PASTE THIS CODE - This generates your training dataset

import pandas as pd
import numpy as np
from datetime import datetime
import random

def generate_triage_dataset(n_samples=10000):
    """
    Generate synthetic patient triage dataset with realistic clinical patterns
    """
    
    print(f"Generating {n_samples} synthetic patient records...")
    
    data = []
    
    # Clinical pattern definitions
    patterns = {
        # ... (Use the clinical_patterns dict from the previous response)
        # I'll include a condensed version here
    }
    
    # Symptom vocabularies
    cardiac_symptoms = [
        "chest pain", "chest pressure", "crushing chest pain",
        "left arm pain", "jaw pain", "shoulder pain",
        "sweating", "diaphoresis", "nausea", "shortness of breath"
    ]
    
    stroke_symptoms = [
        "facial droop", "arm weakness", "speech difficulty",
        "confusion", "severe headache", "vision changes"
    ]
    
    respiratory_symptoms = [
        "cough", "shortness of breath", "wheezing",
        "chest tightness", "difficulty breathing"
    ]
    
    for i in range(n_samples):
        # Generate patient based on different patterns
        pattern_type = np.random.choice(
            ['cardiac_high', 'cardiac_low', 'stroke', 'respiratory_medium', 
             'respiratory_low', 'gi_issue', 'trauma', 'pediatric', 'routine'],
            p=[0.08, 0.12, 0.05, 0.10, 0.10, 0.12, 0.08, 0.10, 0.25]
        )
        
        patient = generate_patient_by_pattern(i+1, pattern_type)
        data.append(patient)
    
    df = pd.DataFrame(data)
    
    # Save dataset
    filename = f'triage_dataset_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    df.to_csv(filename, index=False)
    print(f"✓ Dataset saved to: {filename}")
    
    # Print statistics
    print("\n" + "="*70)
    print("DATASET STATISTICS")
    print("="*70)
    print(f"\nTotal Records: {len(df)}")
    print(f"\nRisk Level Distribution:")
    print(df['Risk_Level'].value_counts())
    print(f"\nDepartment Distribution:")
    print(df['Department'].value_counts())
    print(f"\nAge Statistics:")
    print(df['Age'].describe())
    
    return df

def generate_patient_by_pattern(patient_id, pattern_type):
    """Generate individual patient based on clinical pattern"""
    
    patient = {'Patient_ID': f'PT-{patient_id:06d}'}
    
    if pattern_type == 'cardiac_high':
        patient.update({
            'Age': np.random.randint(45, 80),
            'Gender': np.random.choice(['Male', 'Female'], p=[0.65, 0.35]),
            'Symptoms': 'Crushing chest pain radiating to left arm, sweating, nausea',
            'Blood_Pressure_Systolic': np.random.randint(145, 185),
            'Blood_Pressure_Diastolic': np.random.randint(90, 115),
            'Heart_Rate': np.random.randint(95, 135),
            'Temperature': round(np.random.uniform(97.5, 99.0), 1),
            'SpO2': np.random.randint(90, 96),
            'Respiratory_Rate': np.random.randint(18, 26),
            'Pre_Existing_Diabetes': np.random.choice([0, 1], p=[0.3, 0.7]),
            'Pre_Existing_Hypertension': np.random.choice([0, 1], p=[0.3, 0.7]),
            'Pre_Existing_Heart_Disease': np.random.choice([0, 1], p=[0.7, 0.3]),
            'Risk_Level': 'HIGH',
            'Department': 'Cardiology',
            'Primary_Diagnosis': 'Acute Myocardial Infarction',
            'Confidence': round(np.random.uniform(0.90, 0.98), 2)
        })
    
    elif pattern_type == 'stroke':
        patient.update({
            'Age': np.random.randint(55, 85),
            'Gender': np.random.choice(['Male', 'Female']),
            'Symptoms': 'Sudden facial droop, right arm weakness, slurred speech',
            'Blood_Pressure_Systolic': np.random.randint(150, 195),
            'Blood_Pressure_Diastolic': np.random.randint(85, 115),
            'Heart_Rate': np.random.randint(70, 105),
            'Temperature': round(np.random.uniform(97.8, 99.0), 1),
            'SpO2': np.random.randint(94, 99),
            'Respiratory_Rate': np.random.randint(14, 22),
            'Pre_Existing_Hypertension': np.random.choice([0, 1], p=[0.2, 0.8]),
            'Pre_Existing_Diabetes': np.random.choice([0, 1], p=[0.5, 0.5]),
            'Risk_Level': 'HIGH',
            'Department': 'Neurology',
            'Primary_Diagnosis': 'Ischemic Stroke',
            'Confidence': round(np.random.uniform(0.88, 0.97), 2)
        })
    
    # Add more patterns...
    # (For brevity, I'm showing just 2 patterns - you should add all patterns)
    
    else:  # routine/low risk
        patient.update({
            'Age': np.random.randint(25, 65),
            'Gender': np.random.choice(['Male', 'Female']),
            'Symptoms': 'Mild headache, fatigue, routine checkup',
            'Blood_Pressure_Systolic': np.random.randint(110, 135),
            'Blood_Pressure_Diastolic': np.random.randint(70, 85),
            'Heart_Rate': np.random.randint(60, 85),
            'Temperature': round(np.random.uniform(97.5, 99.2), 1),
            'SpO2': np.random.randint(97, 100),
            'Respiratory_Rate': np.random.randint(12, 18),
            'Pre_Existing_Hypertension': np.random.choice([0, 1], p=[0.7, 0.3]),
            'Risk_Level': 'LOW',
            'Department': 'Primary Care',
            'Primary_Diagnosis': 'Routine Follow-up',
            'Confidence': round(np.random.uniform(0.80, 0.92), 2)
        })
    
    # Fill in missing fields with defaults
    default_fields = {
        'Pre_Existing_Diabetes': 0,
        'Pre_Existing_Hypertension': 0,
        'Pre_Existing_Asthma': 0,
        'Pre_Existing_Heart_Disease': 0,
        'Pre_Existing_Kidney_Disease': 0,
        'Pre_Existing_Cancer': 0,
        'Pre_Existing_Immunocompromised': 0
    }
    
    for field, default_value in default_fields.items():
        if field not in patient:
            patient[field] = default_value
    
    return patient


if __name__ == "__main__":
    df = generate_triage_dataset(n_samples=5000)
    print("\n✓ Dataset generation complete!")