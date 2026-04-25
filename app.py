from flask import Flask, render_template, request, jsonify
from analyzer import analyze_resume
import os

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max upload

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    job_description = request.form.get('job_description', '').strip()
    resume_text_input = request.form.get('resume_text', '').strip()
    resume_file = request.files.get('resume_file')

    if not job_description:
        return jsonify({'error': 'Please provide a job description.'}), 400

    # Get resume text — from file or text input
    resume_text = ''

    if resume_file and resume_file.filename.endswith('.pdf'):
        import PyPDF2, io
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(resume_file.read()))
            for page in reader.pages:
                resume_text += page.extract_text() or ''
        except Exception:
            return jsonify({'error': 'Could not read PDF. Try pasting resume text instead.'}), 400

    elif resume_text_input:
        resume_text = resume_text_input

    else:
        return jsonify({'error': 'Please upload a PDF or paste your resume text.'}), 400

    if len(resume_text.strip()) < 50:
        return jsonify({'error': 'Resume content is too short to analyze.'}), 400

    result = analyze_resume(resume_text, job_description)
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True)
