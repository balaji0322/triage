import PyPDF2
import base64
import re
import json
from typing import Dict, Any, Optional
import warnings
# Suppress the FutureWarning from google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google.generativeai")

import google.generativeai as genai
from PIL import Image
import io

class DocumentProcessor:
    """
    Process uploaded medical documents (PDF, images) and extract patient data
    """
    
    def __init__(self, gemini_api_key: Optional[str] = None):
        self.gemini_api_key = gemini_api_key
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
            return ""
    
    def extract_text_from_base64_pdf(self, base64_data: str) -> str:
        """Extract text from base64 encoded PDF"""
        try:
            # Remove data URL prefix if present
            if 'base64,' in base64_data:
                base64_data = base64_data.split('base64,')[1]
            
            # Decode base64
            pdf_bytes = base64.b64decode(base64_data)
            
            # Read PDF
            pdf_file = io.BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting base64 PDF text: {e}")
            return ""
    
    def process_image(self, image_data: bytes) -> str:
        """Process image and extract text using OCR"""
        try:
            import pytesseract
            
            image = Image.open(io.BytesIO(image_data))
            text = pytesseract.image_to_string(image)
            return text.strip()
        except ImportError:
            print("⚠ pytesseract not available, skipping OCR")
            return ""
        except Exception as e:
            print(f"Error processing image: {e}")
            return ""
    
    def extract_patient_data_with_ai(self, document_text: str) -> Dict[str, Any]:
        """
        Use Gemini AI to extract structured patient data from document text
        """
        if not self.model:
            print("⚠ Gemini API not configured, using regex extraction")
            return self.extract_patient_data_regex(document_text)
        
        try:
            prompt = f"""
You are a medical document parser. Extract patient information from this medical document.

Document Text:
{document_text[:3000]}

Extract and return ONLY a valid JSON object with these fields (use null if not found):
{{
  "patient_name": "string or null",
  "patient_id": "string or null",
  "age": number or null,
  "gender": "Male/Female/Other or null",
  "date_of_birth": "string or null",
  "chief_complaint": "string or null",
  "symptoms": "string (detailed description) or null",
  "blood_pressure": "systolic/diastolic format or null",
  "heart_rate": number or null,
  "temperature": number or null,
  "respiratory_rate": number or null,
  "oxygen_saturation": number or null,
  "pre_existing_conditions": ["array of conditions"] or [],
  "current_medications": ["array of medications"] or [],
  "allergies": ["array of allergies"] or [],
  "presenting_problem": "string or null"
}}

IMPORTANT: Return ONLY the JSON object, no explanation or markdown.
"""
            
            response = self.model.generate_content(prompt)
            json_text = response.text.strip()
            
            # Clean up markdown if present
            if '```json' in json_text:
                json_text = json_text.split('```json')[1].split('```')[0].strip()
            elif '```' in json_text:
                json_text = json_text.split('```')[1].split('```')[0].strip()
            
            # Parse JSON
            extracted_data = json.loads(json_text)
            
            print("✅ AI extraction successful")
            return self.normalize_extracted_data(extracted_data)
            
        except json.JSONDecodeError as e:
            print(f"⚠ AI returned invalid JSON: {e}")
            print(f"Response was: {response.text[:200]}")
            return self.extract_patient_data_regex(document_text)
        except Exception as e:
            print(f"⚠ AI extraction error: {e}")
            return self.extract_patient_data_regex(document_text)
    
    def extract_patient_data_regex(self, text: str) -> Dict[str, Any]:
        """
        Fallback: Extract patient data using regex patterns
        """
        data = {
            "patient_name": None,
            "patient_id": None,
            "age": None,
            "gender": None,
            "symptoms": None,
            "blood_pressure": None,
            "heart_rate": None,
            "temperature": None,
            "respiratory_rate": None,
            "oxygen_saturation": None,
            "pre_existing_conditions": [],
            "current_medications": []
        }
        
        # Patient ID patterns
        id_patterns = [
            r'Patient\s*ID[:\s]+([A-Z0-9-]+)',
            r'MRN[:\s]+([A-Z0-9-]+)',
            r'Medical\s*Record[:\s]+([A-Z0-9-]+)'
        ]
        for pattern in id_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['patient_id'] = match.group(1)
                break
        
        # Age
        age_match = re.search(r'Age[:\s]+(\d+)', text, re.IGNORECASE)
        if age_match:
            data['age'] = int(age_match.group(1))
        
        # Gender
        if re.search(r'\b(male|man)\b', text, re.IGNORECASE) and not re.search(r'female', text, re.IGNORECASE):
            data['gender'] = 'Male'
        elif re.search(r'\b(female|woman)\b', text, re.IGNORECASE):
            data['gender'] = 'Female'
        
        # Blood Pressure
        bp_match = re.search(r'(?:BP|Blood\s*Pressure)[:\s]*(\d{2,3})\s*/\s*(\d{2,3})', text, re.IGNORECASE)
        if bp_match:
            data['blood_pressure'] = f"{bp_match.group(1)}/{bp_match.group(2)}"
        
        # Heart Rate
        hr_match = re.search(r'(?:HR|Heart\s*Rate|Pulse)[:\s]*(\d{2,3})', text, re.IGNORECASE)
        if hr_match:
            data['heart_rate'] = int(hr_match.group(1))
        
        # Temperature
        temp_match = re.search(r'(?:Temp|Temperature)[:\s]*([\d.]+)\s*[°]?F?', text, re.IGNORECASE)
        if temp_match:
            data['temperature'] = float(temp_match.group(1))
        
        # Oxygen Saturation
        spo2_match = re.search(r'(?:SpO2|O2\s*Sat|Oxygen)[:\s]*(\d{2,3})\s*%?', text, re.IGNORECASE)
        if spo2_match:
            data['oxygen_saturation'] = int(spo2_match.group(1))
        
        # Respiratory Rate
        rr_match = re.search(r'(?:RR|Respiratory\s*Rate)[:\s]*(\d{1,2})', text, re.IGNORECASE)
        if rr_match:
            data['respiratory_rate'] = int(rr_match.group(1))
        
        # Chief Complaint / Symptoms
        cc_patterns = [
            r'Chief\s*Complaint[:\s]+([^\n]+)',
            r'Presenting\s*Problem[:\s]+([^\n]+)',
            r'Reason\s*for\s*Visit[:\s]+([^\n]+'
        ]
        for pattern in cc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                data['symptoms'] = match.group(1).strip()
                break
        
        # Medical History
        conditions = []
        condition_keywords = ['diabetes', 'hypertension', 'asthma', 'copd', 'heart disease', 
                             'kidney disease', 'cancer', 'stroke']
        for keyword in condition_keywords:
            if re.search(rf'\b{keyword}\b', text, re.IGNORECASE):
                conditions.append(keyword.title())
        data['pre_existing_conditions'] = conditions
        
        print("✅ Regex extraction completed")
        return self.normalize_extracted_data(data)
    
    def normalize_extracted_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize extracted data to match triage system format
        """
        normalized = {
            "patient_id": data.get('patient_id') or f"PT-DOC-{hash(str(data)) % 10000:04d}",
            "age": data.get('age'),
            "gender": data.get('gender'),
            "symptoms": data.get('symptoms') or data.get('chief_complaint') or data.get('presenting_problem'),
            "vitals": {},
            "pre_existing_conditions": data.get('pre_existing_conditions', [])
        }
        
        # Parse blood pressure
        if data.get('blood_pressure'):
            bp = data['blood_pressure']
            if isinstance(bp, str) and '/' in bp:
                sys, dia = bp.split('/')
                normalized['vitals']['blood_pressure_systolic'] = int(sys.strip())
                normalized['vitals']['blood_pressure_diastolic'] = int(dia.strip())
        
        # Other vitals
        if data.get('heart_rate'):
            normalized['vitals']['heart_rate'] = int(data['heart_rate'])
        
        if data.get('temperature'):
            normalized['vitals']['temperature'] = float(data['temperature'])
        
        if data.get('oxygen_saturation'):
            normalized['vitals']['spo2'] = int(data['oxygen_saturation'])
        
        if data.get('respiratory_rate'):
            normalized['vitals']['respiratory_rate'] = int(data['respiratory_rate'])
        
        # Set defaults for missing vitals
        if 'blood_pressure_systolic' not in normalized['vitals']:
            normalized['vitals']['blood_pressure_systolic'] = 120
            normalized['vitals']['blood_pressure_diastolic'] = 80
        
        if 'heart_rate' not in normalized['vitals']:
            normalized['vitals']['heart_rate'] = 75
        
        if 'temperature' not in normalized['vitals']:
            normalized['vitals']['temperature'] = 98.6
        
        if 'spo2' not in normalized['vitals']:
            normalized['vitals']['spo2'] = 98
        
        if 'respiratory_rate' not in normalized['vitals']:
            normalized['vitals']['respiratory_rate'] = 16
        
        return normalized
    
    def process_document(self, file_data: bytes, file_type: str) -> Dict[str, Any]:
        """
        Main entry point: Process uploaded document and extract patient data
        """
        print(f"\n{'='*70}")
        print(f"📄 PROCESSING DOCUMENT (Type: {file_type})")
        print(f"{'='*70}\n")
        
        # Extract text based on file type
        if file_type == 'application/pdf':
            text = self.extract_text_from_base64_pdf(file_data.decode() if isinstance(file_data, bytes) else file_data)
        elif file_type.startswith('image/'):
            text = self.process_image(file_data)
        else:
            print(f"⚠ Unsupported file type: {file_type}")
            return {"error": "Unsupported file type"}
        
        if not text:
            print("⚠ No text extracted from document")
            return {"error": "Could not extract text from document"}
        
        print(f"✅ Extracted {len(text)} characters")
        print(f"Preview: {text[:200]}...\n")
        
        # Extract structured data
        patient_data = self.extract_patient_data_with_ai(text)
        
        print("\n✅ EXTRACTION COMPLETE")
        print(f"Patient ID: {patient_data.get('patient_id')}")
        print(f"Age: {patient_data.get('age')}, Gender: {patient_data.get('gender')}")
        print(f"Vitals: {patient_data.get('vitals')}")
        print(f"{'='*70}\n")
        
        return patient_data


# Test function
if __name__ == "__main__":
    # Test with sample text
    processor = DocumentProcessor()
    
    sample_text = """
    EMERGENCY DEPARTMENT RECORD
    
    Patient Name: John Doe
    Patient ID: MRN-12345
    Age: 58 years
    Gender: Male
    Date: 02/15/2026
    
    VITAL SIGNS:
    Blood Pressure: 165/105 mmHg
    Heart Rate: 118 bpm
    Temperature: 98.2°F
    Respiratory Rate: 22/min
    SpO2: 94%
    
    CHIEF COMPLAINT:
    Severe crushing chest pain radiating to left arm and jaw, heavy sweating
    
    MEDICAL HISTORY:
    - Type 2 Diabetes
    - Hypertension
    - Hyperlipidemia
    
    CURRENT MEDICATIONS:
    - Metformin 1000mg BID
    - Lisinopril 20mg daily
    - Atorvastatin 40mg daily
    """
    
    result = processor.extract_patient_data_regex(sample_text)
    print("\nExtracted Data:")
    print(json.dumps(result, indent=2))