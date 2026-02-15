import React, { useState } from 'react';
import { Ambulance, Building2, Lock, ArrowRight, Activity, AlertCircle, UserPlus, MapPin, Hash } from 'lucide-react';
import { UserRole } from '../types';

interface LoginProps {
    onLogin: (role: UserRole, userData?: any) => void;
}

const Login: React.FC<LoginProps> = ({ onLogin }) => {
    const [activeTab, setActiveTab] = useState<'hospital' | 'ambulance'>('hospital');
    const [isRegistering, setIsRegistering] = useState(false);

    // Form states
    const [formData, setFormData] = useState({
        id: '',
        name: '', // Hospital Name or Driver Name
        password: '',
        address: '', // Hospital only
        unitNumber: '', // Ambulance only
        hospitalId: '', // Ambulance only (optional to link)
    });

    // UI states
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        setSuccess('');
        setIsLoading(true);

        // Simulate network delay
        setTimeout(() => {
            const isHospital = activeTab === 'hospital';

            // Mock Login Logic
            if (isRegistering) {
                // Determine user type based on ID prefix or tab
                const userType = isHospital ? 'hospital' : 'ambulance';
                const newUser = {
                    id: 'BME 201', // Mock ID as requested
                    name: formData.name || (isHospital ? 'New Hospital' : 'New Ambulance'),
                    type: userType,
                    // Add other mock fields as needed
                };

                setSuccess('Registration successful! Logging you in...');
                setTimeout(() => {
                    completeLogin({ token: 'mock-token', user: newUser });
                }, 1000);

            } else {
                // Login
                // Simple validation: ID must not be empty
                if (!formData.id) {
                    setError('Please enter an ID');
                    setIsLoading(false);
                    return;
                }

                const user = {
                    id: formData.id,
                    name: isHospital ? 'City General Hospital' : 'Unit 101',
                    type: isHospital ? 'hospital' : 'ambulance',
                    current_latitude: 12.9716, // Default mock location
                    current_longitude: 77.5946
                };
                completeLogin({ token: 'mock-token', user });
            }
            setIsLoading(false);
        }, 1000);
    };

    const completeLogin = (data: any) => {
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        const role: UserRole = activeTab === 'hospital' ? 'hospital' : 'ambulance';
        onLogin(role, data.user);
    };

    const toggleMode = () => {
        setIsRegistering(!isRegistering);
        setError('');
        setSuccess('');
        setFormData({
            id: '',
            name: '',
            password: '',
            address: '',
            unitNumber: '',
            hospitalId: '',
        });
    };

    return (
        <div className="min-h-screen w-full bg-gray-100 flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl shadow-xl w-full max-w-4xl flex overflow-hidden">
                {/* Left Side - Visual */}
                <div className="hidden md:flex flex-col justify-center p-12 w-1/2 bg-blue-600 text-white relative">
                    <div className="absolute top-0 left-0 w-full h-full opacity-10 pointer-events-none">
                        <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
                            <defs>
                                <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
                                    <path d="M 40 0 L 0 0 0 40" fill="none" stroke="white" strokeWidth="1" />
                                </pattern>
                            </defs>
                            <rect width="100%" height="100%" fill="url(#grid)" />
                        </svg>
                    </div>

                    <div className="z-10">
                        <div className="flex items-center gap-3 mb-6">
                            <div className="bg-white p-3 rounded-xl shadow-lg">
                                <Activity className="text-blue-600" size={32} />
                            </div>
                            <h1 className="text-3xl font-bold tracking-tight">VitalPath</h1>
                        </div>
                        <p className="text-blue-100 text-lg mb-8 leading-relaxed">
                            Advanced AI-powered patient prioritization and emergency alert system for modern healthcare facilities.
                        </p>
                        <div className="space-y-4">
                            <div className="flex items-center gap-3 bg-blue-500/50 p-3 rounded-lg backdrop-blur-sm">
                                <Building2 size={20} />
                                <span className="font-medium">Hospital Operations</span>
                            </div>
                            <div className="flex items-center gap-3 bg-blue-500/50 p-3 rounded-lg backdrop-blur-sm">
                                <Ambulance size={20} />
                                <span className="font-medium">Ambulance Coordination</span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* Right Side - Form */}
                <div className="w-full md:w-1/2 p-12 flex flex-col justify-center overflow-y-auto max-h-screen">
                    <div className="mb-6">
                        <h2 className="text-2xl font-bold text-gray-900 mb-2">
                            {isRegistering ? 'Create Account' : 'Welcome Back'}
                        </h2>
                        <p className="text-gray-500 text-sm">
                            {isRegistering ? 'Register your facility or vehicle' : 'Sign in with your registered credentials'}
                        </p>
                    </div>

                    {/* Role Tabs */}
                    <div className="flex p-1 bg-gray-100 rounded-lg mb-6">
                        <button
                            onClick={() => { setActiveTab('hospital'); setError(''); }}
                            className={`flex-1 flex items-center justify-center gap-2 py-2 text-sm font-medium rounded-md transition-all ${activeTab === 'hospital' ? 'bg-white text-blue-600 shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}
                        >
                            <Building2 size={16} /> Hospital
                        </button>
                        <button
                            onClick={() => { setActiveTab('ambulance'); setError(''); }}
                            className={`flex-1 flex items-center justify-center gap-2 py-2 text-sm font-medium rounded-md transition-all ${activeTab === 'ambulance' ? 'bg-white text-blue-600 shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}
                        >
                            <Ambulance size={16} /> Ambulance
                        </button>
                    </div>

                    {/* Messages */}
                    {error && (
                        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-start gap-2">
                            <AlertCircle className="text-red-600 flex-shrink-0 mt-0.5" size={18} />
                            <p className="text-sm text-red-800">{error}</p>
                        </div>
                    )}
                    {success && (
                        <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-start gap-2">
                            <UserPlus className="text-green-600 flex-shrink-0 mt-0.5" size={18} />
                            <p className="text-sm text-green-800">{success}</p>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-4">

                        {/* Common ID Field - Only for Login */}
                        {!isRegistering ? (
                            <div>
                                <label className="block text-xs font-medium text-gray-700 mb-1">
                                    {activeTab === 'hospital' ? 'Hospital ID' : 'Ambulance ID'}
                                </label>
                                <div className="relative">
                                    {activeTab === 'hospital' ?
                                        <Building2 className="absolute left-3 top-3 text-gray-400" size={18} /> :
                                        <Ambulance className="absolute left-3 top-3 text-gray-400" size={18} />
                                    }
                                    <input
                                        type="text"
                                        name="id"
                                        value={formData.id}
                                        onChange={handleChange}
                                        className="w-full pl-10 pr-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                        placeholder={activeTab === 'hospital' ? "e.g. HOSP-001" : "e.g. AMB-001"}
                                        required={!isRegistering}
                                        disabled={isLoading}
                                    />
                                </div>
                            </div>
                        ) : (
                            <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg flex items-center gap-3">
                                <div className="bg-blue-100 p-2 rounded-full">
                                    <Hash className="text-blue-600" size={18} />
                                </div>
                                <div>
                                    <p className="text-xs text-blue-600 font-bold uppercase tracking-wide">Unique ID Assigned</p>
                                    <p className="text-lg font-mono font-bold text-gray-800">BME 201</p>
                                </div>
                            </div>
                        )}

                        {/* Registration Specific Fields */}
                        {isRegistering && (
                            <>
                                {activeTab === 'hospital' ? (
                                    <>
                                        <div>
                                            <label className="block text-xs font-medium text-gray-700 mb-1">Hospital Name</label>
                                            <input
                                                type="text"
                                                name="name"
                                                value={formData.name}
                                                onChange={handleChange}
                                                className="w-full px-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                                placeholder="e.g. City General Hospital"
                                                required
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-gray-700 mb-1">Address</label>
                                            <div className="relative">
                                                <MapPin className="absolute left-3 top-3 text-gray-400" size={18} />
                                                <input
                                                    type="text"
                                                    name="address"
                                                    value={formData.address}
                                                    onChange={handleChange}
                                                    className="w-full pl-10 pr-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                                    placeholder="e.g. 123 Main St"
                                                />
                                            </div>
                                        </div>
                                    </>
                                ) : (
                                    <>
                                        <div>
                                            <label className="block text-xs font-medium text-gray-700 mb-1">Unit Number</label>
                                            <div className="relative">
                                                <Hash className="absolute left-3 top-3 text-gray-400" size={18} />
                                                <input
                                                    type="text"
                                                    name="unitNumber"
                                                    value={formData.unitNumber}
                                                    onChange={handleChange}
                                                    className="w-full pl-10 pr-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                                    placeholder="e.g. KA-01-AB-1234"
                                                    required
                                                />
                                            </div>
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-gray-700 mb-1">Driver Name</label>
                                            <input
                                                type="text"
                                                name="name"
                                                value={formData.name}
                                                onChange={handleChange}
                                                className="w-full px-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                                placeholder="e.g. John Doe"
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-xs font-medium text-gray-700 mb-1">Hospital ID (Optional)</label>
                                            <input
                                                type="text"
                                                name="hospitalId"
                                                value={formData.hospitalId}
                                                onChange={handleChange}
                                                className="w-full px-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                                placeholder="e.g. HOSP-001"
                                            />
                                        </div>
                                    </>
                                )}
                            </>
                        )}

                        {/* Common Password Field */}
                        <div>
                            <label className="block text-xs font-medium text-gray-700 mb-1">
                                {isRegistering ? 'Create Password' : 'Password'}
                            </label>
                            <div className="relative">
                                <Lock className="absolute left-3 top-3 text-gray-400" size={18} />
                                <input
                                    type="password"
                                    name="password"
                                    value={formData.password}
                                    onChange={handleChange}
                                    className="w-full pl-10 pr-4 py-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none text-sm"
                                    placeholder="••••••••"
                                    required
                                    disabled={isLoading}
                                />
                            </div>
                        </div>

                        <button
                            type="submit"
                            disabled={isLoading}
                            className="w-full bg-blue-600 text-white font-bold py-3 rounded-xl hover:bg-blue-700 transition flex items-center justify-center gap-2 shadow-lg shadow-blue-200 mt-4 disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            {isLoading ? (isRegistering ? 'Creating Account...' : 'Signing In...') : (isRegistering ? 'Create Account' : 'Sign In')} <ArrowRight size={18} />
                        </button>
                    </form>

                    <div className="mt-6 text-center">
                        <p className="text-sm text-gray-500">
                            {isRegistering ? 'Already have an account?' : "Don't have an account?"}
                            <button
                                onClick={toggleMode}
                                className="ml-2 text-blue-600 font-medium hover:underline focus:outline-none"
                            >
                                {isRegistering ? 'Sign In' : 'Register Now'}
                            </button>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Login;