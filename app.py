from flask import Flask, render_template, request, jsonify, make_response
from analyzer import analyze_resume
from report_generator import generate_pdf
import os
import traceback
from datetime import datetime

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def _save_upload(file_bytes: bytes, original_name: str) -> str:
    """Save uploaded file to disk and return the saved path."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    safe_name = f"{timestamp}_{original_name}"
    path = os.path.join(UPLOAD_FOLDER, safe_name)
    with open(path, 'wb') as f:
        f.write(file_bytes)
    return path


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    job_description    = request.form.get('job_description', '').strip()
    resume_text_input  = request.form.get('resume_text', '').strip()
    resume_file        = request.files.get('resume_file')

    if not job_description:
        return jsonify({'error': 'Please provide a job description.'}), 400

    if len(job_description.split()) < 20:
        return jsonify({'error': 'Job description is too short — paste the full job posting (at least 20 words).'}), 400

    resume_text = ''

    if resume_file and resume_file.filename:
        ext = os.path.splitext(resume_file.filename)[1].lower()
        file_bytes = resume_file.read()

        if ext == '.pdf':
            import PyPDF2, io
            # Save file to disk
            _save_upload(file_bytes, resume_file.filename)
            try:
                reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
                for page in reader.pages:
                    resume_text += page.extract_text() or ''
            except Exception:
                return jsonify({'error': 'Could not read the PDF. Try pasting your resume text instead.'}), 400

        elif ext == '.txt':
            # Save file to disk
            _save_upload(file_bytes, resume_file.filename)
            try:
                resume_text = file_bytes.decode('utf-8', errors='ignore')
            except Exception:
                return jsonify({'error': 'Could not read the text file.'}), 400

        else:
            return jsonify({'error': 'Only PDF and TXT files are supported.'}), 400

    elif resume_text_input:
        resume_text = resume_text_input
    else:
        return jsonify({'error': 'Please upload a PDF/TXT resume or paste your resume text.'}), 400

    if len(resume_text.strip()) < 50:
        return jsonify({'error': 'Resume content is too short to analyze (minimum 50 characters).'}), 400

    result = analyze_resume(resume_text, job_description)
    return jsonify(result)


@app.route('/download-report', methods=['POST'])
def download_report():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided.'}), 400
    try:
        pdf_bytes = generate_pdf(data)
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': f'PDF generation failed: {str(e)}'}), 500
    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=resume_analysis_report.pdf'
    return response


if __name__ == '__main__':
    app.run(debug=True)
