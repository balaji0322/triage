# PASTE THIS CODE - This trains your ML model

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
import pickle
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import os

def train_triage_model(dataset_path):
    """
    Train triage risk classification model
    """
    
    print("="*70)
    print("TRAINING TRIAGE AI MODEL")
    print("="*70)
    
    # Load dataset
    print(f"\n1. Loading dataset from: {dataset_path}")
    df = pd.read_csv(dataset_path)
    print(f"   ✓ Loaded {len(df)} records")
    
    # Feature engineering
    print("\n2. Engineering features...")
    df = engineer_features(df)
    
    # Select features
    feature_columns = [
        'Age', 'Gender_Encoded',
        'Blood_Pressure_Systolic', 'Blood_Pressure_Diastolic',
        'Heart_Rate', 'Temperature', 'SpO2', 'Respiratory_Rate',
        'Pre_Existing_Diabetes', 'Pre_Existing_Hypertension',
        'Pre_Existing_Asthma', 'Pre_Existing_Heart_Disease',
        'Pre_Existing_Kidney_Disease', 'Pre_Existing_Cancer',
        'Pre_Existing_Immunocompromised',
        'Cardiac_Risk_Score', 'SIRS_Count', 'Risk_Factor_Count'
    ]
    
    X = df[feature_columns]
    y = df['Risk_Level']
    
    # Encode target labels (Risk_Level)
    print("\n   Encoding target labels...")
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(y)
    
    print(f"   ✓ Features: {len(feature_columns)}")
    print(f"   ✓ Target classes: {label_encoder.classes_}")
    
    # Split data
    print("\n3. Splitting data (80% train, 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   ✓ Training samples: {len(X_train)}")
    print(f"   ✓ Test samples: {len(X_test)}")
    
    # Scale features
    print("\n4. Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    print("\n5. Training XGBoost model...")
    model = XGBClassifier(
        n_estimators=200,
        max_depth=8,
        learning_rate=0.1,
        random_state=42,
        eval_metric='mlogloss',
        use_label_encoder=False
    )
    
    model.fit(X_train_scaled, y_train)
    print("   ✓ Model training complete")
    
    # Evaluate
    print("\n6. Evaluating model...")
    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n   Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print("\n   Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Feature importance
    print("\n7. Feature Importance:")
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(feature_importance.head(10))
    
    # Save models
    print("\n8. Saving models...")
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)
    with open('scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    
    # Save label encoders
    le_gender = LabelEncoder()
    le_gender.fit(['Male', 'Female', 'Other'])
    with open('encoders.pkl', 'wb') as f:
        pickle.dump({
            'Gender': le_gender,
            'Risk_Level': label_encoder
        }, f)
    
    print("   ✓ model.pkl")
    print("   ✓ scaler.pkl")
    print("   ✓ encoders.pkl")
    
    print("\n" + "="*70)
    print("✓ MODEL TRAINING COMPLETE!")
    print("="*70)
    
    return model, scaler, accuracy

def engineer_features(df):
    """Add derived features"""
    
    # Encode gender
    df['Gender_Encoded'] = df['Gender'].map({'Male': 1, 'Female': 0})
    
    # Cardiac risk score
    df['Cardiac_Risk_Score'] = 0
    df.loc[(df['Gender'] == 'Male') & (df['Age'] > 40), 'Cardiac_Risk_Score'] += 1
    df.loc[(df['Gender'] == 'Female') & (df['Age'] > 50), 'Cardiac_Risk_Score'] += 1
    df.loc[df['Pre_Existing_Diabetes'] == 1, 'Cardiac_Risk_Score'] += 1
    df.loc[df['Pre_Existing_Hypertension'] == 1, 'Cardiac_Risk_Score'] += 1
    df.loc[df['Pre_Existing_Heart_Disease'] == 1, 'Cardiac_Risk_Score'] += 2
    
    # SIRS count
    sirs = 0
    sirs += ((df['Temperature'] > 101.0) | (df['Temperature'] < 96.8)).astype(int)
    sirs += (df['Heart_Rate'] > 90).astype(int)
    sirs += (df['Respiratory_Rate'] > 20).astype(int)
    df['SIRS_Count'] = sirs
    
    # Risk factor count
    risk_cols = [col for col in df.columns if 'Pre_Existing_' in col]
    df['Risk_Factor_Count'] = df[risk_cols].sum(axis=1)
    
    return df

if __name__ == "__main__":
    # Find the most recent dataset file
    csv_files = [f for f in os.listdir('.') if f.startswith('triage_dataset_') and f.endswith('.csv')]
    
    if len(csv_files) == 0:
        print("ERROR: No dataset found!")
        print("Please run generate_dataset.py first")
    else:
        latest_dataset = sorted(csv_files)[-1]
        print(f"Using dataset: {latest_dataset}\n")
        
        model, scaler, accuracy = train_triage_model(latest_dataset)