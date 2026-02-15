import React, { useState, useEffect } from 'react';
import { Mic, MicOff, Loader } from 'lucide-react';

interface VoiceInputProps {
    onTranscript: (text: string) => void;
    language?: string;
}

const VoiceInput: React.FC<VoiceInputProps> = ({ onTranscript, language = 'en-US' }) => {
    const [isListening, setIsListening] = useState(false);
    const [isSupported, setIsSupported] = useState(true);
    const [transcript, setTranscript] = useState('');
    const [recognition, setRecognition] = useState<any>(null);

    useEffect(() => {
        // Check if browser supports Speech Recognition
        const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

        if (!SpeechRecognition) {
            setIsSupported(false);
            console.warn('Speech Recognition not supported in this browser');
            return;
        }

        // Initialize Speech Recognition
        const recognitionInstance = new SpeechRecognition();
        recognitionInstance.continuous = true;
        recognitionInstance.interimResults = true;
        recognitionInstance.lang = language;

        recognitionInstance.onresult = (event: any) => {
            let interimTranscript = '';
            let finalTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcriptPiece = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcriptPiece + ' ';
                } else {
                    interimTranscript += transcriptPiece;
                }
            }

            const fullTranscript = finalTranscript || interimTranscript;
            setTranscript(fullTranscript);

            if (finalTranscript) {
                onTranscript(finalTranscript.trim());
            }
        };

        recognitionInstance.onerror = (event: any) => {
            console.error('Speech recognition error:', event.error);
            if (event.error === 'no-speech') {
                console.log('No speech detected');
            }
            setIsListening(false);
        };

        recognitionInstance.onend = () => {
            setIsListening(false);
        };

        setRecognition(recognitionInstance);

        return () => {
            if (recognitionInstance) {
                recognitionInstance.stop();
            }
        };
    }, [language, onTranscript]);

    const toggleListening = () => {
        if (!recognition) return;

        if (isListening) {
            recognition.stop();
            setIsListening(false);
        } else {
            setTranscript('');
            recognition.start();
            setIsListening(true);
        }
    };

    if (!isSupported) {
        return (
            <div className="text-xs text-gray-400 flex items-center gap-1">
                <MicOff className="w-4 h-4" />
                <span>Voice input not supported</span>
            </div>
        );
    }

    return (
        <div className="flex items-center gap-2">
            <button
                type="button"
                onClick={toggleListening}
                className={`
          relative p-3 rounded-full transition-all duration-300 shadow-lg
          ${isListening
                        ? 'bg-red-500 hover:bg-red-600 animate-pulse'
                        : 'bg-blue-600 hover:bg-blue-700'
                    }
        `}
                title={isListening ? 'Stop listening' : 'Start voice input'}
            >
                {isListening ? (
                    <Mic className="w-5 h-5 text-white" />
                ) : (
                    <Mic className="w-5 h-5 text-white" />
                )}

                {isListening && (
                    <span className="absolute -top-1 -right-1 flex h-3 w-3">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                    </span>
                )}
            </button>

            {isListening && (
                <div className="flex-1 bg-red-50 border border-red-200 rounded-lg px-3 py-2">
                    <div className="flex items-center gap-2">
                        <Loader className="w-4 h-4 text-red-600 animate-spin" />
                        <p className="text-sm text-red-700 font-medium">
                            {transcript || 'Listening...'}
                        </p>
                    </div>
                </div>
            )}

            {!isListening && transcript && (
                <div className="flex-1 bg-green-50 border border-green-200 rounded-lg px-3 py-2">
                    <p className="text-sm text-green-700">
                        ✓ Captured: {transcript.substring(0, 50)}...
                    </p>
                </div>
            )}
        </div>
    );
};

export default VoiceInput;
