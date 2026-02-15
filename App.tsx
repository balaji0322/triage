import React, { useState, useEffect } from 'react';
import PatientInput from './components/PatientInput';
import AnalysisResults from './components/AnalysisResults';
import AdminDashboard from './components/AdminDashboard';
import Login from './components/Login';
import HospitalSelector from './components/HospitalSelector';
import AmbulanceTracker from './components/AmbulanceTracker'; // Kept for future use
import { PatientData, AnalysisResult, UserRole, Alert, Doctor, DashboardStats, Ambulance as AmbulanceType, Hospital } from './types';
import { analyzePatient } from './src/services/triageService';
import { Stethoscope, LogOut, Ambulance, Send, Navigation } from 'lucide-react';
import { MOCK_HOSPITALS } from './constants';

// --- MOCK DATA (Ideally this would also come from backend) ---
const MOCK_DOCTORS: Doctor[] = [
  { id: 'd1', name: 'Dr. Sarah Wilson', department: 'Cardiology', status: 'Available' },
  { id: 'd2', name: 'Dr. James Chen', department: 'Emergency', status: 'Busy' },
  { id: 'd3', name: 'Dr. Emily Ross', department: 'Neurology', status: 'Available' },
  { id: 'd4', name: 'Dr. Michael Patel', department: 'General Med', status: 'Offline' },
  { id: 'd5', name: 'Dr. Lisa Wong', department: 'Trauma', status: 'Available' },
];

const MOCK_AMBULANCES: AmbulanceType[] = [
  { id: 'a1', unitNumber: 'AMB-101', status: 'TRANSPORTING', driverName: 'John Doe', currentLocation: 'I-95 South, Exit 42', coordinates: { x: 45, y: 30 }, eta: '8 mins', patientId: 'PT-2026-1024' },
  { id: 'a2', unitNumber: 'AMB-102', status: 'IDLE', driverName: 'Jane Smith', currentLocation: 'Hospital Base', coordinates: { x: 50, y: 50 } },
  { id: 'a3', unitNumber: 'AMB-103', status: 'DISPATCHED', driverName: 'Mike Johnson', currentLocation: 'Downtown Sector 4', coordinates: { x: 75, y: 20 }, eta: '12 mins' },
  { id: 'a4', unitNumber: 'AMB-104', status: 'ON_SCENE', driverName: 'Sarah Connor', currentLocation: 'Westside Apts', coordinates: { x: 20, y: 65 } },
];

const INITIAL_STATS: DashboardStats = {
  queue: { high: 0, medium: 0, low: 0, total: 0, avgWait: 15 },
  deptLoad: [
    { name: 'Emergency', capacity: 78 },
    { name: 'Cardiology', capacity: 45 },
    { name: 'Gen Med', capacity: 62 },
    { name: 'Neuro', capacity: 30 },
  ],
  history: []
};

// Helper: Convert Backend Response to Frontend AnalysisResult
const convertBackendToFrontend = (backendResult: any): AnalysisResult => {
  return {
    riskLevel: backendResult.classification?.risk_level || 'MEDIUM',
    confidence: backendResult.classification?.confidence || 0.75,
    priority: backendResult.classification?.priority || 'P2-URGENT',
    estimatedWaitTime: backendResult.classification?.estimated_wait_time || '30-60 minutes',
    department: {
      primary: backendResult.department?.primary || 'General Medicine',
      secondary: backendResult.department?.secondary || undefined,
      reasoning: backendResult.department?.reasoning || backendResult.clinical_reasoning || 'Assessment based on presenting symptoms and vitals.',
      actionTimeline: backendResult.classification?.estimated_wait_time || 'Immediate'
    },
    contributingFactors: (backendResult.contributing_factors || []).map((f: any) => ({
      factor: f.factor || 'Unknown factor',
      influence: f.influence || 0.5,
      category: f.category || 'general'
    })),
    clinicalReasoning: backendResult.clinical_reasoning || 'Analysis completed',
    recommendedActions: backendResult.recommended_actions || [],
    riskProbabilities: {
      high: backendResult.risk_probabilities?.high || backendResult.risk_probabilities?.HIGH || 0.33,
      medium: backendResult.risk_probabilities?.medium || backendResult.risk_probabilities?.MEDIUM || 0.33,
      low: backendResult.risk_probabilities?.low || backendResult.risk_probabilities?.LOW || 0.34
    },
    protocols: backendResult.protocols || [],
    rulesTriggered: backendResult.rules_triggered || [],
    timestamp: backendResult.analysis_timestamp || new Date().toISOString(),
    vitalsAnalysis: backendResult.vitals_analysis,
    differentialDiagnosis: backendResult.differential_diagnosis
  };
};

// --- APP COMPONENT ---
const App: React.FC = () => {
  // Auth State
  const [userRole, setUserRole] = useState<UserRole>(null);
  const [currentUser, setCurrentUser] = useState<any>(null);

  // App State
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [doctors, setDoctors] = useState<Doctor[]>(MOCK_DOCTORS);
  const [ambulances, setAmbulances] = useState<AmbulanceType[]>(MOCK_AMBULANCES);
  const [stats, setStats] = useState<DashboardStats>(INITIAL_STATS);

  // Ambulance Local State
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [progressMessage, setProgressMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');

  // Workflow State
  const [pendingPatientData, setPendingPatientData] = useState<PatientData | null>(null);
  const [showHospitalSelector, setShowHospitalSelector] = useState(false);
  const [selectedHospital, setSelectedHospital] = useState<Hospital | null>(null);
  const [successMessage, setSuccessMessage] = useState('');

  // Load user and alerts from local storage on mount
  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    const storedToken = localStorage.getItem('auth_token');

    // Load persisted alerts (Mock Database)
    // Load persisted alerts (Mock Database)
    const storedAlerts = localStorage.getItem('mock_alerts');
    if (storedAlerts) {
      try {
        setAlerts(JSON.parse(storedAlerts));
      } catch (e) {
        console.error("Failed to parse stored alerts", e);
      }
    } else {
      // Seed with initial mock data if empty
      const initialMockAlerts: Alert[] = [
        {
          id: 'ALT-MOCK-1',
          targetHospitalId: 'HOSP-001',
          patientId: 'PT-DEMO-01',
          patientName: 'John Doe',
          age: 45,
          gender: 'Male',
          symptoms: 'Severe chest pain, radiating to left arm',
          triageLevel: 'HIGH',
          timestamp: new Date(Date.now() - 1000 * 60 * 15).toISOString(), // 15 mins ago
          status: 'Pending',
          vitals: { systolic: 160, diastolic: 95, heartRate: 110, temperature: 98.6, spo2: 96, respiratoryRate: 22 }
        },
        {
          id: 'ALT-MOCK-2',
          targetHospitalId: 'HOSP-001',
          patientId: 'PT-DEMO-02',
          patientName: 'Jane Smith',
          age: 28,
          gender: 'Female',
          symptoms: 'Moderate abdominal pain',
          triageLevel: 'MEDIUM',
          timestamp: new Date(Date.now() - 1000 * 60 * 45).toISOString(), // 45 mins ago
          status: 'Assigned',
          assignedDoctorId: 'DOC-001',
          vitals: { systolic: 120, diastolic: 80, heartRate: 85, temperature: 99.2, spo2: 98, respiratoryRate: 18 }
        },
        {
          id: 'ALT-MOCK-3',
          targetHospitalId: 'HOSP-001',
          patientId: 'PT-DEMO-03',
          patientName: 'Michael Brown',
          age: 62,
          gender: 'Male',
          symptoms: 'Shortness of breath, dizziness',
          triageLevel: 'MEDIUM',
          timestamp: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
          status: 'Pending',
          vitals: { systolic: 145, diastolic: 90, heartRate: 105, temperature: 98.4, spo2: 94, respiratoryRate: 24 }
        }
      ];
      setAlerts(initialMockAlerts);
      localStorage.setItem('mock_alerts', JSON.stringify(initialMockAlerts));
    }

    if (storedUser && storedToken) {
      const parsedUser = JSON.parse(storedUser);
      setCurrentUser(parsedUser);
      // Map backend 'hospital' type to 'admin' role if needed, or keep as 'hospital'
      setUserRole(parsedUser.type === 'hospital' ? 'hospital' : 'ambulance');
    }
  }, []);

  // Poll for alerts (Simulated by checking localStorage every few seconds)
  useEffect(() => {
    if ((userRole === 'hospital' || userRole === 'admin') && currentUser) {
      const interval = setInterval(() => {
        const stored = localStorage.getItem('mock_alerts');
        if (stored) {
          const parsed = JSON.parse(stored);
          // Only update if check reveals new data count (simple dirty check)
          setAlerts(prev => {
            if (prev.length !== parsed.length) return parsed;
            return prev;
          });

          // Update stats
          const high = parsed.filter((a: any) => a.severity === 'HIGH').length;
          const medium = parsed.filter((a: any) => a.severity === 'MEDIUM').length;
          const low = parsed.filter((a: any) => a.severity === 'LOW').length;
          setStats(prev => ({
            ...prev,
            queue: { ...prev.queue, high, medium, low, total: parsed.length }
          }));
        }
      }, 2000);
      return () => clearInterval(interval);
    }
  }, [userRole, currentUser]);



  const handleLogin = (role: UserRole, userData: any) => {
    setUserRole(role);
    setCurrentUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    setUserRole(null);
    setCurrentUser(null);
    setAnalysisResult(null);
    setPendingPatientData(null);
    setShowHospitalSelector(false);
    setSelectedHospital(null);
    setAlerts([]); // Clear alerts
  };

  const handleAnalyze = async (data: PatientData) => {
    setIsAnalyzing(true);
    setAnalysisResult(null);
    setErrorMessage('');
    setPendingPatientData(data);
    setSelectedHospital(null);
    setSuccessMessage('');

    try {
      setProgressMessage("Connecting to AI Triage Engine...");
      setProgressMessage("Processing vitals...");

      // Prepare payload
      const backendPayload = {
        patient_id: data.id,
        age: Number(data.age),
        gender: data.gender,
        symptoms: data.symptoms,
        vitals: {
          blood_pressure_systolic: Number(data.vitals.systolic),
          blood_pressure_diastolic: Number(data.vitals.diastolic),
          heart_rate: Number(data.vitals.heartRate),
          temperature: Number(data.vitals.temperature),
          spo2: Number(data.vitals.spo2),
          respiratory_rate: Number(data.vitals.respiratoryRate)
        },
        pre_existing_conditions: data.conditions,
        arrival_time: new Date().toISOString()
      };

      const backendResult = await analyzePatient(backendPayload);
      const frontendResult = convertBackendToFrontend(backendResult);

      setProgressMessage("Analysis complete!");
      setAnalysisResult(frontendResult);

    } catch (error: any) {
      console.error('Analysis error:', error);
      setErrorMessage(error.message.includes('fetch')
        ? "Cannot connect to backend server. Make sure it's running."
        : `Analysis failed: ${error.message}`);
    } finally {
      setIsAnalyzing(false);
      setProgressMessage('');
    }
  };

  const handleSendToHospital = async (hospital: Hospital) => {
    if (!analysisResult || !pendingPatientData) return;

    try {
      // Mock Alert Payload
      const newAlert: Alert = {
        id: `ALT-${Date.now()}`,
        targetHospitalId: hospital.id,
        patientId: pendingPatientData.id,
        severity: analysisResult.riskLevel,
        status: 'Pending',
        message: `Incoming ${analysisResult.riskLevel} risk patient: ${pendingPatientData.symptoms.substring(0, 50)}...`,
        timestamp: new Date().toISOString(),
        patientName: pendingPatientData.name || 'Unknown',
        age: Number(pendingPatientData.age) || 0,
        gender: pendingPatientData.gender || 'Unknown',
        symptoms: pendingPatientData.symptoms,
        unitNumber: currentUser?.name || 'Unit 101',
        eta: '15 mins',
        latitude: hospital.coordinates.lat,
        longitude: hospital.coordinates.lng,
        analysis: analysisResult,
        vitals: pendingPatientData.vitals
      };

      // Update local state and persist to localStorage (Mock Database)
      const updatedAlerts = [newAlert, ...alerts];
      setAlerts(updatedAlerts);
      localStorage.setItem('mock_alerts', JSON.stringify(updatedAlerts));

      setSelectedHospital(hospital);
      setShowHospitalSelector(false);
      setSuccessMessage(`Alert successfully dispatched to ${hospital.name}`);

      // Auto-assign doctor after 3 seconds to simulate workflow
      setTimeout(() => {
        handleAssignDoctor(newAlert.id, 'DOC-001');
      }, 3000);

    } catch (err) {
      console.error('Error sending alert:', err);
      setErrorMessage('Network error sending alert');
    }
  };

  const handleAssignDoctor = (alertId: string, doctorId: string) => {
    // In real app, call API to update alert status
    setAlerts(prev => prev.map(a =>
      a.id === alertId ? { ...a, status: 'Assigned', assignedDoctorId: doctorId } : a
    ));
    setDoctors(prev => prev.map(d =>
      d.id === doctorId ? { ...d, status: 'Busy' } : d
    ));
  };

  // --- RENDER ---

  if (!userRole) {
    return <Login onLogin={handleLogin} />;
  }

  // HOSPITAL VIEW
  if (userRole === 'admin' || userRole === 'hospital') {
    return (
      <AdminDashboard
        stats={stats}
        alerts={alerts}
        doctors={doctors}
        ambulances={ambulances}
        onLogout={handleLogout}
        onAssignDoctor={handleAssignDoctor}
        onAddAlert={() => { }} // Disabled manual add for now
      />
    );
  }

  // AMBULANCE VIEW
  return (
    <div className="h-screen w-screen bg-gray-100 flex flex-col overflow-hidden text-gray-900 font-sans">
      <header className="bg-slate-900 text-white border-b border-gray-800 h-16 flex items-center px-6 justify-between flex-shrink-0 z-20 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="bg-blue-600 p-2 rounded-lg">
            <Ambulance className="text-white" size={24} />
          </div>
          <div>
            <h1 className="text-xl font-bold">Ambulance Portal</h1>
            <p className="text-xs text-gray-400 tracking-wider font-medium">
              UNIT: {currentUser?.name || 'UNKNOWN'} •
              <span className="ml-2 inline-block w-2 h-2 bg-green-400 rounded-full animate-pulse"></span>
              <span className="ml-1">Backend: {errorMessage ? '🔴 Offline' : '🟢 Connected'}</span>
            </p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="flex items-center gap-2 text-sm text-gray-300 hover:text-white transition"
        >
          <LogOut size={16} /> Logout
        </button>
      </header>

      {errorMessage && (
        <div className="bg-red-100 border-l-4 border-red-500 text-red-700 p-4 mx-6 mt-4 rounded">
          <div className="flex items-start">
            <div className="ml-3">
              <h3 className="text-sm font-medium">Error</h3>
              <div className="mt-2 text-sm">{errorMessage}</div>
              <button onClick={() => setErrorMessage('')} className="mt-2 text-sm font-bold">Dismiss</button>
            </div>
          </div>
        </div>
      )}

      <main className="flex-1 p-4 lg:p-6 overflow-hidden">
        <div className="h-full max-w-[1600px] mx-auto grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="h-full min-h-0">
            <PatientInput
              onAnalyze={handleAnalyze}
              isAnalyzing={isAnalyzing}
              onLoadDemo={() => { }}
              onGenerateSynthetic={() => { }}
              submitLabel={analysisResult ? "ANALYZE TRIAGE" : "ANALYZE"}
            />
          </div>
          <div className="h-full min-h-0 relative">
            <AnalysisResults
              result={analysisResult}
              loading={isAnalyzing}
              progressMessage={progressMessage}
            />

            {analysisResult && !isAnalyzing && (
              <div className="absolute bottom-6 left-6 right-6">
                {successMessage ? (
                  <div className="bg-green-100 border border-green-300 text-green-800 p-4 rounded-xl shadow-lg flex items-center justify-between animate-in fade-in slide-in-from-bottom-4">
                    <div className="font-bold flex items-center gap-2">
                      <Send size={20} /> {successMessage}
                    </div>
                    <button
                      onClick={() => {
                        setSuccessMessage('');
                        setAnalysisResult(null);
                        setPendingPatientData(null);
                        setErrorMessage('');
                      }}
                      className="bg-white px-3 py-1 rounded text-sm text-green-700 font-medium hover:bg-green-50"
                    >
                      New Patient
                    </button>
                  </div>
                ) : (
                  <div className="bg-slate-900/90 backdrop-blur text-white p-4 rounded-xl shadow-2xl border border-slate-700 flex justify-between items-center animate-in fade-in slide-in-from-bottom-4">
                    <div>
                      <h3 className="font-bold text-lg">Analysis Complete</h3>
                      <p className="text-slate-400 text-sm">✓ Review results and select destination</p>
                    </div>
                    <button
                      onClick={() => setShowHospitalSelector(true)}
                      className="bg-blue-600 hover:bg-blue-500 text-white px-6 py-3 rounded-lg font-bold flex items-center gap-2 transition-all hover:scale-105 shadow-lg shadow-blue-900/50"
                    >
                      <Ambulance size={20} /> Locate Nearby Hospitals
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </main>

      {showHospitalSelector && analysisResult && (
        <HospitalSelector
          analysis={analysisResult}
          onCancel={() => setShowHospitalSelector(false)}
          onSelect={handleSendToHospital}
          currentLocation={currentUser && currentUser.type === 'ambulance' ? {
            lat: currentUser.current_latitude || 12.9716, // Fallback to center Bangalore
            lng: currentUser.current_longitude || 77.5946
          } : undefined}
        />
      )}
    </div>
  );
};

export default App;