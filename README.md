# AI Resume Analyzer
### Semester 4 Mini Project — CS Dept, GGC Jhang

A web-based application that analyzes resumes against job descriptions using NLP.
**No paid API required** — runs 100% locally on your machine.

---

## 🗂️ Project Structure

```
resume_analyzer/
├── app.py              ← Flask web server (main entry point)
├── analyzer.py         ← NLP engine (TF-IDF, skill detection, scoring)
├── requirements.txt    ← Python dependencies
├── templates/
│   └── index.html      ← Frontend HTML page
├── static/
│   ├── css/style.css   ← Styling
│   └── js/main.js      ← Frontend JavaScript
└── uploads/            ← Temp folder (auto-created)
```

---

## ⚙️ Setup & Installation

### Step 1 — Install Python
Download Python 3.10+ from https://python.org
During install, check ✅ "Add Python to PATH"

### Step 2 — Open Terminal / CMD in project folder
```
cd path/to/resume_analyzer
```

### Step 3 — Install dependencies
```
pip install -r requirements.txt
```

### Step 4 — Run the app
```
python app.py
```

### Step 5 — Open in browser
```
http://127.0.0.1:5000
```

---

## 🤖 About the AI — No API Key Needed!

This project uses **local NLP** — no paid API or internet required:

| Library        | What it does                              |
|----------------|-------------------------------------------|
| NLTK           | Tokenization, stopword removal            |
| Scikit-learn   | TF-IDF vectorization + cosine similarity  |
| PyPDF2         | Extract text from PDF resumes             |
| Flask          | Web server                                |

NLTK data downloads automatically on first run (~5 seconds).

---

## 🧪 How to Test

1. Open http://127.0.0.1:5000
2. Paste a sample resume (or use the example below)
3. Paste a job description
4. Click "Analyze Resume"

**Sample Resume Text:**
```
John Doe | Python Developer
Skills: Python, Flask, MySQL, Git, HTML, CSS, JavaScript
Education: BS Computer Science, GGC Jhang (2024)
Projects: Built REST API using Flask and MySQL. Developed student attendance system.
Experience: 1 year internship in web development using Django and PostgreSQL.
```

**Sample Job Description:**
```
We are looking for a Python Developer with experience in Flask, REST APIs, MySQL,
and Git. Knowledge of HTML/CSS/JavaScript is required. Must have strong
communication skills and ability to work in an agile team.
```

---

## 📊 Features

- ✅ Resume text input OR PDF upload
- ✅ TF-IDF cosine similarity score (0–100%)
- ✅ Matched skills detection
- ✅ Missing skills detection
- ✅ Missing keyword analysis
- ✅ Resume section detection
- ✅ 6 actionable improvement recommendations
- ✅ Visual gauge chart
- ✅ Fully responsive UI

---

## 🛠️ Tech Stack

- **Backend**: Python 3, Flask
- **NLP**: NLTK, Scikit-learn
- **PDF Parsing**: PyPDF2
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Fonts**: Syne + DM Sans (Google Fonts)

---

## 👨‍💻 Developer Info

**Project**: AI Resume Analyzer  
**Course**: Mini Project — Semester 4  
**Department**: Computer Science  
**College**: Government Graduate College, Jhang  
**Instructor**: Prof. Khuram Chattha
