import { GoogleGenAI, Type } from "@google/genai";
import { PatientData, AnalysisResult } from "../types";

// Initialize Gemini Client
// NOTE: API Key is assumed to be in process.env.API_KEY per instructions.
const ai = new GoogleGenAI({ apiKey: (import.meta as any).env.VITE_API_KEY || '' });

// Modified to call local Python backend instead of Gemini
export const analyzePatientTriage = async (patient: PatientData): Promise<AnalysisResult> => {
  try {
    // CORRECTED: Call the actual running backend on port 5000
    const response = await fetch('http://localhost:5000/api/triage/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      // Backend expects snake_case keys if not strictly defined, but let's send what matches main.py expectations
      // main.py uses data.get('symptoms'), 'age', 'gender', 'vitals'
      body: JSON.stringify({
        patient_id: patient.id,
        age: Number(patient.age) || 0,
        gender: patient.gender,
        symptoms: patient.symptoms,
        vitals: {
          blood_pressure_systolic: patient.vitals?.systolic || 120,
          blood_pressure_diastolic: patient.vitals?.diastolic || 80,
          heart_rate: patient.vitals?.heartRate || 75,
          temperature: patient.vitals?.temperature || 98.6,
          spo2: patient.vitals?.spo2 || 98,
          respiratory_rate: patient.vitals?.respiratoryRate || 16
        },
        pre_existing_conditions: patient.conditions || []
      })
    });

    if (!response.ok) {
      throw new Error(`Local API responded with status: ${response.status}`);
    }

    const data = await response.json();

    // CORRECTED: Map nested backend response to AnalysisResult
    // Backend returns: { classification: { risk_level: ... }, department: { ... } }
    const classification = data.classification || {};
    const department = data.department || {};

    return {
      riskLevel: classification.risk_level || 'MEDIUM',
      confidence: classification.confidence || 0.85,
      priority: classification.priority || (classification.risk_level === 'HIGH' ? 'P1-IMMEDIATE' : 'P2-URGENT'),
      department: {
        primary: department.primary || 'General Medicine',
        reasoning: department.reasoning || `Matched via local medical model.`,
        actionTimeline: classification.estimated_wait_time || '30-60 mins'
      },
      contributingFactors: (data.contributing_factors || []).map((f: any) => ({
        factor: f.factor,
        influence: f.influence,
        category: f.category
      })),
      clinicalReasoning: data.clinical_reasoning || `Patient reports: ${patient.symptoms}. Recommended Department: ${department.primary}`,
      riskProbabilities: {
        high: data.risk_probabilities?.high || 0,
        medium: data.risk_probabilities?.medium || 0,
        low: data.risk_probabilities?.low || 0
      },
      recommendedActions: data.recommended_actions || [
        "Baseline EKG if cardiac symptoms",
        "Continuous pulse oximetry",
        "Clinical reassessment within 15 minutes"
      ],
      timestamp: new Date().toISOString()
    };
  } catch (error) {
    console.error("Local AI Analysis Failed:", error);
    throw error;
  }
};

export const searchMedicalProtocols = async (query: string) => {
  try {
    const response = await ai.models.generateContent({
      model: "gemini-3-flash-preview",
      contents: `Search for the latest clinical protocols for: ${query}. Return a short summary of key actions.`,
      config: {
        tools: [{ googleSearch: {} }]
      }
    });

    // Extracting text and sources
    const text = response.text;
    const chunks = response.candidates?.[0]?.groundingMetadata?.groundingChunks;

    const sources = chunks?.map((c: any) => ({
      uri: c.web?.uri,
      title: c.web?.title
    })) || [];

    return { text, sources };
  } catch (e) {
    console.error("Search failed", e);
    return { text: "Unable to fetch protocols at this time.", sources: [] };
  }
}

export const findNearbySpecialists = async (specialty: string, lat: number, long: number) => {
  try {
    const response = await ai.models.generateContent({
      model: "gemini-2.5-flash",
      contents: `Find the nearest ${specialty} departments or clinics.`,
      config: {
        tools: [{ googleMaps: {} }],
        toolConfig: {
          retrievalConfig: {
            latLng: {
              latitude: lat,
              longitude: long
            }
          }
        }
      }
    });

    return response.text;
  } catch (e) {
    console.error("Maps search failed", e);
    return "Unable to locate specialists at this time.";
  }
}