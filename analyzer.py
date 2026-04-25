"""
analyzer.py — Core NLP engine for AI Resume Analyzer
Uses: scikit-learn (TF-IDF), NLTK (tokenization, stopwords)
No paid API needed — runs 100% locally.
"""

import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Download NLTK data on first run (nltk.download is a no-op if already present)
for resource in ['punkt', 'punkt_tab', 'stopwords']:
    nltk.download(resource, quiet=True)

STOP_WORDS = set(stopwords.words('english'))

# Common tech skills to detect
SKILL_KEYWORDS = [
    # Programming Languages
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby',
    'swift', 'kotlin', 'go', 'rust', 'scala', 'r', 'matlab',
    # Web
    'html', 'css', 'react', 'angular', 'vue', 'node', 'express', 'django',
    'flask', 'fastapi', 'bootstrap', 'jquery', 'next.js', 'nuxt',
    # Databases
    'sql', 'mysql', 'postgresql', 'mongodb', 'sqlite', 'redis', 'oracle',
    'sql server', 'nosql', 'firebase',
    # Cloud / DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'git', 'github', 'ci/cd',
    'jenkins', 'linux', 'bash', 'terraform',
    # AI / Data
    'machine learning', 'deep learning', 'nlp', 'tensorflow', 'pytorch',
    'scikit-learn', 'pandas', 'numpy', 'data analysis', 'data science',
    'computer vision', 'neural network', 'ai', 'llm',
    # Soft skills
    'communication', 'teamwork', 'leadership', 'problem solving',
    'project management', 'agile', 'scrum', 'time management',
]


def clean_text(text: str) -> str:
    """Lowercase, remove special chars, normalize whitespace."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s\+\#]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def extract_keywords(text: str) -> set:
    """Extract meaningful words — removes stopwords and short tokens."""
    cleaned = clean_text(text)
    tokens = word_tokenize(cleaned)
    keywords = {t for t in tokens if t not in STOP_WORDS and len(t) > 2}
    return keywords


def detect_skills(text: str, skill_list: list) -> list:
    """Find which skills from skill_list appear in text."""
    text_lower = text.lower()
    found = []
    for skill in skill_list:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def compute_similarity(text1: str, text2: str) -> float:
    """TF-IDF cosine similarity between two documents (0.0 to 1.0)."""
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    try:
        tfidf = vectorizer.fit_transform([clean_text(text1), clean_text(text2)])
        score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
        return float(score)
    except Exception:
        return 0.0


def get_missing_keywords(resume_text: str, jd_text: str) -> list:
    """Find important JD keywords not present in resume."""
    jd_keywords = extract_keywords(jd_text)
    resume_keywords = extract_keywords(resume_text)
    missing = jd_keywords - resume_keywords
    # Filter to meaningful words (length > 3, not purely numeric)
    missing = [w for w in missing if len(w) > 3 and not w.isdigit()]
    # Sort by length (longer = more specific / important)
    missing.sort(key=lambda x: -len(x))
    return missing[:15]


def generate_recommendations(score: float, missing_skills: list,
                               resume_skills: list, jd_skills: list) -> list:
    """Generate actionable improvement suggestions based on analysis."""
    recs = []

    if score < 0.30:
        recs.append("Your resume needs significant alignment with this job. Rewrite your summary to match the role's core requirements.")
    elif score < 0.55:
        recs.append("Good foundation — add more role-specific terminology and keywords from the job description.")
    else:
        recs.append("Strong match! Make sure your most relevant experience is listed at the top.")

    lacking = [s for s in jd_skills if s not in resume_skills]
    if lacking:
        top = lacking[:4]
        recs.append(f"Add these missing skills to your Skills section: {', '.join(top)}.")

    if missing_skills:
        recs.append(f"Include these keywords from the JD naturally in your bullet points: {', '.join(missing_skills[:5])}.")

    if score < 0.50:
        recs.append("Use more action verbs: 'Developed', 'Designed', 'Implemented', 'Optimized', 'Led'.")

    recs.append("Quantify achievements — e.g., 'Reduced load time by 40%' is stronger than 'Improved performance'.")

    if len(resume_skills) < 5:
        recs.append("Your Skills section looks sparse. Add a dedicated 'Technical Skills' section with tools, languages, and frameworks.")

    recs.append("Ensure your resume has clear sections: Summary, Education, Skills, Projects, Experience.")

    return recs[:6]


def score_label(score: float) -> dict:
    """Return label and color class based on score."""
    if score >= 0.75:
        return {'label': 'Excellent Match', 'color': 'green'}
    elif score >= 0.55:
        return {'label': 'Good Match', 'color': 'blue'}
    elif score >= 0.35:
        return {'label': 'Moderate Match', 'color': 'yellow'}
    else:
        return {'label': 'Low Match', 'color': 'red'}


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """
    Main analysis function.
    Returns a dict with score, matched skills, missing skills, keywords, recommendations.
    """
    # Similarity score (0 to 100)
    raw_score = compute_similarity(resume_text, job_description)
    percentage = round(raw_score * 100, 1)

    # Skill detection
    resume_skills = detect_skills(resume_text, SKILL_KEYWORDS)
    jd_skills = detect_skills(job_description, SKILL_KEYWORDS)
    matched_skills = [s for s in resume_skills if s in jd_skills]
    missing_skills_detected = [s for s in jd_skills if s not in resume_skills]

    # Missing keywords (broader — not just from skill list)
    missing_keywords = get_missing_keywords(resume_text, job_description)

    # Recommendations
    recommendations = generate_recommendations(
        raw_score, missing_keywords, resume_skills, jd_skills
    )

    # Section detection
    sections_found = []
    resume_lower = resume_text.lower()
    for section in ['education', 'experience', 'skills', 'projects', 'summary', 'objective', 'certifications']:
        if section in resume_lower:
            sections_found.append(section.title())

    label_info = score_label(raw_score)

    return {
        'score': percentage,
        'label': label_info['label'],
        'color': label_info['color'],
        'matched_skills': matched_skills,
        'missing_skills': missing_skills_detected[:10],
        'missing_keywords': missing_keywords[:10],
        'recommendations': recommendations,
        'sections_found': sections_found,
        'resume_skill_count': len(resume_skills),
        'jd_skill_count': len(jd_skills),
    }
