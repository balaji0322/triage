import React from 'react';
import { AlertCircle, CheckCircle2, Clock, Building2, TrendingUp, AlertTriangle, Activity } from 'lucide-react';
import { AnalysisResult } from '../types'; // Import from global types

interface AnalysisResultsProps {
  result: AnalysisResult | null;
  loading: boolean;
  progressMessage?: string;
}

const AnalysisResults: React.FC<AnalysisResultsProps> = ({ result, loading, progressMessage }) => {

  const getRiskColor = (level: string) => {
    switch (level?.toUpperCase()) {
      case 'HIGH': return 'bg-red-600';
      case 'MEDIUM': return 'bg-amber-500';
      case 'LOW': return 'bg-green-600';
      default: return 'bg-gray-600';
    }
  };

  const getRiskIcon = (level: string) => {
    switch (level?.toUpperCase()) {
      case 'HIGH': return <AlertCircle className="w-6 h-6" />;
      case 'MEDIUM': return <AlertTriangle className="w-6 h-6" />;
      case 'LOW': return <CheckCircle2 className="w-6 h-6" />;
      default: return <AlertCircle className="w-6 h-6" />;
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-8 flex flex-col items-center justify-center h-full">
        <div className="relative">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600"></div>
          <Activity className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-blue-600 w-8 h-8" />
        </div>
        <p className="text-gray-600 font-medium mt-4">{progressMessage || 'Analyzing patient data...'}</p>
        <p className="text-gray-400 text-sm mt-2">Please wait...</p>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="bg-white rounded-xl shadow-lg p-8 flex flex-col items-center justify-center h-full text-gray-400">
        <Building2 className="w-20 h-20 mb-4 text-gray-300" />
        <h3 className="text-xl font-semibold mb-2 text-gray-600">Ready to Analyze</h3>
        <p className="text-center text-gray-500">Enter patient information and click analyze to begin triage assessment</p>
      </div>
    );
  }
  return (
    <div className="bg-white rounded-xl shadow-lg overflow-hidden h-full flex flex-col">
      <div className="overflow-y-auto flex-1 p-6">
        <div className="space-y-4">

          {/* RISK LEVEL HEADER */}
          <div className={`${getRiskColor(result.riskLevel)} text-white rounded-xl p-6 shadow-lg`}>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                {getRiskIcon(result.riskLevel)}
                <div>
                  <h2 className="text-3xl font-bold">{result.riskLevel} RISK</h2>
                  <p className="text-sm opacity-90 mt-1">{result.priority}</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm opacity-75 uppercase tracking-wide">Confidence</p>
                <p className="text-4xl font-bold">{Math.round(result.confidence * 100)}%</p>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mt-6 pt-4 border-t border-white border-opacity-30">
              <div className="flex items-center gap-2">
                <Clock className="w-5 h-5 opacity-75" />
                <div>
                  <p className="text-xs opacity-75 uppercase">Est. Wait Time</p>
                  <p className="text-lg font-semibold">{result.estimatedWaitTime}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Building2 className="w-5 h-5 opacity-75" />
                <div>
                  <p className="text-xs opacity-75 uppercase">Priority</p>
                  <p className="text-lg font-semibold">{result.priority.split('-')[0]}</p>
                </div>
              </div>
            </div>
          </div>

          {/* DEPARTMENT RECOMMENDATION */}
          <div className="bg-blue-50 border-l-4 border-blue-600 rounded-lg p-5">
            <div className="flex items-center gap-2 mb-3">
              <Building2 className="w-5 h-5 text-blue-600" />
              <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide">
                Department Recommendation
              </h3>
            </div>

            <div className="bg-white rounded-lg p-4 border border-blue-200">
              <p className="text-xs text-blue-600 font-semibold uppercase mb-1">Primary Department</p>
              <p className="text-2xl font-bold text-blue-900">{result.department.primary}</p>

              {result.department.secondary && (
                <div className="mt-3 pt-3 border-t border-gray-100">
                  <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Secondary Consult</p>
                  <p className="text-lg font-semibold text-gray-700">{result.department.secondary}</p>
                </div>
              )}
            </div>
          </div>

          {/* CONTRIBUTING FACTORS */}
          {result.contributingFactors && result.contributingFactors.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-lg p-5">
              <div className="flex items-center gap-2 mb-4">
                <TrendingUp className="w-5 h-5 text-gray-600" />
                <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide">
                  Contributing Factors
                </h3>
              </div>

              <div className="space-y-3">
                {result.contributingFactors.slice(0, 5).map((factor, index) => (
                  <div key={index} className="bg-gray-50 rounded-lg p-3">
                    <div className="flex justify-between items-center mb-2">
                      <p className="text-sm font-medium text-gray-900">{factor.factor}</p>
                      <span className="text-sm font-bold text-blue-600 ml-2">
                        {Math.round(factor.influence * 100)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
                      <div
                        className="bg-gradient-to-r from-blue-600 to-blue-400 h-2 rounded-full transition-all duration-700 ease-out"
                        style={{ width: `${factor.influence * 100}%` }}
                      ></div>
                    </div>
                    <p className="text-xs text-gray-500 mt-1 capitalize">{factor.category}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* CLINICAL REASONING */}
          <div className="bg-purple-50 border-l-4 border-purple-600 rounded-lg p-5">
            <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide mb-3">
              Clinical Reasoning
            </h3>
            <div className="bg-white rounded-lg p-4 border border-purple-200">
              <p className="text-sm text-gray-700 leading-relaxed">
                {result.clinicalReasoning}
              </p>
            </div>
          </div>

          {/* RECOMMENDED ACTIONS */}
          {result.recommendedActions && result.recommendedActions.length > 0 && (
            <div className="bg-green-50 border-l-4 border-green-600 rounded-lg p-5">
              <div className="flex items-center gap-2 mb-3">
                <CheckCircle2 className="w-5 h-5 text-green-600" />
                <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide">
                  Recommended Actions
                </h3>
              </div>

              <div className="bg-white rounded-lg border border-green-200 divide-y divide-gray-100">
                {result.recommendedActions.map((action, index) => (
                  <div key={index} className="p-3 flex items-start gap-3 hover:bg-green-50 transition-colors">
                    <CheckCircle2 className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                    <span className="text-sm text-gray-700">{action}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* PROTOCOLS */}
          {result.protocols && result.protocols.length > 0 && (
            <div className="bg-yellow-50 border-l-4 border-yellow-600 rounded-lg p-5">
              <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide mb-3">
                Activated Protocols
              </h3>
              <div className="flex flex-wrap gap-2">
                {result.protocols.map((protocol, index) => (
                  <span
                    key={index}
                    className="bg-yellow-100 border border-yellow-300 text-yellow-900 px-3 py-1 rounded-full text-xs font-semibold"
                  >
                    {protocol}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* RISK PROBABILITIES */}
          <div className="bg-white border border-gray-200 rounded-lg p-5">
            <h3 className="font-bold text-gray-900 uppercase text-sm tracking-wide mb-4">
              Risk Probability Distribution
            </h3>

            <div className="space-y-3">
              <div>
                <div className="flex justify-between items-center mb-1">
                  <span className="text-sm font-medium text-gray-700">HIGH</span>
                  <span className="text-sm font-bold text-red-600">
                    {Math.round(result.riskProbabilities.high * 100)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                  <div
                    className="bg-red-600 h-3 rounded-full transition-all duration-700"
                    style={{ width: `${result.riskProbabilities.high * 100}%` }}
                  ></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between items-center mb-1">
                  <span className="text-sm font-medium text-gray-700">MEDIUM</span>
                  <span className="text-sm font-bold text-amber-600">
                    {Math.round(result.riskProbabilities.medium * 100)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                  <div
                    className="bg-amber-500 h-3 rounded-full transition-all duration-700"
                    style={{ width: `${result.riskProbabilities.medium * 100}%` }}
                  ></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between items-center mb-1">
                  <span className="text-sm font-medium text-gray-700">LOW</span>
                  <span className="text-sm font-bold text-green-600">
                    {Math.round(result.riskProbabilities.low * 100)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                  <div
                    className="bg-green-600 h-3 rounded-full transition-all duration-700"
                    style={{ width: `${result.riskProbabilities.low * 100}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>

          {/* FOOTER */}
          <div className="bg-gray-50 rounded-lg p-4 border border-gray-200 text-center">
            <p className="text-xs text-gray-500">
              VitalPath
            </p>
            <p className="text-xs text-gray-400 mt-1">
              Generated at {new Date().toLocaleTimeString()}
            </p>
          </div>

        </div>
      </div>
    </div>
  );
};

export default AnalysisResults;