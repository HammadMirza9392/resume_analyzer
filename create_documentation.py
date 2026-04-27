"""
create_documentation.py
Run this once to generate the project documentation .docx file.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ─── Page margins ───────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

# ─── Color constants ─────────────────────────────────────────────────────────
PURPLE     = RGBColor(0x6c, 0x63, 0xff)
DARK_BLUE  = RGBColor(0x1e, 0x3a, 0x5f)
DARK_GRAY  = RGBColor(0x37, 0x41, 0x51)
ACCENT     = RGBColor(0x4f, 0x46, 0xe5)
GREEN      = RGBColor(0x16, 0xa3, 0x4a)
RED        = RGBColor(0xdc, 0x26, 0x26)
ORANGE     = RGBColor(0xea, 0x58, 0x0c)
LIGHT_BG   = RGBColor(0xed, 0xe9, 0xff)
WHITE      = RGBColor(0xff, 0xff, 0xff)


def set_cell_bg(cell, hex_color: str):
    """Set table cell background color."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)


def cell_border(cell):
    """Add a thin bottom border to a table cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('bottom',):
        border = OxmlElement(f'w:{side}')
        border.set(qn('w:val'),   'single')
        border.set(qn('w:sz'),    '4')
        border.set(qn('w:color'), 'C7C2FF')
        tcBorders.append(border)
    tcPr.append(tcBorders)


def heading1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    run.font.size  = Pt(18)
    run.font.bold  = True
    run.font.color.rgb = DARK_BLUE
    # bottom border
    pPr    = p._p.get_or_add_pPr()
    pBdr   = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'),   'single')
    bottom.set(qn('w:sz'),    '6')
    bottom.set(qn('w:color'), '6c63ff')
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def heading2(text, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(3)
    run = p.add_run(text)
    run.font.size  = Pt(13)
    run.font.bold  = True
    run.font.color.rgb = color or ACCENT
    return p


def heading3(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run(text)
    run.font.size  = Pt(11)
    run.font.bold  = True
    run.font.color.rgb = DARK_GRAY
    return p


def body(text, bold_parts=None):
    """Add a body paragraph. bold_parts is a list of substrings to bold."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(4)
    if not bold_parts:
        run = p.add_run(text)
        run.font.size = Pt(10.5)
        run.font.color.rgb = DARK_GRAY
    else:
        remaining = text
        for bold_str in bold_parts:
            idx = remaining.find(bold_str)
            if idx == -1:
                continue
            before = remaining[:idx]
            after  = remaining[idx + len(bold_str):]
            if before:
                r = p.add_run(before)
                r.font.size = Pt(10.5)
                r.font.color.rgb = DARK_GRAY
            r = p.add_run(bold_str)
            r.font.size = Pt(10.5)
            r.font.bold = True
            r.font.color.rgb = DARK_GRAY
            remaining = after
        if remaining:
            r = p.add_run(remaining)
            r.font.size = Pt(10.5)
            r.font.color.rgb = DARK_GRAY
    return p


def bullet(text, level=0, color=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent   = Cm(0.5 + level * 0.6)
    p.paragraph_format.space_before  = Pt(1)
    p.paragraph_format.space_after   = Pt(3)
    run = p.add_run(text)
    run.font.size = Pt(10.5)
    run.font.color.rgb = color or DARK_GRAY
    return p


def code_block(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent  = Cm(0.8)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after  = Pt(3)
    run = p.add_run(text)
    run.font.name  = 'Courier New'
    run.font.size  = Pt(9)
    run.font.color.rgb = RGBColor(0x1e, 0x40, 0xaf)
    # gray background
    rPr = run._r.get_or_add_rPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:fill'),  'F1F5F9')
    shd.set(qn('w:color'), 'auto')
    rPr.append(shd)
    return p


def two_col_table(rows, header=None):
    """Neat two-column table. rows = list of (left, right) tuples."""
    col_count = 2
    t = doc.add_table(rows=len(rows) + (1 if header else 0), cols=col_count)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    idx = 0
    if header:
        for ci, h in enumerate(header):
            cell = t.cell(0, ci)
            set_cell_bg(cell, '4F46E5')
            p = cell.paragraphs[0]
            run = p.add_run(h)
            run.font.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = WHITE
        idx = 1
    for ri, (left, right) in enumerate(rows):
        row_idx = ri + idx
        bg = 'F5F3FF' if ri % 2 == 0 else 'FFFFFF'
        lc = t.cell(row_idx, 0)
        rc = t.cell(row_idx, 1)
        set_cell_bg(lc, bg)
        set_cell_bg(rc, bg)
        lp = lc.paragraphs[0]
        lr = lp.add_run(left)
        lr.font.size  = Pt(10)
        lr.font.bold  = True
        lr.font.color.rgb = DARK_GRAY
        rp = rc.paragraphs[0]
        rr = rp.add_run(right)
        rr.font.size  = Pt(10)
        rr.font.color.rgb = DARK_GRAY
    # Column widths
    for row in t.rows:
        row.cells[0].width = Cm(5.5)
        row.cells[1].width = Cm(10.5)
    return t


def info_box(lines, bg_hex='EDE9FF', border_hex='6C63FF'):
    """Colored info box using a single-cell table."""
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    cell = t.cell(0, 0)
    set_cell_bg(cell, bg_hex)
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('top', 'bottom', 'left', 'right'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'),   'single')
        b.set(qn('w:sz'),    '12')
        b.set(qn('w:color'), border_hex)
        tcBorders.append(b)
    tcPr.append(tcBorders)
    first = True
    for line in lines:
        if first:
            p = cell.paragraphs[0]
            first = False
        else:
            p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        run = p.add_run(line)
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x1e, 0x1b, 0x4b)
    doc.add_paragraph()  # spacer after box


def spacer(size_pt=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(size_pt)
    p.paragraph_format.space_after  = Pt(0)


# ═════════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ═════════════════════════════════════════════════════════════════════════════

cover = doc.add_paragraph()
cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
cover.paragraph_format.space_before = Pt(60)

r = cover.add_run('AI RESUME ANALYZER')
r.font.size = Pt(28)
r.font.bold = True
r.font.color.rgb = PURPLE

doc.add_paragraph()
p2 = doc.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = p2.add_run('Project Documentation')
r2.font.size = Pt(16)
r2.font.color.rgb = DARK_GRAY

doc.add_paragraph()
p3 = doc.add_paragraph()
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
r3 = p3.add_run('Semester 4 Mini Project')
r3.font.size = Pt(13)
r3.font.color.rgb = DARK_GRAY

p4 = doc.add_paragraph()
p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
r4 = p4.add_run('Department of Computer Science  |  GGC Jhang')
r4.font.size = Pt(12)
r4.font.color.rgb = DARK_GRAY

p5 = doc.add_paragraph()
p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
r5 = p5.add_run('Academic Year 2025 – 2026')
r5.font.size = Pt(11)
r5.font.color.rgb = DARK_GRAY

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 1. PROJECT OVERVIEW
# ═════════════════════════════════════════════════════════════════════════════
heading1('1.  Project Overview')

body(
    'AI Resume Analyzer is a web-based application that automatically compares a candidate\'s '
    'resume against a job description and produces a detailed, actionable analysis report. '
    'It tells the user exactly how well their resume matches the job, what skills are missing, '
    'how to improve their ATS (Applicant Tracking System) score, and gives a prioritized list '
    'of specific changes to make.'
)

heading2('1.1  Purpose')
body(
    'Many qualified candidates are rejected because their resume does not match the keywords '
    'or skills listed in the job description. This project solves that problem by giving '
    'students and professionals a free tool to:'
)
for b in [
    'Instantly see how well their resume matches any job posting',
    'Identify exactly which skills and keywords are missing',
    'Get a resume quality score (contact info, sections, writing style)',
    'Check ATS compatibility so their resume is not filtered out',
    'Download a professionally formatted PDF analysis report',
]:
    bullet(b)

heading2('1.2  Project Scope')
two_col_table([
    ('Project Type',      'Web Application (Full-Stack)'),
    ('Platform',          'Runs locally on any computer via a web browser'),
    ('Input',             'Resume (PDF upload or paste text) + Job Description (pasted text)'),
    ('Output',            'On-screen analysis results + downloadable PDF report'),
    ('Language Support',  'English only'),
    ('File Formats',      'PDF and TXT resumes supported'),
], header=('Property', 'Value'))
spacer()

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 2. TECHNOLOGY STACK
# ═════════════════════════════════════════════════════════════════════════════
heading1('2.  Technology Stack')

body(
    'The project uses a combination of Python backend technologies and web frontend technologies. '
    'Below is the complete list of every technology used, what it is, and why it was chosen.'
)

heading2('2.1  Backend Technologies (Python)')

two_col_table([
    ('Python 3.x',
     'The main programming language. All backend logic, NLP processing, and PDF generation is '
     'written in Python. Chosen because of its powerful libraries for data science and NLP.'),
    ('Flask 3.0.3',
     'A lightweight Python web framework. It handles HTTP requests from the browser, runs the '
     'analysis when the user clicks "Analyze", and serves the results back as JSON. '
     'It also serves HTML, CSS, and JS files to the browser.'),
    ('NLTK 3.8.1  (Natural Language Toolkit)',
     'A Python library for processing human language (text). Used for: tokenizing text into words, '
     'removing stop words (common words like "the", "and", "is"), and extracting meaningful keywords '
     'from both the resume and job description.'),
    ('scikit-learn >= 1.6.0',
     'A machine learning library. Used specifically for TF-IDF vectorization '
     '(converting text into numbers) and computing cosine similarity '
     '(measuring how similar two documents are). This is the mathematical core of the match score.'),
    ('PyPDF2 3.0.1',
     'Used to extract text from uploaded PDF resumes. When a user uploads a .pdf file, '
     'PyPDF2 reads each page and converts it to plain text for analysis.'),
    ('ReportLab >= 4.0.0',
     'A professional PDF generation library. Used to create the downloadable analysis report '
     'with colored boxes, progress bars, ring charts, and tables — all rendered server-side.'),
    ('fpdf2 >= 2.7.0',
     'A simpler PDF library used specifically to generate the 4 test/fake resume PDF files '
     'used during development and testing.'),
    ('re  (Regular Expressions)',
     'Built-in Python library. Used throughout the project to detect emails, phone numbers, '
     'LinkedIn/GitHub URLs, dates, percentages, dollar amounts, and weak phrases in resume text.'),
    ('xml.sax.saxutils',
     'Built-in Python library used to escape special characters (& < >) in text before '
     'embedding them inside ReportLab Paragraph XML markup, preventing parsing errors.'),
], header=('Technology', 'Role in This Project'))
spacer()

heading2('2.2  Frontend Technologies (Browser)')

two_col_table([
    ('HTML5',
     'Defines the structure of the web page — the form, tabs, cards, score displays, and all '
     'visible elements. Uses semantic HTML tags like <header>, <main>, <footer>, <section>.'),
    ('CSS3',
     'Handles all visual styling: dark theme color palette, responsive grid layouts, animated '
     'progress bars, colored tag pills, card hover effects, and the badge/chip components. '
     'Uses CSS custom properties (variables) for the entire color system.'),
    ('Vanilla JavaScript (ES6+)',
     'Handles all browser-side logic: sending the form to the server (Fetch API / AJAX), '
     'rendering the results on screen without page reload, animating counters and bars, '
     'drawing the score gauge with HTML5 Canvas, drag-and-drop file uploads, and downloading '
     'the PDF report from the server.'),
    ('HTML5 Canvas API',
     'Used to draw the semi-circular score gauge chart on the results page. A JavaScript '
     'function uses canvas.arc() to draw the background ring and a colored arc proportional '
     'to the score percentage.'),
    ('Fetch API',
     'Modern browser API used to send the resume and job description to the Flask server '
     'asynchronously (without reloading the page) and to request the PDF download.'),
    ('Google Fonts',
     'Syne and DM Sans font families loaded from Google Fonts CDN for professional typography.'),
], header=('Technology', 'Role in This Project'))
spacer()

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 3. KEY ALGORITHMS AND CONCEPTS
# ═════════════════════════════════════════════════════════════════════════════
heading1('3.  Key Algorithms and Concepts')

heading2('3.1  TF-IDF  (Term Frequency – Inverse Document Frequency)')
body(
    'TF-IDF is a numerical method to measure how important a word is in a document '
    'compared to a collection of documents. It is the primary text similarity algorithm used.'
)
bullet('TF (Term Frequency) = how often a word appears in a document', level=0)
bullet('IDF (Inverse Document Frequency) = penalizes words that appear in almost every document (like "the", "a", "is")', level=0)
bullet('TF-IDF Score = TF × IDF — rare words that appear frequently in the document get a high score', level=0)
body(
    'In this project: both the resume text and job description text are converted into '
    'TF-IDF vectors (a table of numbers). The cosine similarity between these two vectors '
    'is calculated to get the Text Similarity Score (0% to 100%).'
)
info_box([
    'Example: If the job description says "Python developer" 5 times and the resume also contains',
    '"Python developer" multiple times, the TF-IDF vectors will be similar, giving a high score.',
    '',
    'Code location: compute_similarity() in analyzer.py',
    'Library used: TfidfVectorizer and cosine_similarity from scikit-learn',
])

heading2('3.2  Cosine Similarity')
body(
    'Cosine similarity measures the angle between two vectors. When the angle is 0° (vectors '
    'point in the same direction), similarity = 1.0 (100%). When the angle is 90° (completely '
    'different), similarity = 0.0 (0%). This is ideal for comparing documents because it '
    'is not affected by document length — a short resume and a long resume can still score well '
    'if they cover the same topics.'
)

heading2('3.3  Composite Scoring Formula')
body(
    'Pure TF-IDF alone is not perfect for resume matching, because two resumes with slightly '
    'different vocabulary but the same skills might score low. To fix this, the project '
    'uses a composite (combined) score:'
)
info_box([
    'Composite Score  =  (0.55 × TF-IDF Similarity)  +  (0.45 × Skill Overlap Ratio)',
    '',
    'TF-IDF Similarity:  How similar the overall text of both documents is (0.0 to 1.0)',
    'Skill Overlap Ratio:  (Skills in Resume that are also in JD) ÷ (Total Skills in JD)',
    '',
    'The 55% / 45% weights were chosen because text similarity is the strongest signal,',
    'but direct skill matching is almost as important for hiring decisions.',
], bg_hex='EDE9FF', border_hex='6C63FF')

heading2('3.4  Regex (Regular Expressions)')
body(
    'The project uses Python regular expressions (re library) extensively for structured '
    'data extraction from free-form resume text:'
)
two_col_table([
    ('Email detection',        r'[\w.\-+]+@[\w.\-]+\.\w{2,}'),
    ('Phone number detection', r'(\+?[\d][\d\s\-\(\)\.]{7,15}[\d])'),
    ('LinkedIn URL',           r'linkedin\.com/in/[\w\-]+'),
    ('GitHub URL',             r'github\.com/[\w\-]+'),
    ('Employment dates',       r'\b(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|present)\b'),
    ('Percentage metrics',     r'\d+\s*%'),
    ('Dollar amounts',         r'\$\s*[\d,.]+[kmb]?'),
    ('Team size / scale',      r'\b\d+[\+]?\s*(?:users?|clients?|teams?|members?...)'),
], header=('What it Detects', 'Pattern Used'))
spacer()

heading2('3.5  Skill Detection')
body(
    'The project maintains a hand-curated dictionary of 150+ skills organized into 8 categories. '
    'Each skill is searched in the text using word-boundary regex (\\b) to avoid partial matches '
    '(so "python" matches "Python" but not "cpython").'
)
two_col_table([
    ('Programming Languages', 'Python, Java, JavaScript, TypeScript, C++, C#, PHP, Ruby, Swift, Kotlin, Go, Rust, Scala...'),
    ('Web Development',       'HTML, CSS, React, Angular, Vue, Node.js, Express, Django, Flask, FastAPI, Next.js, GraphQL...'),
    ('Databases',             'SQL, MySQL, PostgreSQL, MongoDB, SQLite, Redis, Oracle, Firebase, Cassandra, Elasticsearch...'),
    ('Cloud & DevOps',        'AWS, Azure, GCP, Docker, Kubernetes, Git, CI/CD, Jenkins, Linux, Terraform, Ansible...'),
    ('AI & Data Science',     'Machine Learning, Deep Learning, NLP, TensorFlow, PyTorch, scikit-learn, Pandas, NumPy...'),
    ('Mobile',                'Android, iOS, React Native, Flutter, Xamarin, Ionic'),
    ('Tools & Platforms',     'Jira, Figma, Postman, Swagger, VS Code, Kafka, RabbitMQ, Jest, pytest...'),
    ('Soft Skills',           'Communication, Teamwork, Leadership, Agile, Scrum, Project Management...'),
], header=('Category', 'Skills Included'))
spacer()

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 4. PROJECT STRUCTURE / FILE DIAGRAM
# ═════════════════════════════════════════════════════════════════════════════
heading1('4.  Project File Structure')

body('The project is organized into the following files and folders:')

info_box([
    'resume_analyzer/',
    '├── app.py                  ← Flask web server (entry point)',
    '├── analyzer.py             ← NLP engine: scoring, skill detection, ATS check',
    '├── extractor.py            ← Resume quality parser: contact, verbs, fixes',
    '├── report_generator.py     ← PDF report builder (ReportLab)',
    '├── requirements.txt        ← Python package dependencies',
    '├── create_documentation.py ← This documentation generator',
    '│',
    '├── templates/',
    '│   └── index.html          ← Main web page (single-page application)',
    '│',
    '├── static/',
    '│   ├── css/',
    '│   │   └── style.css       ← All styles (dark theme, components)',
    '│   └── js/',
    '│       └── main.js         ← All browser JavaScript',
    '│',
    '├── uploads/                ← Uploaded resume files are saved here',
    '└── test_data/              ← 4 fake CVs + 4 JDs for testing',
], bg_hex='F1F5F9', border_hex='94A3B8')

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 5. FILE-BY-FILE BREAKDOWN
# ═════════════════════════════════════════════════════════════════════════════
heading1('5.  File-by-File Breakdown')

# ── app.py ────────────────────────────────────────────────────────────────────
heading2('5.1  app.py  —  Flask Web Server (Entry Point)', color=DARK_BLUE)
body(
    'This is the main file that starts the web server and handles all HTTP requests. '
    'When you run python app.py, Flask starts a local web server at http://127.0.0.1:5000.'
)

heading3('Routes (URL Endpoints)')
two_col_table([
    ('GET  /',
     'Serves the main HTML page (index.html) to the browser when someone visits the site.'),
    ('POST  /analyze',
     'Receives the resume (text or file) and job description from the browser form. '
     'Reads the file if uploaded, extracts text from PDF using PyPDF2, validates the inputs, '
     'calls analyze_resume() from analyzer.py, and returns the results as JSON.'),
    ('POST  /download-report',
     'Receives the full analysis result as JSON, calls generate_pdf() from report_generator.py, '
     'and returns the PDF file bytes as a downloadable attachment.'),
], header=('Route', 'What it Does'))
spacer()

heading3('Key Functions in app.py')
bullet('_save_upload(file_bytes, original_name)  —  saves uploaded files to the uploads/ folder with a timestamp prefix so files are never overwritten')

# ── analyzer.py ───────────────────────────────────────────────────────────────
heading2('5.2  analyzer.py  —  NLP Analysis Engine', color=DARK_BLUE)
body(
    'This is the brain of the project. It takes the resume text and job description '
    'and returns a comprehensive analysis dictionary with all scores and findings.'
)

heading3('Functions in analyzer.py')
two_col_table([
    ('clean_text(text)',
     'Converts text to lowercase and removes special characters except + and #. '
     'Normalizes whitespace. Used before TF-IDF processing.'),
    ('extract_keywords(text)',
     'Tokenizes text into individual words using NLTK, removes common English stop words '
     '("the", "is", "and" etc.), and returns a set of meaningful keywords.'),
    ('detect_skills(text, skill_list)',
     'Searches for each skill from the skill dictionary in the text using regex word-boundary '
     'matching. Returns a list of all skills found.'),
    ('detect_skills_by_category(text)',
     'Same as detect_skills() but organizes results by the 8 skill categories.'),
    ('compute_similarity(text1, text2)',
     'Uses TF-IDF vectorization and cosine similarity to compute a 0.0–1.0 score for how '
     'similar two text documents are.'),
    ('compute_composite_score(resume, jd)',
     'Combines TF-IDF similarity (55%) and skill overlap ratio (45%) into the final composite '
     'match score. Returns a tuple: (composite, tfidf, skill_ratio).'),
    ('get_missing_keywords(resume, jd)',
     'Finds keywords present in the job description but missing from the resume. Returns the '
     'top 15 missing keywords sorted by word length.'),
    ('check_ats_compatibility(resume)',
     'Checks 6 ATS criteria: word count, email presence, phone presence, required section '
     'headers (Experience, Education, Skills), and date presence. Deducts points for each '
     'missing item and returns a score out of 100 with a list of issues.'),
    ('generate_recommendations(score, ...)',
     'Generates 4–6 plain-English recommendations based on the score, missing skills, '
     'missing keywords, and word count.'),
    ('score_label(score)',
     'Converts a 0.0–1.0 score to a label (Excellent/Good/Moderate/Low Match) and color name.'),
    ('analyze_resume(resume, jd)',
     'The master function. Calls all the above functions and also calls parse_resume() from '
     'extractor.py to get deep quality analysis. Returns one large dictionary with all results.'),
], header=('Function', 'What it Does'))
spacer()

# ── extractor.py ──────────────────────────────────────────────────────────────
heading2('5.3  extractor.py  —  Resume Quality Parser', color=DARK_BLUE)
body(
    'This file handles deeper, structured analysis of the resume — things that go beyond '
    'just matching text. It extracts structured information and generates specific, '
    'copy-paste-ready instructions for improving the resume.'
)

heading3('Functions in extractor.py')
two_col_table([
    ('extract_contact_info(text)',
     'Uses regex to find and return email, phone number, LinkedIn URL, and GitHub URL '
     'from the resume text.'),
    ('detect_education_level(text)',
     'Detects the highest education level in the resume: PhD, Masters, Bachelors, '
     'Associate, High School, or "not detected".'),
    ('extract_experience_years(text)',
     'Finds date ranges like "2020 – 2023" or "2019 – Present" and calculates total '
     'years of work experience. Returns total years, number of date ranges, and a boolean.'),
    ('check_quantification(text)',
     'Searches for quantified achievements: percentages (40%), dollar amounts ($500K), '
     'and scale numbers (50,000+ users). Returns count and examples.'),
    ('check_action_verbs(text)',
     'Checks if the resume uses strong action verbs (Developed, Led, Optimized, Built) '
     'versus weak phrases (was responsible for, worked on, helped with).'),
    ('detect_sections(text)',
     'Checks whether the resume contains each of 7 standard sections using regex patterns: '
     'Summary, Experience, Education, Skills, Projects, Certifications, Achievements.'),
    ('calculate_quality_score(contact, experience, ...)',
     'Assigns a score out of 100 based on: contact info completeness (–25 pts max), '
     'section presence (–45 pts max), dates (–10 pts), quantification (–10 pts), '
     'action verbs (–5 pts). Returns score and a list of issues with severity levels.'),
    ('generate_exact_fixes(contact, sections, ...)',
     'The most important function in this file. Generates a list of specific, numbered '
     'instructions telling the user exactly what to change. Each fix has: priority '
     '(high/medium/low), section name, and the exact instruction text with examples.'),
    ('parse_resume(text, missing_skills, ...)',
     'Master function that calls all the above and returns one dictionary with all '
     'quality analysis results.'),
], header=('Function', 'What it Does'))
spacer()

# ── report_generator.py ───────────────────────────────────────────────────────
heading2('5.4  report_generator.py  —  PDF Report Builder', color=DARK_BLUE)
body(
    'Generates a professional multi-page PDF report using the ReportLab library. '
    'The report includes charts, colored boxes, progress bars, and tables — all built '
    'programmatically (no templates — every element is drawn in Python code).'
)

heading3('PDF Report Structure  (3 pages / sections)')
two_col_table([
    ('Title Bar',          'Purple banner with project name and generation timestamp'),
    ('Match Score Section','Ring gauge chart showing the overall score percentage, two horizontal bars for TF-IDF and Skill Match, colored according to score level (green/blue/yellow/red)'),
    ('Stats Row',          '5-column row: Skills Matched, Skills Missing, ATS Score, Resume Quality, Word Count — each with its own background color'),
    ('Skills Analysis',    'Side-by-side tables: green box for matched skills, red box for missing skills, blue tags for missing keywords, gray tags for detected sections'),
    ('Quality & Contact',  '3-column panel: purple box with resume quality bar + issue list, blue box with contact field checks, teal box with writing quality checks'),
    ('Action Plan',        'Prioritized list of exact fixes — HIGH (red), MEDIUM (orange), LOW (gray) — each with section name and instruction text'),
    ('ATS Check',          'Orange progress bar + list of ATS issues or a pass message'),
    ('Recommendations',    'Alternating-row numbered list of improvement recommendations'),
    ('Footer Bar',         'Purple banner with project name and page numbers'),
], header=('Section', 'Content'))
spacer()

heading3('Key Drawing Functions')
two_col_table([
    ('ring_chart(score, color, size)',
     'Draws a circular progress ring using 72 short line segments arranged in a circle. '
     'The filled portion is colored, unfilled is gray. Score % text is centered.'),
    ('hbar(pct, color, width, height)',
     'Draws a horizontal progress bar: gray background rectangle with a colored filled '
     'rectangle on top, proportional to the percentage. Rounded corners.'),
    ('tag_grid(items, bg, fg, cols)',
     'Creates a table of colored pill/tag buttons, auto-wrapping into rows of N columns.'),
    ('stats_row(stats)',
     'Builds a 5-column table row where each cell has its own background color, '
     'large number on top, small label below.'),
    ('fix_items(fixes)',
     'Renders each fix as a bordered box with a colored priority label on the left '
     'and the section + instruction text on the right.'),
    ('generate_pdf(data)',
     'Master function. Takes the full analysis dictionary, builds all flowables (elements), '
     'calls doc.build() to render to a BytesIO buffer, and returns raw PDF bytes.'),
], header=('Function', 'What it Does'))

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 6. FRONTEND FILES
# ═════════════════════════════════════════════════════════════════════════════
heading1('6.  Frontend Files')

heading2('6.1  templates/index.html  —  Main Web Page', color=DARK_BLUE)
body(
    'A single HTML file that contains the entire user interface. It is served by Flask '
    'and runs in the browser. The page is organized into these sections:'
)
two_col_table([
    ('Header',           'Site logo ("◈ ResumeAI") and project badge'),
    ('Hero Section',     'Title, description, and 6 feature badges listing what the app does'),
    ('Resume Card',      'Two tabs: "Paste Text" (textarea with live word count) and "Upload File" (drag-and-drop zone for PDF/TXT)'),
    ('Job Description',  'Large textarea for pasting the full job posting'),
    ('Analyze Button',   'Triggers the analysis. Shows a spinning icon while processing. Ctrl+Enter shortcut.'),
    ('Score Row',        'Canvas gauge chart + score breakdown bars + 4 stat boxes'),
    ('Quality Row',      '3 cards side by side: Resume Quality, Writing Quality, Contact Info'),
    ('Skills Grid',      '4 cards: Matched Skills, Missing Skills, Missing Keywords, Sections Found'),
    ('Exact Fixes Card', 'Prioritized list of specific changes needed with a fixes count badge'),
    ('ATS Card',         'ATS compatibility score bar + issues list'),
    ('Recommendations',  'Bulleted list of improvement suggestions'),
    ('Download Button',  'Downloads the PDF report from the server'),
], header=('Section', 'What it Shows'))
spacer()

heading2('6.2  static/js/main.js  —  Browser JavaScript', color=DARK_BLUE)
body(
    'Handles all browser-side logic. Key functions:'
)
two_col_table([
    ('runAnalysis()',         'Reads the form inputs, sends them to POST /analyze using the Fetch API, and calls renderResults() on success'),
    ('renderResults(data)',   'Takes the JSON response and calls all the individual render functions to update the UI'),
    ('renderQualityCard()',   'Updates the quality score bar and issue list with severity-colored icons'),
    ('renderWritingCard()',   'Shows 4 check rows for action verbs, quantification, dates, experience depth'),
    ('renderContactCard()',   'Shows 4 check rows for email, phone, LinkedIn, GitHub with detected values'),
    ('renderFixesCard()',     'Renders prioritized fix boxes, sorted HIGH → MEDIUM → LOW'),
    ('renderAtsCard()',       'Renders the ATS score bar and issues'),
    ('drawGauge(score, color)','Draws the semi-circular score gauge using the HTML5 Canvas API'),
    ('animateCounter(el, target)', 'Smoothly counts up a number from 0 to the target value over ~1 second'),
    ('animateBar(id, pct)',   'Smoothly expands a progress bar from 0% to the target percentage using CSS transitions'),
    ('downloadReport()',      'Sends the analysis result to POST /download-report and downloads the returned PDF blob'),
    ('handleDrop(e)',         'Drag-and-drop file handler — reads the dropped file and adds it to the file input'),
    ('updateWordCount()',     'Live word count badge that changes color: neutral / too short / good / too long'),
    ('resetForm()',           'Clears all inputs and hides the results section for a fresh analysis'),
], header=('Function', 'What it Does'))
spacer()

heading2('6.3  static/css/style.css  —  Styling', color=DARK_BLUE)
body(
    'All visual styles in a single CSS file. Key design decisions:'
)
bullet('Dark theme with CSS custom properties (variables) for the entire color system')
bullet('Responsive grid layouts using CSS Grid and Flexbox')
bullet('Smooth animated transitions for progress bars (CSS transition: width 0.8s ease)')
bullet('Color-coded components: green = good/matched, red = bad/missing, orange = ATS, purple = quality, teal = writing')
bullet('Card-based design with subtle box shadows and rounded corners')

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 7. DATA FLOW
# ═════════════════════════════════════════════════════════════════════════════
heading1('7.  Data Flow  (How the App Works, Step by Step)')

info_box([
    'STEP 1:  User opens http://127.0.0.1:5000 in browser',
    '         Flask serves index.html',
    '',
    'STEP 2:  User uploads/pastes resume + pastes job description',
    '         Clicks "Analyze Resume" button',
    '',
    'STEP 3:  main.js sends FormData via POST /analyze (Fetch API)',
    '         Fields: resume_text OR resume_file, job_description',
    '',
    'STEP 4:  app.py receives the request',
    '         If PDF: PyPDF2 extracts text from the file',
    '         File is saved to uploads/ folder with timestamp',
    '         Calls analyze_resume(resume_text, job_description)',
    '',
    'STEP 5:  analyzer.py runs the analysis:',
    '         a) clean_text() normalizes both texts',
    '         b) TF-IDF vectorizer converts texts to number vectors',
    '         c) Cosine similarity computes text similarity score',
    '         d) detect_skills() finds skills in both documents',
    '         e) Composite score = 0.55×TF-IDF + 0.45×skill_ratio',
    '         f) get_missing_keywords() finds JD words not in resume',
    '         g) check_ats_compatibility() scores ATS readiness',
    '         h) generate_recommendations() creates improvement tips',
    '         i) parse_resume() (extractor.py) runs deep quality analysis',
    '',
    'STEP 6:  app.py returns a JSON response with all scores and findings',
    '',
    'STEP 7:  main.js receives JSON, calls renderResults(data)',
    '         All UI components are updated: gauge, bars, tags, cards, fixes',
    '         window._lastResult stores the data for later download',
    '',
    'STEP 8:  User clicks "Download Full Report"',
    '         main.js sends POST /download-report with full JSON data',
    '         report_generator.py builds the PDF (ReportLab)',
    '         Browser downloads resume_analysis_report.pdf',
], bg_hex='F0FDF4', border_hex='16A34A')

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 8. FEATURES LIST
# ═════════════════════════════════════════════════════════════════════════════
heading1('8.  Complete Features List')

heading2('8.1  Scoring Features')
two_col_table([
    ('Composite Match Score',  '0–100% overall score combining text similarity and skill overlap'),
    ('TF-IDF Text Similarity', 'Measures how similar the vocabulary and phrases are between resume and JD'),
    ('Skill Overlap Score',    'Direct comparison of technical skills found in resume vs. required in JD'),
    ('Score Label',            'Excellent Match / Good Match / Moderate Match / Low Match with color coding'),
    ('Score Gauge Chart',      'Semi-circular animated chart on the results page'),
], header=('Feature', 'Description'))
spacer()

heading2('8.2  Skills Analysis Features')
two_col_table([
    ('Matched Skills',      'Lists all skills the resume has that the JD also requires'),
    ('Missing Skills',      'Lists skills the JD requires that are not in the resume'),
    ('Missing Keywords',    'Words from the JD not present in the resume (not just skill names)'),
    ('Skill Count Stats',   'Shows total matched and missing skill counts'),
    ('Skills by Category',  'Internally organizes skills into 8 categories for detailed comparison'),
], header=('Feature', 'Description'))
spacer()

heading2('8.3  Resume Quality Features')
two_col_table([
    ('Quality Score (0–100)',  'Points-based score covering contact, sections, writing, and dates'),
    ('Contact Info Check',     'Detects and verifies: email, phone, LinkedIn URL, GitHub URL'),
    ('Section Detection',      'Checks for 7 standard resume sections: Summary, Experience, Education, Skills, Projects, Certifications, Achievements'),
    ('Employment Dates',       'Finds date ranges and calculates total years of experience'),
    ('Action Verb Check',      'Detects strong action verbs vs. weak passive phrases'),
    ('Quantification Check',   'Finds percentages, dollar amounts, and team sizes as measurable achievements'),
    ('Education Level',        'Detects PhD, Masters, Bachelors, Associate, or High School level'),
], header=('Feature', 'Description'))
spacer()

heading2('8.4  ATS Compatibility Features')
two_col_table([
    ('ATS Score (0–100)',     'Points deducted for each ATS issue found'),
    ('Word Count Check',      'Warns if resume is too short (<200 words) or too long (>900 words)'),
    ('Email Check',           'Verifies email address is present'),
    ('Phone Check',           'Verifies phone number is present'),
    ('Section Header Check',  'Ensures Experience, Education, Skills headers exist (ATS requires these)'),
    ('Date Check',            'Ensures employment years are present'),
], header=('Feature', 'Description'))
spacer()

heading2('8.5  Exact Fixes Feature')
body(
    'The most unique feature. Instead of generic advice, the app generates copy-paste-ready '
    'instructions sorted by priority. Examples of exact fixes:'
)
bullet('HIGH: Add these 5 skills that the job requires but are missing: Docker, Kubernetes, AWS, CI/CD, Terraform')
bullet('HIGH: Add start and end years to every job. Example: "Software Engineer — Company Name  (2021 – Present)"')
bullet('MEDIUM: Add numbers to at least 3 bullet points. Examples: "Developed REST API serving 50,000+ daily requests"')
bullet('MEDIUM: Replace weak phrases "was responsible for" with strong action verbs: "Designed", "Built", "Optimized"')
bullet('LOW: Add a Projects section with 2–3 relevant personal or academic projects')

doc.add_page_break()

heading2('8.6  File Upload Features')
two_col_table([
    ('PDF Upload',       'Drag-and-drop or click to upload PDF. PyPDF2 extracts all text from all pages.'),
    ('TXT Upload',       'Plain text .txt files supported'),
    ('Paste Text',       'Two-tab interface: paste text directly or upload a file'),
    ('Word Count Badge', 'Live word count while typing. Color changes: too short (red), ideal (green), too long (orange)'),
    ('File Save',        'Every uploaded file is saved to the uploads/ folder with a timestamp for record-keeping'),
    ('5 MB Limit',       'Flask rejects files larger than 5 MB'),
], header=('Feature', 'Description'))
spacer()

heading2('8.7  PDF Report Features')
two_col_table([
    ('Professional Layout',   '3-section PDF with purple title bar, colored sections, and page footer'),
    ('Ring Gauge Chart',      'Visual score chart using 72 line segments drawn in a circle'),
    ('Progress Bars',         'Colored horizontal bars for TF-IDF, Skill Match, ATS, Quality scores'),
    ('Stats Row',             '5-column color-coded stats table'),
    ('Skill Tag Grids',       'Colored pill buttons for matched/missing skills and keywords'),
    ('Quality Panel',         '3-column panel for quality, contact, and writing checks'),
    ('Color-coded Fixes',     'HIGH=red, MEDIUM=orange, LOW=gray fix boxes'),
    ('ATS Section',           'Orange-themed ATS score bar and issues'),
    ('Recommendations',       'Alternating-color numbered list'),
    ('Page Numbers',          'Footer with page numbers on every page'),
], header=('Feature', 'Description'))

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 9. INSTALLATION AND SETUP
# ═════════════════════════════════════════════════════════════════════════════
heading1('9.  Installation and Setup Guide')

heading2('Step 1 — Prerequisites')
bullet('Python 3.8 or higher must be installed')
bullet('pip (Python package installer) must be available')
bullet('A web browser (Chrome, Firefox, Edge)')

heading2('Step 2 — Install Required Packages')
body('Open a terminal/command prompt in the project folder and run:')
code_block('pip install --prefer-binary -r requirements.txt')
body('This installs: Flask, PyPDF2, NLTK, scikit-learn, ReportLab, fpdf2')

heading2('Step 3 — NLTK Data Download')
body('The first time you run the app, it will automatically download NLTK language data (punkt, stopwords). This requires an internet connection only once.')

heading2('Step 4 — Start the Application')
code_block('python app.py')
body('You should see:')
code_block(' * Running on http://127.0.0.1:5000')

heading2('Step 5 — Open in Browser')
body('Open your browser and go to:  http://127.0.0.1:5000')

heading2('Step 6 — Using the App')
for s in [
    '1. Paste your resume text OR upload a PDF/TXT file using the left card',
    '2. Paste the full job description in the right card',
    '3. Click "Analyze Resume" (or press Ctrl + Enter)',
    '4. Wait 2–5 seconds for the analysis to complete',
    '5. Review all results on screen',
    '6. Click "Download Full Report" to get the PDF',
    '7. Click "Analyze Another Resume" to start over',
]:
    bullet(s)

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 10. REQUIREMENTS.TXT
# ═════════════════════════════════════════════════════════════════════════════
heading1('10.  Python Dependencies  (requirements.txt)')

two_col_table([
    ('flask==3.0.3',          'Web framework — handles HTTP, routing, and template rendering'),
    ('PyPDF2==3.0.1',         'PDF text extraction — reads uploaded PDF resume files'),
    ('nltk==3.8.1',           'Natural Language Toolkit — tokenization and stop word removal'),
    ('scikit-learn>=1.6.0',   'Machine learning — TF-IDF vectorizer and cosine similarity'),
    ('reportlab>=4.0.0',      'Professional PDF generation — builds the downloadable report'),
    ('fpdf2>=2.7.0',          'Simple PDF library — used only to generate test resume PDFs'),
    ('python-docx',           'Word document library — used to generate this documentation file'),
], header=('Package', 'Purpose'))

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 11. LIMITATIONS & FUTURE IMPROVEMENTS
# ═════════════════════════════════════════════════════════════════════════════
heading1('11.  Known Limitations')

two_col_table([
    ('English only',         'The NLP processing works best with English text. Other languages are not supported.'),
    ('No AI model',          'Uses statistical NLP (TF-IDF) not a deep learning model. Context understanding is limited.'),
    ('Skill list is manual', 'The 150+ skill dictionary was manually curated. New or niche skills may not be detected.'),
    ('PDF extraction',       'Some PDFs with images, tables, or complex formatting may not extract perfectly with PyPDF2.'),
    ('Local only',           'The app runs on localhost. It is not deployed to a public server.'),
    ('No user accounts',     'There is no login system. Results are not saved between sessions.'),
], header=('Limitation', 'Details'))

heading1('12.  Possible Future Improvements')

two_col_table([
    ('Interview Question Predictor', 'Extract key skills from JD and auto-generate likely interview questions'),
    ('Cover Letter Generator',       'Auto-generate a tailored cover letter using the resume + JD'),
    ('Resume Score History',         'Save each analysis to a database to track improvement over time'),
    ('BERT Semantic Matching',       'Replace TF-IDF with a transformer model for deeper semantic understanding'),
    ('Grammar Checker',              'Integrate language_tool_python to flag grammar and spelling errors'),
    ('Multi-Resume Comparison',      'Upload multiple resumes against one JD and rank them side by side'),
    ('Salary Estimator',             'Map detected skills + experience to estimated salary ranges'),
    ('LinkedIn Profile Checker',     'Compare resume against a LinkedIn profile for consistency'),
], header=('Module', 'Description'))

doc.add_page_break()


# ═════════════════════════════════════════════════════════════════════════════
# 12. TEAM
# ═════════════════════════════════════════════════════════════════════════════
heading1('13.  Project Information')

two_col_table([
    ('Project Title',     'AI Resume Analyzer'),
    ('Project Type',      'Semester 4 Mini Project'),
    ('Department',        'Department of Computer Science'),
    ('Institution',       'Government Graduate College (GGC) Jhang'),
    ('Academic Year',     '2025 – 2026'),
    ('Languages Used',    'Python 3, HTML5, CSS3, JavaScript (ES6+)'),
    ('Tools Used',        'VS Code, Flask Dev Server, pip, Git'),
    ('Python Libraries',  'Flask, NLTK, scikit-learn, PyPDF2, ReportLab, fpdf2, python-docx, re, io, math, datetime'),
], header=('Field', 'Details'))

spacer(20)

# Final note
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('— End of Documentation —')
r.font.size = Pt(11)
r.font.italic = True
r.font.color.rgb = RGBColor(0x9c, 0xa3, 0xaf)


# ─── Save ─────────────────────────────────────────────────────────────────────
output_path = 'AI_Resume_Analyzer_Documentation.docx'
doc.save(output_path)
print(f'Documentation saved: {output_path}')
