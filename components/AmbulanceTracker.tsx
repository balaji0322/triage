import React, { useState, useEffect } from 'react';
import { GoogleMap, LoadScript, Marker, Polyline, InfoWindow } from '@react-google-maps/api';
import { Navigation, Clock, AlertCircle, CheckCircle, MapPin } from 'lucide-react';

interface AmbulanceData {
    ambulance_id: string;
    patient_id: string;
    current_location: { lat: number; lng: number };
    destination: { lat: number; lng: number };
    eta_minutes: number;
    status: 'dispatched' | 'en_route' | 'arrived' | 'returning';
    speed_kmh: number;
    triage_data: {
        risk_level: string;
        priority: string;
        symptoms: string;
    };
}

const GOOGLE_MAPS_API_KEY = import.meta.env.VITE_GOOGLE_MAPS_API_KEY || 'AIzaSyBFw0Qbyq9zTFTd-tUY6dZWTgaQzuU17R8';

// Hospital location (example: Bangalore)
const HOSPITAL_LOCATION = { lat: 12.9716, lng: 77.5946 };

const mapContainerStyle = {
    width: '100%',
    height: '100%',
};

const mapOptions = {
    disableDefaultUI: false,
    zoomControl: true,
    streetViewControl: false,
    mapTypeControl: false,
    fullscreenControl: true,
};

const AmbulanceTracker: React.FC = () => {
    const [ambulances, setAmbulances] = useState<AmbulanceData[]>([]);
    const [selectedAmbulance, setSelectedAmbulance] = useState<string | null>(null);
    const [mapCenter, setMapCenter] = useState(HOSPITAL_LOCATION);
    const [mapZoom, setMapZoom] = useState(13);

    // Simulate ambulance movement
    useEffect(() => {
        // Initialize with 3 demo ambulances
        const initAmbulances: AmbulanceData[] = [
            {
                ambulance_id: 'AMB-001',
                patient_id: 'PT-2026-001',
                current_location: { lat: 12.9516, lng: 77.5746 },
                destination: HOSPITAL_LOCATION,
                eta_minutes: 12,
                status: 'en_route',
                speed_kmh: 45,
                triage_data: {
                    risk_level: 'HIGH',
                    priority: 'P1-IMMEDIATE',
                    symptoms: 'Chest pain, shortness of breath',
                },
            },
            {
                ambulance_id: 'AMB-002',
                patient_id: 'PT-2026-002',
                current_location: { lat: 12.9816, lng: 77.6146 },
                destination: HOSPITAL_LOCATION,
                eta_minutes: 8,
                status: 'en_route',
                speed_kmh: 50,
                triage_data: {
                    risk_level: 'MEDIUM',
                    priority: 'P2-URGENT',
                    symptoms: 'Fracture, moderate pain',
                },
            },
            {
                ambulance_id: 'AMB-003',
                patient_id: 'PT-2026-003',
                current_location: { lat: 12.9316, lng: 77.6346 },
                destination: HOSPITAL_LOCATION,
                eta_minutes: 20,
                status: 'en_route',
                speed_kmh: 40,
                triage_data: {
                    risk_level: 'HIGH',
                    priority: 'P1-IMMEDIATE',
                    symptoms: 'Severe bleeding, trauma',
                },
            },
        ];

        setAmbulances(initAmbulances);

        // Simulate movement every 3 seconds
        const interval = setInterval(() => {
            setAmbulances((prev) =>
                prev.map((amb) => {
                    if (amb.status === 'arrived') return amb;

                    // Calculate direction to hospital
                    const latDiff = HOSPITAL_LOCATION.lat - amb.current_location.lat;
                    const lngDiff = HOSPITAL_LOCATION.lng - amb.current_location.lng;
                    const distance = Math.sqrt(latDiff ** 2 + lngDiff ** 2);

                    // Move towards hospital (0.001 degrees ≈ 111 meters)
                    const step = 0.0008;
                    const newLat = amb.current_location.lat + (latDiff / distance) * step;
                    const newLng = amb.current_location.lng + (lngDiff / distance) * step;

                    // Check if arrived (within 100 meters)
                    const newDistance = Math.sqrt(
                        (HOSPITAL_LOCATION.lat - newLat) ** 2 + (HOSPITAL_LOCATION.lng - newLng) ** 2
                    );

                    const arrived = newDistance < 0.001;

                    return {
                        ...amb,
                        current_location: arrived ? HOSPITAL_LOCATION : { lat: newLat, lng: newLng },
                        eta_minutes: arrived ? 0 : Math.max(1, amb.eta_minutes - 0.5),
                        status: arrived ? 'arrived' : 'en_route',
                    };
                })
            );
        }, 3000);

        return () => clearInterval(interval);
    }, []);

    const focusOnAmbulance = (ambulance: AmbulanceData) => {
        setMapCenter(ambulance.current_location);
        setMapZoom(15);
        setSelectedAmbulance(ambulance.ambulance_id);
    };

    const getStatusColor = (status: string) => {
        switch (status) {
            case 'en_route':
                return 'text-blue-600 bg-blue-50';
            case 'arrived':
                return 'text-green-600 bg-green-50';
            case 'dispatched':
                return 'text-yellow-600 bg-yellow-50';
            default:
                return 'text-gray-600 bg-gray-50';
        }
    };

    const getRiskColor = (risk: string) => {
        switch (risk) {
            case 'HIGH':
                return 'text-red-600 bg-red-50 border-red-200';
            case 'MEDIUM':
                return 'text-amber-600 bg-amber-50 border-amber-200';
            case 'LOW':
                return 'text-green-600 bg-green-50 border-green-200';
            default:
                return 'text-gray-600 bg-gray-50 border-gray-200';
        }
    };

    return (
        <div className="h-screen flex flex-col bg-gray-50">
            {/* Header */}
            <div className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white px-6 py-4 shadow-lg">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Navigation className="w-8 h-8" />
                        <div>
                            <h1 className="text-2xl font-bold">Ambulance Live Tracking</h1>
                            <p className="text-blue-100 text-sm">Real-time location monitoring</p>
                        </div>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="bg-white/20 px-4 py-2 rounded-lg">
                            <span className="text-sm">Active Ambulances: </span>
                            <span className="text-2xl font-bold">{ambulances.filter((a) => a.status !== 'arrived').length}</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 flex overflow-hidden">
                {/* Sidebar */}
                <div className="w-80 bg-white border-r border-gray-200 overflow-y-auto">
                    <div className="p-4 border-b border-gray-200 bg-gray-50">
                        <h2 className="font-bold text-gray-900">Active Ambulances ({ambulances.length})</h2>
                    </div>

                    <div className="divide-y divide-gray-200">
                        {ambulances.map((amb) => (
                            <div
                                key={amb.ambulance_id}
                                className={`p-4 hover:bg-gray-50 cursor-pointer transition ${selectedAmbulance === amb.ambulance_id ? 'bg-blue-50 border-l-4 border-blue-600' : ''
                                    }`}
                                onClick={() => focusOnAmbulance(amb)}
                            >
                                {/* Ambulance ID */}
                                <div className="flex items-center justify-between mb-2">
                                    <span className="font-bold text-gray-900">🚑 {amb.ambulance_id}</span>
                                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getStatusColor(amb.status)}`}>
                                        {amb.status.replace('_', ' ').toUpperCase()}
                                    </span>
                                </div>

                                {/* Patient Info */}
                                <div className="text-sm text-gray-600 mb-2">
                                    <div>Patient: {amb.patient_id}</div>
                                    <div className="flex items-center gap-1 mt-1">
                                        <span className={`px-2 py-0.5 rounded text-xs font-semibold border ${getRiskColor(amb.triage_data.risk_level)}`}>
                                            {amb.triage_data.risk_level}
                                        </span>
                                        <span className="text-xs">{amb.triage_data.priority}</span>
                                    </div>
                                </div>

                                {/* Symptoms */}
                                <div className="text-xs text-gray-500 mb-3 line-clamp-2">{amb.triage_data.symptoms}</div>

                                {/* ETA */}
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center gap-2 text-sm">
                                        <Clock className="w-4 h-4 text-blue-600" />
                                        <span className="font-semibold text-blue-600">
                                            ETA: {amb.status === 'arrived' ? 'Arrived' : `${Math.round(amb.eta_minutes)} min`}
                                        </span>
                                    </div>
                                    <div className="text-xs text-gray-500">{Math.round(amb.speed_kmh)} km/h</div>
                                </div>

                                {/* Focus Button */}
                                <button
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        focusOnAmbulance(amb);
                                    }}
                                    className="mt-3 w-full bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded-lg text-sm font-semibold transition"
                                >
                                    <MapPin className="w-4 h-4 inline mr-1" />
                                    Focus on Map
                                </button>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Map */}
                <div className="flex-1 relative">
                    <LoadScript googleMapsApiKey={GOOGLE_MAPS_API_KEY}>
                        <GoogleMap
                            mapContainerStyle={mapContainerStyle}
                            center={mapCenter}
                            zoom={mapZoom}
                            options={mapOptions}
                        >
                            {/* Hospital Marker */}
                            <Marker
                                position={HOSPITAL_LOCATION}
                                icon={{
                                    url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(`
                    <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="red" stroke-width="2">
                      <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                      <path d="M2 17l10 5 10-5"/>
                      <path d="M2 12l10 5 10-5"/>
                      <rect x="9" y="7" width="6" height="2" fill="red"/>
                      <rect x="11" y="5" width="2" height="6" fill="red"/>
                    </svg>
                  `),
                                    scaledSize: new google.maps.Size(40, 40),
                                }}
                                label={{
                                    text: '🏥 Hospital',
                                    className: 'font-bold text-red-700',
                                }}
                            />

                            {/* Ambulance Markers */}
                            {ambulances.map((amb) => (
                                <React.Fragment key={amb.ambulance_id}>
                                    <Marker
                                        position={amb.current_location}
                                        icon={{
                                            url: 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(`
                        <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24">
                          <text x="12" y="16" font-size="20" text-anchor="middle">🚑</text>
                        </svg>
                      `),
                                            scaledSize: new google.maps.Size(40, 40),
                                        }}
                                        onClick={() => setSelectedAmbulance(amb.ambulance_id)}
                                    />

                                    {/* Route Line */}
                                    {amb.status !== 'arrived' && (
                                        <Polyline
                                            path={[amb.current_location, amb.destination]}
                                            options={{
                                                strokeColor: amb.triage_data.risk_level === 'HIGH' ? '#DC2626' : '#3B82F6',
                                                strokeOpacity: 0.7,
                                                strokeWeight: 4,
                                            }}
                                        />
                                    )}

                                    {/* Info Window */}
                                    {selectedAmbulance === amb.ambulance_id && (
                                        <InfoWindow
                                            position={amb.current_location}
                                            onCloseClick={() => setSelectedAmbulance(null)}
                                        >
                                            <div className="p-2">
                                                <h3 className="font-bold text-gray-900 mb-1">🚑 {amb.ambulance_id}</h3>
                                                <p className="text-sm text-gray-600 mb-1">Patient: {amb.patient_id}</p>
                                                <p className="text-sm font-semibold text-blue-600">
                                                    ETA: {amb.status === 'arrived' ? 'Arrived' : `${Math.round(amb.eta_minutes)} min`}
                                                </p>
                                                <p className="text-xs text-gray-500 mt-1">{amb.triage_data.symptoms}</p>
                                            </div>
                                        </InfoWindow>
                                    )}
                                </React.Fragment>
                            ))}
                        </GoogleMap>
                    </LoadScript>
                </div>
            </div>
        </div>
    );
};

export default AmbulanceTracker;
