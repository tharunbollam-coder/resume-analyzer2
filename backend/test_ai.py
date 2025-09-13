import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Test Gemini AI directly
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
print(f"API Key loaded: {bool(GEMINI_API_KEY)}")

if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Simple test prompt
        test_prompt = """
        Extract information from this resume text and return ONLY a JSON object:
        
        Tharun Bollam
        Software Engineer
        Email: tharun@example.com
        Skills: Python, Django, React, JavaScript, HTML, CSS
        Experience: 2 years in web development
        Education: Bachelor's in Computer Science
        
        Return JSON with: name, email, core_skills (array), experience_years, education
        """
        
        print("Making test API call...")
        response = model.generate_content(test_prompt)
        print(f"Raw response: {response.text}")
        
        # Try to parse as JSON
        response_text = response.text.strip()
        if response_text.startswith('```json'):
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        elif response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1]) if len(lines) > 2 else response_text.replace('```', '').strip()
        
        result = json.loads(response_text)
        print(f"Parsed JSON: {result}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
else:
    print("No API key found")
