"""
analyzer.py - Enhanced NLP engine for AI Resume Analyzer
Composite scoring: 55% TF-IDF text similarity + 45% skill overlap ratio
Includes ATS compatibility check and categorized skill detection.
"""

import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

for resource in ['punkt', 'punkt_tab', 'stopwords']:
    nltk.download(resource, quiet=True)

STOP_WORDS = set(stopwords.words('english'))

SKILL_CATEGORIES = {
    'Programming Languages': [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby',
        'swift', 'kotlin', 'go', 'rust', 'scala', 'r', 'matlab', 'perl', 'dart',
        'solidity', 'groovy', 'lua', 'julia', 'elixir', 'haskell', 'assembly',
    ],
    'Web Development': [
        'html', 'css', 'react', 'angular', 'vue', 'node', 'express', 'django',
        'flask', 'fastapi', 'bootstrap', 'jquery', 'next.js', 'nuxt', 'svelte',
        'tailwind', 'graphql', 'webpack', 'vite', 'nestjs', 'spring boot',
        'laravel', 'rails', 'asp.net', 'wordpress', 'rest api', 'soap',
    ],
    'Databases': [
        'sql', 'mysql', 'postgresql', 'mongodb', 'sqlite', 'redis', 'oracle',
        'sql server', 'nosql', 'firebase', 'cassandra', 'elasticsearch',
        'dynamodb', 'mariadb', 'supabase', 'prisma',
    ],
    'Cloud & DevOps': [
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git', 'github', 'ci/cd',
        'jenkins', 'linux', 'bash', 'terraform', 'ansible', 'helm', 'gitlab',
        'nginx', 'prometheus', 'grafana', 'cloudformation', 'heroku', 'vercel',
        'netlify', 'bitbucket',
    ],
    'AI & Data Science': [
        'machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch',
        'scikit-learn', 'pandas', 'numpy', 'data analysis', 'data science',
        'computer vision', 'neural network', 'ai', 'llm', 'keras', 'xgboost',
        'lightgbm', 'matplotlib', 'seaborn', 'jupyter', 'spark', 'hadoop',
        'tableau', 'power bi', 'mlflow', 'hugging face',
        'statistical analysis', 'feature engineering', 'data visualization',
    ],
    'Mobile': [
        'android', 'ios', 'react native', 'flutter', 'xamarin', 'ionic', 'expo',
    ],
    'Tools & Platforms': [
        'jira', 'confluence', 'slack', 'trello', 'figma', 'postman',
        'swagger', 'vs code', 'intellij', 'celery', 'rabbitmq', 'kafka',
        'pytest', 'unittest', 'jest',
    ],
    'Soft Skills': [
        'communication', 'teamwork', 'leadership', 'problem solving',
        'project management', 'agile', 'scrum', 'time management',
        'critical thinking', 'collaboration', 'mentoring', 'adaptability',
    ],
}

SKILL_KEYWORDS = [skill for skills in SKILL_CATEGORIES.values() for skill in skills]


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s\+\#]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def extract_keywords(text: str) -> set:
    tokens = word_tokenize(clean_text(text))
    return {t for t in tokens if t not in STOP_WORDS and len(t) > 2}


def detect_skills(text: str, skill_list: list = None) -> list:
    if skill_list is None:
        skill_list = SKILL_KEYWORDS
    text_lower = text.lower()
    return [s for s in skill_list if re.search(r'\b' + re.escape(s) + r'\b', text_lower)]


def detect_skills_by_category(text: str) -> dict:
    result = {}
    for category, skills in SKILL_CATEGORIES.items():
        found = detect_skills(text, skills)
        if found:
            result[category] = found
    return result


def compute_similarity(text1: str, text2: str) -> float:
    try:
        vec = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
        tfidf = vec.fit_transform([clean_text(text1), clean_text(text2)])
        return float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0])
    except Exception:
        return 0.0


def compute_composite_score(resume_text: str, jd_text: str) -> tuple:
    """Returns (composite, tfidf_raw, skill_ratio) all in 0.0-1.0 range."""
    tfidf = compute_similarity(resume_text, jd_text)
    r_skills = detect_skills(resume_text)
    j_skills = detect_skills(jd_text)
    skill_ratio = (
        len([s for s in r_skills if s in j_skills]) / len(j_skills)
        if j_skills else tfidf
    )
    composite = min(1.0, 0.55 * tfidf + 0.45 * skill_ratio)
    return composite, tfidf, skill_ratio


def get_missing_keywords(resume_text: str, jd_text: str) -> list:
    missing = extract_keywords(jd_text) - extract_keywords(resume_text)
    missing = [w for w in missing if len(w) > 3 and not w.isdigit()]
    return sorted(missing, key=lambda x: -len(x))[:15]


def check_ats_compatibility(resume_text: str) -> dict:
    issues = []
    score = 100
    words = len(resume_text.split())

    if words < 200:
        issues.append(f"Too short ({words} words) — aim for 300-700 words")
        score -= 25
    elif words > 900:
        issues.append(f"Consider trimming ({words} words) — under 800 is ideal")
        score -= 10

    if not re.search(r'[\w.\-]+@[\w.\-]+\.\w{2,}', resume_text):
        issues.append("No email address detected — add your contact email")
        score -= 20

    if not re.search(r'[\+\d][\d\s\-\(\)]{7,}', resume_text):
        issues.append("No phone number detected — add your phone number")
        score -= 15

    resume_lower = resume_text.lower()
    for section in ['experience', 'education', 'skills']:
        if section not in resume_lower:
            issues.append(f"Missing '{section.title()}' section header")
            score -= 10

    if not re.search(r'\b(19|20)\d{2}\b', resume_text):
        issues.append("No dates found — add employment and graduation years")
        score -= 10

    return {'ats_score': max(0, score), 'ats_issues': issues, 'word_count': words}


def generate_recommendations(score: float, missing_kw: list,
                              r_skills: list, j_skills: list,
                              word_count: int) -> list:
    recs = []

    if score < 0.30:
        recs.append("Low match — rewrite your Summary section to mirror the job description's language and key requirements.")
    elif score < 0.55:
        recs.append("Moderate match — add more role-specific terminology and keywords directly from the job description.")
    else:
        recs.append("Strong match! Lead with your most relevant experience and make sure it is listed at the top.")

    lacking = [s for s in j_skills if s not in r_skills]
    if lacking:
        recs.append(f"Add these missing skills to your Skills section: {', '.join(lacking[:5])}.")

    if missing_kw:
        recs.append(f"Naturally include these JD keywords in your experience bullets: {', '.join(missing_kw[:5])}.")

    if score < 0.50:
        recs.append("Use strong action verbs: 'Developed', 'Designed', 'Implemented', 'Optimized', 'Led', 'Delivered'.")

    recs.append("Quantify achievements — 'Reduced load time by 40%' is far stronger than 'Improved performance'.")

    if word_count < 250:
        recs.append("Resume is too brief. Expand your experience with specific projects, tools used, and measurable impact.")
    elif word_count > 800:
        recs.append("Resume is long. Focus on the last 3-5 years and cut roles that are not relevant to this position.")

    if len(r_skills) < 5:
        recs.append("Add a dedicated 'Technical Skills' section listing your tools, languages, and frameworks clearly.")

    recs.append("Ideal structure: Summary → Skills → Experience (with dates) → Projects → Education → Certifications.")

    return recs[:6]


def score_label(score: float) -> dict:
    if score >= 0.75:
        return {'label': 'Excellent Match', 'color': 'green'}
    elif score >= 0.55:
        return {'label': 'Good Match', 'color': 'blue'}
    elif score >= 0.35:
        return {'label': 'Moderate Match', 'color': 'yellow'}
    else:
        return {'label': 'Low Match', 'color': 'red'}


def analyze_resume(resume_text: str, job_description: str) -> dict:
    composite, tfidf_raw, skill_raw = compute_composite_score(resume_text, job_description)

    r_skills = detect_skills(resume_text)
    j_skills = detect_skills(job_description)
    matched = [s for s in r_skills if s in j_skills]
    missing_detected = [s for s in j_skills if s not in r_skills]

    missing_kw = get_missing_keywords(resume_text, job_description)
    ats = check_ats_compatibility(resume_text)
    recs = generate_recommendations(composite, missing_kw, r_skills, j_skills, ats['word_count'])

    resume_lower = resume_text.lower()
    sections = [
        s.title() for s in
        ['education', 'experience', 'skills', 'projects', 'summary',
         'objective', 'certifications', 'achievements', 'publications']
        if s in resume_lower
    ]

    label_info = score_label(composite)

    return {
        'score':              round(composite * 100, 1),
        'tfidf_score':        round(tfidf_raw * 100, 1),
        'skill_score':        round(skill_raw * 100, 1),
        'label':              label_info['label'],
        'color':              label_info['color'],
        'matched_skills':     matched,
        'missing_skills':     missing_detected[:10],
        'missing_keywords':   missing_kw[:10],
        'recommendations':    recs,
        'sections_found':     sections,
        'resume_skill_count': len(r_skills),
        'jd_skill_count':     len(j_skills),
        'ats_score':          ats['ats_score'],
        'ats_issues':         ats['ats_issues'],
        'word_count':         ats['word_count'],
        'skills_by_category': detect_skills_by_category(resume_text),
    }
