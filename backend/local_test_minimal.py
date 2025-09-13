import re

def extract_structured_data_local(text: str) -> dict:
    lower = text.lower()

    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    email = email_match.group(0) if email_match else None

    phone_match = re.search(r'\+?\d[\d\-\s]{7,}\d', text)
    phone = phone_match.group(0).strip() if phone_match else None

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

    known_skills = [
        'python','java','javascript','react','node','sql','aws','docker','kubernetes',
        'machine learning','ml','c++','c#','html','css','django','flask','fastapi',
        'pandas','numpy','tensorflow','git','linux'
    ]
    core_skills = []
    for skill in known_skills:
        if skill in lower:
            core_skills.append(skill.title())

    soft_list = ['leadership','communication','problem solving','team','collaboration','adaptability','management','organization']
    soft_skills = [s.title() for s in soft_list if s in lower]

    exp = None
    m = re.search(r'(\d+)\+?\s+years', lower)
    if m:
        exp = m.group(1)

    education = None
    if 'phd' in lower or 'doctorate' in lower:
        education = 'PhD'
    elif 'master' in lower or 'ms ' in lower or 'm.s.' in lower:
        education = "Master's Degree"
    elif 'bachelor' in lower or 'bs ' in lower or 'b.s.' in lower:
        education = "Bachelor's Degree"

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

def analyze_locally(extracted_data: dict) -> dict:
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

if __name__ == '__main__':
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

print('Extracting structured data (local)...')
data = extract_structured_data_local(sample_text)
print(data)

print('\nAnalyzing locally...')
analysis = analyze_locally(data)
print(analysis)
