"""
extractor.py - Resume quality parser and targeted fix generator
Extracts structured information and produces specific, actionable feedback.
"""

import re
from datetime import datetime

# Strong action verbs for resume bullets
ACTION_VERBS = [
    'developed', 'designed', 'implemented', 'built', 'created', 'led', 'managed',
    'delivered', 'optimized', 'improved', 'reduced', 'increased', 'automated',
    'deployed', 'architected', 'engineered', 'launched', 'scaled', 'migrated',
    'integrated', 'collaborated', 'mentored', 'trained', 'analyzed', 'established',
    'spearheaded', 'streamlined', 'revamped', 'oversaw', 'executed', 'resolved',
    'achieved', 'generated', 'boosted', 'transformed', 'coordinated', 'maintained',
    'refactored', 'debugged', 'tested', 'reviewed', 'documented', 'configured',
    'monitored', 'secured', 'researched', 'presented', 'negotiated',
]

WEAK_PHRASES = [
    'was responsible for', 'worked on', 'helped with', 'assisted in',
    'participated in', 'involved in', 'duties included', 'responsible for',
    'tasks included', 'worked as',
]

EDUCATION_LEVELS = {
    'phd':        ['phd', 'ph.d', 'doctorate', 'doctoral'],
    'masters':    ['master', 'msc', 'm.sc', 'mba', 'm.b.a', 'meng', 'mtech', 'm.tech'],
    'bachelors':  ['bachelor', 'bsc', 'b.sc', 'beng', 'btech', 'b.tech', 'b.e', 'bs ', 'ba ', 'b.a', 'b.s'],
    'associate':  ['associate', 'diploma', 'hnd'],
    'high school': ['high school', 'secondary', 'matric', 'intermediate', 'a-level', 'o-level', 'hssc'],
}


# ── Contact Info ─────────────────────────────────────────────────────────────

def extract_contact_info(text: str) -> dict:
    email   = re.search(r'[\w.\-+]+@[\w.\-]+\.\w{2,}', text)
    phone   = re.search(r'(\+?[\d][\d\s\-\(\)\.]{7,15}[\d])', text)
    linkedin = re.search(r'linkedin\.com/in/[\w\-]+', text, re.IGNORECASE)
    github  = re.search(r'github\.com/[\w\-]+', text, re.IGNORECASE)

    return {
        'email':    email.group(0)    if email    else None,
        'phone':    phone.group(0).strip() if phone else None,
        'linkedin': linkedin.group(0) if linkedin else None,
        'github':   github.group(0)   if github   else None,
    }


# ── Education Level ───────────────────────────────────────────────────────────

def detect_education_level(text: str) -> str:
    text_lower = text.lower()
    for level, keywords in EDUCATION_LEVELS.items():
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw), text_lower):
                return level
    return 'not detected'


# ── Work Experience Years ─────────────────────────────────────────────────────

def extract_experience_years(text: str) -> dict:
    pattern = r'\b(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|19\d{2}|present|current|now)\b'
    matches = re.findall(pattern, text, re.IGNORECASE)
    current_year = datetime.now().year
    total = 0

    for start, end in matches:
        try:
            sy = int(start)
            ey = current_year if end.lower() in ('present', 'current', 'now') else int(end)
            if 1990 <= sy <= current_year and sy <= ey:
                total += ey - sy
        except ValueError:
            continue

    return {
        'total_years': total,
        'ranges_found': len(matches),
        'has_dates': len(matches) > 0,
    }


# ── Quantification Check ──────────────────────────────────────────────────────

def check_quantification(text: str) -> dict:
    percentages  = re.findall(r'\d+\s*%', text)
    dollars      = re.findall(r'\$\s*[\d,.]+[kmb]?', text, re.IGNORECASE)
    scale_nums   = re.findall(
        r'\b\d+[\+]?\s*(?:users?|clients?|projects?|teams?|members?|'
        r'applications?|systems?|apis?|servers?|requests?|transactions?|'
        r'deployments?|repositories?|tickets?|bugs?)', text, re.IGNORECASE)
    all_metrics  = percentages + dollars + scale_nums

    return {
        'has_quantification': len(all_metrics) > 0,
        'metric_count': len(all_metrics),
        'examples': all_metrics[:3],
    }


# ── Action Verb Check ─────────────────────────────────────────────────────────

def check_action_verbs(text: str) -> dict:
    text_lower = text.lower()
    found    = [v for v in ACTION_VERBS if re.search(r'\b' + v + r'\b', text_lower)]
    weak     = [p for p in WEAK_PHRASES if p in text_lower]

    return {
        'has_action_verbs': len(found) > 0,
        'count': len(found),
        'found': found[:8],
        'weak_phrases': weak,
        'suggested': [v for v in ['developed', 'implemented', 'optimized', 'led', 'delivered']
                      if v not in found][:3],
    }


# ── Section Detection ─────────────────────────────────────────────────────────

SECTION_PATTERNS = {
    'summary':        r'\b(summary|profile|objective|about\s+me|overview|professional\s+profile)\b',
    'experience':     r'\b(experience|work\s+history|employment|career|work\s+experience|professional\s+experience)\b',
    'education':      r'\b(education|academic|qualification|degree|university|college|graduated)\b',
    'skills':         r'\b(skill|technical\s+skill|competenc|expertise|technologies|tools)\b',
    'projects':       r'\b(project|portfolio|work\s+sample)\b',
    'certifications': r'\b(certification|certificate|credential|license)\b',
    'achievements':   r'\b(achievement|accomplishment|award|honor|recognition)\b',
}


def detect_sections(text: str) -> dict:
    text_lower = text.lower()
    return {k: bool(re.search(v, text_lower)) for k, v in SECTION_PATTERNS.items()}


# ── Resume Quality Score ──────────────────────────────────────────────────────

def calculate_quality_score(contact: dict, experience: dict,
                              quantification: dict, action_verbs: dict,
                              sections: dict) -> dict:
    score  = 100
    issues = []

    if not contact['email']:
        score -= 15
        issues.append({'severity': 'high', 'text': 'No email address found in resume'})
    if not contact['phone']:
        score -= 10
        issues.append({'severity': 'high', 'text': 'No phone number found in resume'})
    if not contact['linkedin']:
        score -= 5
        issues.append({'severity': 'low', 'text': 'No LinkedIn URL found'})

    if not sections.get('summary'):
        score -= 10
        issues.append({'severity': 'medium', 'text': 'No Professional Summary section detected'})
    if not sections.get('experience'):
        score -= 15
        issues.append({'severity': 'high', 'text': 'No Work Experience section detected'})
    if not sections.get('skills'):
        score -= 10
        issues.append({'severity': 'high', 'text': 'No Skills section detected'})
    if not sections.get('education'):
        score -= 10
        issues.append({'severity': 'high', 'text': 'No Education section detected'})

    if not experience['has_dates']:
        score -= 10
        issues.append({'severity': 'medium', 'text': 'No employment dates (years) found'})

    if not quantification['has_quantification']:
        score -= 10
        issues.append({'severity': 'medium', 'text': 'No quantified achievements found (no numbers/metrics)'})

    if not action_verbs['has_action_verbs']:
        score -= 5
        issues.append({'severity': 'low', 'text': 'No strong action verbs detected in bullets'})

    return {'score': max(0, score), 'issues': issues}


# ── Exact Targeted Fixes ──────────────────────────────────────────────────────

def generate_exact_fixes(contact: dict, sections: dict, experience: dict,
                          quantification: dict, action_verbs: dict,
                          missing_skills: list, missing_keywords: list,
                          jd_text: str) -> list:
    """
    Generates specific, copy-paste-ready instructions for improving the resume.
    Each fix has: section, priority (high/medium/low), fix (exact instruction).
    """
    fixes = []

    # ── Contact fixes
    if not contact['email']:
        fixes.append({
            'priority': 'high',
            'section': 'Header / Contact',
            'fix': 'Add your email address to the top of your resume. Example: "yourname@email.com"',
        })
    if not contact['phone']:
        fixes.append({
            'priority': 'high',
            'section': 'Header / Contact',
            'fix': 'Add your phone number. Example: "+92-300-1234567"',
        })
    if not contact['linkedin']:
        fixes.append({
            'priority': 'medium',
            'section': 'Header / Contact',
            'fix': 'Add your LinkedIn URL. Example: "linkedin.com/in/your-name"',
        })

    # ── Missing Skills fix
    if missing_skills:
        top_missing = ', '.join(missing_skills[:6])
        if not sections.get('skills'):
            fixes.append({
                'priority': 'high',
                'section': 'Add Skills Section',
                'fix': f'Create a "Technical Skills" section and add these required skills: {top_missing}',
            })
        else:
            fixes.append({
                'priority': 'high',
                'section': 'Skills Section',
                'fix': f'Add these {len(missing_skills)} skills that the job requires but are missing from your resume: {top_missing}',
            })

    # ── Missing Summary fix
    if not sections.get('summary'):
        # Try to extract job title from JD
        title_match = re.search(r'(?:job title|position|role)[:\s]+(.+)', jd_text, re.IGNORECASE)
        role = title_match.group(1).split('\n')[0].strip() if title_match else 'the role'
        kw_sample = ', '.join(missing_keywords[:3]) if missing_keywords else 'your top skills'
        fixes.append({
            'priority': 'high',
            'section': 'Add Professional Summary',
            'fix': (
                f'Add a 2-3 line Professional Summary at the very top of your resume. '
                f'Example: "[Your Title] with [X] years of experience in {kw_sample}. '
                f'Proven track record of delivering high-quality solutions. '
                f'Seeking a {role} position to contribute and grow."'
            ),
        })

    # ── Employment dates fix
    if not experience['has_dates']:
        fixes.append({
            'priority': 'high',
            'section': 'Experience Section',
            'fix': 'Add start and end years to every job. Example: "Software Engineer — Company Name  (2021 – Present)"',
        })

    # ── Quantification fix
    if not quantification['has_quantification']:
        fixes.append({
            'priority': 'medium',
            'section': 'Experience Section',
            'fix': (
                'Add numbers to at least 3 bullet points. '
                'Examples: '
                '"Developed REST API serving 50,000+ daily requests" | '
                '"Reduced page load time by 40% through caching" | '
                '"Led a team of 4 developers to deliver the project on time"'
            ),
        })
    elif quantification['metric_count'] < 3:
        fixes.append({
            'priority': 'medium',
            'section': 'Experience Section',
            'fix': f'You have {quantification["metric_count"]} quantified bullet(s). Aim for at least 4-5. Add numbers to more bullets (% improvements, team sizes, users, scale).',
        })

    # ── Weak phrases fix
    if action_verbs.get('weak_phrases'):
        weak_list = ', '.join([f'"{p}"' for p in action_verbs['weak_phrases'][:3]])
        suggested = ', '.join([f'"{v.title()}"' for v in (action_verbs.get('suggested') or ['Developed', 'Built', 'Optimized'])])
        fixes.append({
            'priority': 'medium',
            'section': 'Experience Section',
            'fix': f'Replace weak phrases {weak_list} with strong action verbs: {suggested}. Example: "Was responsible for the API" → "Designed and deployed RESTful API"',
        })
    elif not action_verbs['has_action_verbs']:
        fixes.append({
            'priority': 'medium',
            'section': 'Experience Section',
            'fix': 'Start every bullet point with a strong action verb. Use: "Developed", "Designed", "Implemented", "Optimized", "Led", "Automated", "Deployed"',
        })

    # ── Missing Keywords fix
    if missing_keywords:
        kw_sample = ', '.join(missing_keywords[:5])
        fixes.append({
            'priority': 'medium',
            'section': 'Throughout Resume',
            'fix': f'Naturally include these keywords from the job description in your bullets and summary: {kw_sample}',
        })

    # ── Missing sections
    if not sections.get('projects'):
        fixes.append({
            'priority': 'low',
            'section': 'Add Projects Section',
            'fix': 'Add a Projects section with 2-3 relevant personal or academic projects. Include: project name, tech stack used, and what it does.',
        })
    if not sections.get('certifications'):
        fixes.append({
            'priority': 'low',
            'section': 'Consider Adding',
            'fix': 'Add a Certifications section if you have any relevant certificates (e.g., AWS, Google, Coursera, LinkedIn Learning).',
        })

    return fixes


# ── Master Parse Function ─────────────────────────────────────────────────────

def parse_resume(text: str, missing_skills: list = None,
                  missing_keywords: list = None, jd_text: str = '') -> dict:
    contact        = extract_contact_info(text)
    education      = detect_education_level(text)
    experience     = extract_experience_years(text)
    quantification = check_quantification(text)
    action_verbs   = check_action_verbs(text)
    sections       = detect_sections(text)
    quality        = calculate_quality_score(contact, experience, quantification, action_verbs, sections)
    exact_fixes    = generate_exact_fixes(
        contact, sections, experience, quantification, action_verbs,
        missing_skills or [], missing_keywords or [], jd_text
    )

    return {
        'contact':         contact,
        'education_level': education,
        'experience':      experience,
        'quantification':  quantification,
        'action_verbs':    action_verbs,
        'sections':        sections,
        'quality_score':   quality['score'],
        'quality_issues':  quality['issues'],
        'exact_fixes':     exact_fixes,
    }
