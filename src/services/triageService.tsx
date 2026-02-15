
interface PatientVitals {
  blood_pressure_systolic: number;
  blood_pressure_diastolic: number;
  heart_rate: number;
  temperature: number;
  spo2: number;
  respiratory_rate: number;
}

export interface PatientDataPayload {
  patient_id: string;
  age: number;
  gender: string;
  symptoms: string;
  vitals: PatientVitals;
  pre_existing_conditions: string[];
  arrival_time?: string;
  chief_complaint?: string;
}

interface VitalSignAnalysis {
  value: string;
  status: 'normal' | 'elevated' | 'critical' | 'low' | 'borderline_low';
  clinical_significance: string;
}

interface VitalsAnalysis {
  blood_pressure?: VitalSignAnalysis;
  heart_rate?: VitalSignAnalysis;
  temperature?: VitalSignAnalysis;
  spo2?: VitalSignAnalysis;
  respiratory_rate?: VitalSignAnalysis;
}

interface ContributingFactor {
  factor: string;
  influence: number;
  category: 'symptom' | 'vital' | 'history' | 'demographic' | 'general';
  severity?: 'critical' | 'moderate' | 'mild';
}

interface DifferentialDiagnosis {
  condition: string;
  probability: number;
  reasoning: string;
}

interface FollowUpConsiderations {
  labs_needed?: string[];
  imaging_needed?: string[];
  specialist_consult?: string[];
  disposition?: string;
}

interface PatientCommunication {
  simple_explanation?: string;
  family_notification?: string;
}

interface SystemMetadata {
  model_version?: string;
  analysis_duration_ms?: number;
  rules_triggered?: string[];
  ml_confidence?: number;
  rule_override?: boolean;
  reason_for_override?: string;
}

export interface TriageAnalysisResult {
  analysis_timestamp: string;
  patient_id: string;

  classification: {
    risk_level: 'HIGH' | 'MEDIUM' | 'LOW';
    priority: 'P1-IMMEDIATE' | 'P2-URGENT' | 'P3-ROUTINE';
    confidence: number;
    estimated_wait_time: string;
  };

  department: {
    primary: string;
    secondary?: string | null;
    reasoning: string;
  };

  contributing_factors: ContributingFactor[];

  clinical_reasoning: string;

  recommended_actions: string[];

  risk_probabilities: {
    high: number;
    medium: number;
    low: number;
  };

  vital_signs_analysis?: VitalsAnalysis;

  warnings?: string[];

  protocols?: string[];

  differential_diagnosis?: DifferentialDiagnosis[];

  follow_up_considerations?: FollowUpConsiderations;

  patient_communication?: PatientCommunication;

  system_metadata?: SystemMetadata;

  source?: 'clinical_rules' | 'ml_model' | 'fallback_rules';
  rules_triggered?: string[];
}

interface DashboardStats {
  queue: {
    high: number;
    medium: number;
    low: number;
    total: number;
    avgWait: number;
  };
  deptLoad: Array<{
    name: string;
    capacity: number;
  }>;
  history: Array<{
    id: string;
    time: string;
    risk: 'HIGH' | 'MEDIUM' | 'LOW';
  }>;
  systemMetrics?: {
    avgAnalysisTime: number;
    accuracy: number;
    patientsToday: number;
  };
}

// ============================================================================
// API CONFIGURATION
// ============================================================================

const API_BASE_URL = (import.meta as any).env.VITE_API_URL || 'http://localhost:5000/api';

const DEFAULT_TIMEOUT = 30000; // 30 seconds

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Fetch with timeout wrapper
 */
const fetchWithTimeout = async (
  url: string,
  options: RequestInit = {},
  timeout: number = DEFAULT_TIMEOUT
): Promise<Response> => {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    if ((error as Error).name === 'AbortError') {
      throw new Error('Request timeout - backend server not responding');
    }
    throw error;
  }
};

/**
 * Log API calls (development only)
 */
const logApiCall = (endpoint: string, method: string, data?: any) => {
  if ((import.meta as any).env.DEV) {
    console.log(`[API ${method}] ${endpoint}`, data || '');
  }
};

/**
 * Log API response (development only)
 */
const logApiResponse = (endpoint: string, status: number, data?: any) => {
  if ((import.meta as any).env.DEV) {
    console.log(`[API Response] ${endpoint} - Status: ${status}`, data || '');
  }
};

// ============================================================================
// API FUNCTIONS
// ============================================================================

/**
 * Analyze patient data using backend AI triage system
 * 
 * @param patientData - Patient information including demographics, symptoms, vitals
 * @returns Promise<TriageAnalysisResult> - Complete triage analysis with risk level, recommendations, etc.
 * @throws Error if backend is unreachable or returns invalid data
 */
export const analyzePatient = async (patientData: any) => {
  const endpoint = `${API_BASE_URL}/triage/analyze`;

  console.log('🔵 Calling backend:', endpoint);
  console.log('📤 Sending data:', patientData);

  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(patientData),
    });

    console.log('📥 Response status:', response.status);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const result = await response.json();
    console.log('✅ Analysis result:', result);

    return result;

  } catch (error: any) {
    console.error('❌ Backend error:', error);

    // Better error message
    if (error.message.includes('Failed to fetch')) {
      throw new Error(
        'Cannot connect to backend server. Please ensure:\n' +
        '1. Backend is running on http://localhost:5000\n' +
        '2. Run: cd backend && python main.py'
      );
    }

    throw error;
  }
};

/**
 * Get dashboard statistics
 * 
 * @returns Promise<DashboardStats | null> - Dashboard statistics or null if unavailable
 */
export const getDashboardStats = async (): Promise<DashboardStats | null> => {
  const endpoint = `${API_BASE_URL}/dashboard/stats`;

  logApiCall(endpoint, 'GET');

  try {
    const response = await fetchWithTimeout(endpoint, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    });

    logApiResponse(endpoint, response.status);

    if (!response.ok) {
      console.warn(`Failed to fetch dashboard stats: ${response.status}`);
      return null;
    }

    const stats: DashboardStats = await response.json();
    return stats;

  } catch (error) {
    console.error('Error fetching dashboard stats:', error);
    return null;
  }
};

/**
 * Get patient history
 * 
 * @param patientId - Patient ID
 * @returns Promise<any[]> - Array of historical triage records
 */
export const getPatientHistory = async (patientId: string): Promise<any[]> => {
  const endpoint = `${API_BASE_URL}/patient/${patientId}/history`;

  logApiCall(endpoint, 'GET');

  try {
    const response = await fetchWithTimeout(endpoint, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    });

    logApiResponse(endpoint, response.status);

    if (!response.ok) {
      throw new Error(`Failed to fetch patient history: ${response.status}`);
    }

    const history = await response.json();
    return history;

  } catch (error) {
    console.error('Error fetching patient history:', error);
    return [];
  }
};

/**
 * Submit feedback on triage analysis
 * 
 * @param analysisId - ID of the triage analysis
 * @param feedback - Feedback data (accuracy, usefulness, comments)
 * @returns Promise<boolean> - Success status
 */
export const submitFeedback = async (
  analysisId: string,
  feedback: {
    accuracy?: number;
    usefulness?: number;
    comments?: string;
    actualOutcome?: string;
  }
): Promise<boolean> => {
  const endpoint = `${API_BASE_URL}/feedback`;

  logApiCall(endpoint, 'POST', { analysisId, feedback });

  try {
    const response = await fetchWithTimeout(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
      body: JSON.stringify({
        analysis_id: analysisId,
        ...feedback,
      }),
    });

    logApiResponse(endpoint, response.status);

    return response.ok;

  } catch (error) {
    console.error('Error submitting feedback:', error);
    return false;
  }
};

/**
 * Health check endpoint
 * 
 * @returns Promise<boolean> - True if backend is healthy
 */
export const checkBackendHealth = async (): Promise<boolean> => {
  const endpoint = `${API_BASE_URL}/health`;

  try {
    const response = await fetchWithTimeout(endpoint, {
      method: 'GET',
    }, 5000); // Short timeout for health check

    return response.ok;

  } catch (error) {
    console.error('Backend health check failed:', error);
    return false;
  }
};

/**
 * Get system information
 * 
 * @returns Promise<any> - System info including version, uptime, etc.
 */
export const getSystemInfo = async (): Promise<any> => {
  const endpoint = `${API_BASE_URL}/system/info`;

  logApiCall(endpoint, 'GET');

  try {
    const response = await fetchWithTimeout(endpoint, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    });

    logApiResponse(endpoint, response.status);

    if (!response.ok) {
      return null;
    }

    const info = await response.json();
    return info;

  } catch (error) {
    console.error('Error fetching system info:', error);
    return null;
  }
};

// ============================================================================
// EXPORT DEFAULT SERVICE OBJECT
// ============================================================================

const TriageService = {
  analyzePatient,
  getDashboardStats,
  getPatientHistory,
  submitFeedback,
  checkBackendHealth,
  getSystemInfo,
};

export default TriageService;