import main

sample_text = """Tharun Bollam
Software Engineer
Email: tharun@example.com
Phone: +1 555-123-4567

Summary
Experienced software engineer with 3 years of experience building web applications using Python, Django, React, and PostgreSQL.

Experience
Software Engineer at XYZ Corp (2021-2024)
- Built APIs with Django and FastAPI
- Used Docker and AWS

Skills: Python, Django, React, JavaScript, HTML, CSS, AWS, Docker

Education: Bachelor's in Computer Science
"""

print("Extracting structured data (local)...")
try:
    data = main.analyzer.extract_structured_data_local(sample_text)
    print(data)
except Exception as e:
    print("Extraction error:", e)

print('\nAnalyzing locally...')
try:
    analysis = main.analyzer.analyze_locally(data)
    print(analysis)
except Exception as e:
    print("Analysis error:", e)
