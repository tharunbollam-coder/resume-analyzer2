from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json
import asyncio
from datetime import datetime
from pathlib import Path
import pdfplumber
import google.generativeai as genai
from typing import List, Dict, Any
import os
import uuid
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
model = None
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        print("Gemini AI configured - will test on first use")
    except Exception as e:
        print(f"Failed to configure Gemini AI: {str(e)}")
        print("Falling back to mock data")
        GEMINI_API_KEY = None
        model = None
else:
    print("No GEMINI_API_KEY found - using mock data")

# Database setup
def init_database():
    conn = sqlite3.connect('resumes.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            uploaded_at DATETIME NOT NULL,
            name TEXT,
            email TEXT,
            phone TEXT,
            extracted_data TEXT,
            llm_analysis TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_database()

class ResumeAnalyzer:
    def __init__(self):
        self.extraction_prompt = """
        You are an expert HR recruiter. Analyze the following resume text and extract structured information.
        Return ONLY a valid JSON object with this exact structure (no additional text or formatting):
        
        {
            "name": "Full name of the person",
            "email": "Email address",
            "phone": "Phone number",
            "core_skills": ["list", "of", "technical", "skills"],
            "soft_skills": ["list", "of", "soft", "skills"],
            "experience_years": "estimated years of experience",
            "education": "highest education level",
            "summary": "brief professional summary"
        }
        
        If any information is not available, use null for that field.
        
        Resume text:
        """
        
        self.analysis_prompt = """
        You are an expert career coach. Based on the following resume data in JSON format,
        provide a comprehensive analysis. Return ONLY a valid JSON object with this structure:
        
        {
            "resume_rating": 8,
            "improvement_areas": "Detailed paragraph with specific, actionable advice for improving the resume. Focus on structure, content, keywords, and presentation.",
            "upskill_suggestions": [
                "Specific skill 1 - brief explanation why it's valuable",
                "Specific skill 2 - brief explanation why it's valuable",
                "Specific skill 3 - brief explanation why it's valuable"
            ]
        }
        
        Resume data:
        """

    def extract_text_from_pdf(self, pdf_file: bytes) -> str:
        """Extract text content from PDF file"""
        try:
            # Save bytes to temporary file
            temp_file = f"temp_{uuid.uuid4().hex}.pdf"
            print(f"Creating temp file: {temp_file}")
            with open(temp_file, 'wb') as f:
                f.write(pdf_file)
            
            text = ""
            print("Opening PDF with pdfplumber...")
            with pdfplumber.open(temp_file) as pdf:
                print(f"PDF has {len(pdf.pages)} pages")
                for i, page in enumerate(pdf.pages):
                    print(f"Processing page {i+1}")
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            # Clean up temp file
            print("Cleaning up temp file...")
            os.remove(temp_file)
            print("PDF text extraction completed successfully")
            return text.strip()
        except Exception as e:
            print(f"Error in PDF extraction: {str(e)}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=400, detail=f"Failed to extract text from PDF: {str(e)}")

    async def extract_structured_data(self, text: str) -> dict:
        """Extract structured data from resume text using Gemini AI"""
        if not model or not GEMINI_API_KEY:
            print("Gemini AI not available - using local extraction fallback")
            return self.extract_structured_data_local(text)
        
        try:
            print(f"Sending resume text to AI (length: {len(text)} chars)")
            print(f"First 200 chars: {text[:200]}...")
            
            prompt = f"""
            Extract the following information from this resume text and return ONLY a JSON object:
            
            {text}
            
            Return JSON with these exact fields:
            {{
                "name": "Full name",
                "email": "Email address", 
                "phone": "Phone number",
                "core_skills": ["skill1", "skill2", "skill3"],
                "soft_skills": ["skill1", "skill2", "skill3"],
                "experience_years": "Number as string",
                "education": "Highest degree",
                "summary": "Brief professional summary"
            }}
            
            If any field is not found, use appropriate placeholder values.
            """
            
            print("Making AI API call...")
            response = model.generate_content(prompt)
            print(f"AI Response received: {response.text[:500]}...")
            
            response_text = response.text.strip()
            
            # Clean up response text
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                lines = response_text.split('\n')
                response_text = '\n'.join(lines[1:-1]) if len(lines) > 2 else response_text.replace('```', '').strip()
            
            result = json.loads(response_text)
            print(f"AI extracted data successfully: {result}")
            return result
            
        except Exception as e:
            print(f"--- ERROR: AI data extraction failed: {str(e)} ---")
            print("--- FALLING BACK to local data extraction. ---")
            return self.extract_structured_data_local(text)

    def get_mock_data(self) -> dict:
        """Return mock data when AI is not available"""
        return {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+1-555-0123",
            "core_skills": ["Python", "JavaScript", "SQL", "React"],
            "soft_skills": ["Leadership", "Communication", "Problem Solving"],
            "experience_years": "5",
            "education": "Bachelor's Degree",
            "summary": "Experienced software developer with 5 years in web development"
        }

    def extract_structured_data_local(self, text: str) -> dict:
        """Lightweight local extraction for resume fields when LLM is unavailable."""
        import re

        lower = text.lower()

        # Email
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        email = email_match.group(0) if email_match else None

        # Phone (very permissive)
        phone_match = re.search(r'\+?\d[\d\-\s]{7,}\d', text)
        phone = phone_match.group(0).strip() if phone_match else None

        # Name: try 'Name:' or first line heuristics
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        name = None
        for l in lines[:8]:
            m = re.match(r'^(name[:\-]\s*)(.+)$', l, re.I)
            if m:
                name = m.group(2).strip()
                break
        if not name and lines:
            candidate = lines[0]
            if len(candidate.split()) <= 5 and not re.search(r'@|\d', candidate):
                name = candidate

        # Skills: match against a small known-skill list
        known_skills = [
            'python','java','javascript','react','node','sql','aws','docker','kubernetes',
            'machine learning','ml','c++','c#','html','css','django','flask','fastapi',
            'pandas','numpy','tensorflow','git','linux'
        ]
        core_skills = []
        for skill in known_skills:
            if skill in lower:
                core_skills.append(skill.title())

        # Soft skills
        soft_list = ['leadership','communication','problem solving','team','collaboration','adaptability','management','organization']
        soft_skills = [s.title() for s in soft_list if s in lower]

        # Experience years
        exp = None
        m = re.search(r'(\d+)\+?\s+years', lower)
        if m:
            exp = m.group(1)

        # Education
        education = None
        if 'phd' in lower or 'doctorate' in lower:
            education = 'PhD'
        elif 'master' in lower or 'ms ' in lower or 'm.s.' in lower:
            education = "Master's Degree"
        elif 'bachelor' in lower or 'bs ' in lower or 'b.s.' in lower:
            education = "Bachelor's Degree"

        # Summary: take a small snippet near top or a detected 'summary' section
        summary = None
        for i, l in enumerate(lines):
            if re.search(r'profile|summary|objective|professional summary', l.lower()):
                summary = ' '.join(lines[i:i+3])
                break
        if not summary and lines:
            summary = ' '.join(lines[0:2]) if len(lines) >= 2 else (lines[0] if lines else None)

        return {
            'name': name,
            'email': email,
            'phone': phone,
            'core_skills': core_skills,
            'soft_skills': soft_skills,
            'experience_years': exp,
            'education': education,
            'summary': summary
        }

    def analyze_locally(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Provide heuristic-based analysis when LLM is unavailable."""
        # Simple scoring heuristics
        score = 6
        reasons = []

        if extracted_data.get('name'):
            score += 1
        else:
            reasons.append('Name not detected')

        if extracted_data.get('email'):
            score += 1
        else:
            reasons.append('Email not detected')

        skills = extracted_data.get('core_skills') or []
        if len(skills) >= 4:
            score += 1
        elif len(skills) >= 2:
            score += 0
        else:
            reasons.append('Few technical skills detected')

        if extracted_data.get('experience_years'):
            try:
                years = int(extracted_data.get('experience_years'))
                if years >= 5:
                    score += 1
            except Exception:
                pass

        # Clamp score between 1 and 10
        score = max(1, min(10, score))

        improvement_areas = ''
        if reasons:
            improvement_areas = ' and '.join(reasons) + '. '
        improvement_areas += 'Consider adding quantifiable achievements, clearer formatting, and more role-specific keywords to improve ATS compatibility.'

        upskill_suggestions = []
        lower_skills = [s.lower() for s in skills]
        if not any(k in 'cloud aws azure' for k in lower_skills):
            upskill_suggestions.append('Cloud Computing (AWS/Azure) - valuable for deployment and scalability')
        if 'docker' not in lower_skills and 'kubernetes' not in lower_skills:
            upskill_suggestions.append('Docker/Kubernetes - useful for containerization and deployment workflows')
        if 'machine learning' not in lower_skills and 'data' not in lower_skills:
            upskill_suggestions.append('Data Analysis / Machine Learning basics - expanding opportunities across industries')

        return {
            'resume_rating': score,
            'improvement_areas': improvement_areas,
            'upskill_suggestions': upskill_suggestions
        }

    async def analyze_resume(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Second LLM call: Analyze the extracted data"""
        try:
            if not GEMINI_API_KEY or not model:
                print("Gemini API key not found - using local analysis fallback")
                return self.analyze_locally(extracted_data)

            print("Making Gemini API call for analysis...")
            prompt = self.analysis_prompt + json.dumps(extracted_data, indent=2)
            
            response = model.generate_content(prompt)
            print("Analysis API call completed")
            
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.split('\n', 1)[1].rsplit('\n', 1)[0]

            result = json.loads(response_text)
            print("AI analysis completed successfully")
            return result

        except Exception as e:
            print(f"--- ERROR: AI analysis failed: {str(e)} ---")
            print("--- FALLING BACK to local analysis. ---")
            return self.analyze_locally(extracted_data)

analyzer = ResumeAnalyzer()

@app.post("/api/upload")
async def upload_resume(file: UploadFile = File(...)):
    """Upload and analyze a resume"""
    try:
        print(f"=== UPLOAD START: {file.filename} ===")
        
        # Validate file type
        if not file.filename.endswith('.pdf'):
            print("ERROR: Invalid file type")
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
        # Extract text from PDF
        print("STEP 1: Extracting text from PDF...")
        text = await analyzer.extract_text_from_pdf(file)
        print(f"SUCCESS: Extracted {len(text)} characters")
        
        # Extract structured data using AI
        print("STEP 2: Starting data extraction...")
        extracted_data = await analyzer.extract_structured_data(text)
        print(f"SUCCESS: Data extraction completed - {extracted_data}")
        
        # Analyze the extracted data
        print("STEP 3: Starting resume analysis...")
        llm_analysis = await analyzer.analyze_resume(extracted_data)
        print(f"SUCCESS: Resume analysis completed - {llm_analysis}")
        
        # Save to database
        print("STEP 4: Saving to database...")
        resume_id = analyzer.save_to_database(
            filename=file.filename,
            extracted_data=extracted_data,
            llm_analysis=llm_analysis
        )
        print(f"SUCCESS: Saved to database with ID: {resume_id}")
        
        result = {
            "id": resume_id,
            "filename": file.filename,
            "uploaded_at": datetime.now().isoformat(),
            "extracted_data": extracted_data,
            "llm_analysis": llm_analysis,
            **extracted_data
        }
        
        print(f"=== UPLOAD COMPLETE: Returning result ===")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in upload_resume: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@app.get("/api/resumes")
async def get_resumes():
    """Get list of all analyzed resumes"""
    try:
        conn = sqlite3.connect('resumes.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, uploaded_at, name, email, phone
            FROM resumes
            ORDER BY uploaded_at DESC
        ''')
        
        resumes = []
        for row in cursor.fetchall():
            resumes.append({
                "id": row[0],
                "filename": row[1],
                "uploaded_at": row[2],
                "name": row[3],
                "email": row[4],
                "phone": row[5]
            })
        
        conn.close()
        return resumes
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch resumes: {str(e)}")

@app.get("/api/resumes/{resume_id}")
async def get_resume_details(resume_id: int):
    """Get detailed analysis for a specific resume"""
    try:
        conn = sqlite3.connect('resumes.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM resumes WHERE id = ?
        ''', (resume_id,))
        
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        conn.close()
        
        return {
            "id": row[0],
            "filename": row[1],
            "uploaded_at": row[2],
            "name": row[3],
            "email": row[4],
            "phone": row[5],
            "extracted_data": json.loads(row[6]) if row[6] else {},
            "llm_analysis": json.loads(row[7]) if row[7] else {}
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch resume details: {str(e)}")

@app.get("/")
async def root():
    return {"message": "Smart Resume Analyzer API is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
