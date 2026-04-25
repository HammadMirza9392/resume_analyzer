/* ── TAB SWITCHING ───────────────────────────────────────── */
function switchTab(tab) {
  document.getElementById('tab-paste').classList.toggle('active', tab === 'paste');
  document.getElementById('tab-upload').classList.toggle('active', tab === 'upload');
  document.getElementById('pane-paste').classList.toggle('active', tab === 'paste');
  document.getElementById('pane-upload').classList.toggle('active', tab === 'upload');
}

/* ── FILE SELECT ─────────────────────────────────────────── */
function handleFileSelect(input) {
  const file = input.files[0];
  if (!file) return;
  const display = document.getElementById('file-name-display');
  display.textContent = '✓  ' + file.name + '  (' + (file.size / 1024).toFixed(0) + ' KB)';
  display.style.display = 'block';
}

/* ── RUN ANALYSIS ────────────────────────────────────────── */
async function runAnalysis() {
  const resumeText = document.getElementById('resume_text').value.trim();
  const jobDescription = document.getElementById('job_description').value.trim();
  const resumeFile = document.getElementById('resume_file').files[0];
  const errorBox = document.getElementById('error-box');
  const btn = document.getElementById('analyze-btn');

  errorBox.style.display = 'none';
  document.getElementById('results-section').style.display = 'none';

  // Client-side validation
  if (!jobDescription) {
    showError('Please paste a job description.');
    return;
  }
  const isUploadTab = document.getElementById('pane-upload').classList.contains('active');
  if (isUploadTab && !resumeFile && !resumeText) {
    showError('Please upload a PDF file.');
    return;
  }
  if (!isUploadTab && !resumeText) {
    showError('Please paste your resume text.');
    return;
  }

  // Loading state
  btn.disabled = true;
  document.getElementById('btn-text').textContent = 'Analyzing...';
  document.getElementById('btn-spinner').style.display = 'inline-block';

  // Build FormData
  const formData = new FormData();
  formData.append('job_description', jobDescription);
  if (isUploadTab && resumeFile) {
    formData.append('resume_file', resumeFile);
  } else {
    formData.append('resume_text', resumeText);
  }

  try {
    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();

    if (!res.ok || data.error) {
      showError(data.error || 'Something went wrong. Please try again.');
      return;
    }
    renderResults(data);
  } catch (err) {
    showError('Network error. Make sure the server is running.');
  } finally {
    btn.disabled = false;
    document.getElementById('btn-text').textContent = 'Analyze Resume';
    document.getElementById('btn-spinner').style.display = 'none';
  }
}

/* ── RENDER RESULTS ──────────────────────────────────────── */
function renderResults(data) {
  const section = document.getElementById('results-section');

  // Score
  document.getElementById('score-value').textContent = data.score + '%';
  document.getElementById('score-label').textContent = data.label;

  // Color the label
  const labelEl = document.getElementById('score-label');
  const colorMap = { green: '#22c55e', blue: '#3b82f6', yellow: '#f59e0b', red: '#ef4444' };
  labelEl.style.color = colorMap[data.color] || '#8b90a8';

  // Draw gauge
  drawGauge(data.score, data.color);

  // Stats
  document.getElementById('stat-matched').textContent = data.matched_skills.length;
  document.getElementById('stat-missing').textContent = data.missing_skills.length;
  document.getElementById('stat-sections').textContent = data.sections_found.length;
  document.getElementById('stat-recs').textContent = data.recommendations.length;

  // Tag lists
  renderTags('matched-skills-list', data.matched_skills, 'tag-green', 'No matched skills found.');
  renderTags('missing-skills-list', data.missing_skills, 'tag-red', 'No missing skills detected.');
  renderTags('missing-keywords-list', data.missing_keywords, 'tag-blue', 'No missing keywords.');
  renderTags('sections-list', data.sections_found, 'tag-gray', 'No standard sections detected.');

  // Recommendations
  const recsList = document.getElementById('recs-list');
  recsList.innerHTML = '';
  data.recommendations.forEach(rec => {
    const li = document.createElement('li');
    li.textContent = rec;
    recsList.appendChild(li);
  });

  // Show and scroll
  section.style.display = 'block';
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ── GAUGE CHART ─────────────────────────────────────────── */
function drawGauge(score, color) {
  const canvas = document.getElementById('scoreGauge');
  const ctx = canvas.getContext('2d');
  const cx = canvas.width / 2;
  const cy = canvas.height / 2 + 10;
  const r = 72;
  const startAngle = Math.PI;
  const endAngle = 2 * Math.PI;
  const scoreAngle = startAngle + (score / 100) * Math.PI;

  const colorMap = {
    green:  '#22c55e',
    blue:   '#3b82f6',
    yellow: '#f59e0b',
    red:    '#ef4444'
  };
  const fillColor = colorMap[color] || '#6c63ff';

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Background arc
  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, endAngle);
  ctx.lineWidth = 14;
  ctx.strokeStyle = '#1a1d28';
  ctx.lineCap = 'round';
  ctx.stroke();

  // Score arc
  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, scoreAngle);
  ctx.lineWidth = 14;
  ctx.strokeStyle = fillColor;
  ctx.lineCap = 'round';
  ctx.stroke();
}

/* ── HELPERS ─────────────────────────────────────────────── */
function renderTags(containerId, items, tagClass, emptyMsg) {
  const container = document.getElementById(containerId);
  container.innerHTML = '';
  if (!items || items.length === 0) {
    container.innerHTML = `<span class="empty-msg">${emptyMsg}</span>`;
    return;
  }
  items.forEach(item => {
    const tag = document.createElement('span');
    tag.className = `tag ${tagClass}`;
    tag.textContent = item;
    container.appendChild(tag);
  });
}

function showError(msg) {
  const box = document.getElementById('error-box');
  box.textContent = msg;
  box.style.display = 'block';
  box.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function resetForm() {
  document.getElementById('results-section').style.display = 'none';
  document.getElementById('error-box').style.display = 'none';
  document.getElementById('resume_text').value = '';
  document.getElementById('job_description').value = '';
  document.getElementById('resume_file').value = '';
  document.getElementById('file-name-display').style.display = 'none';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ── ENTER KEY SHORTCUT ──────────────────────────────────── */
document.addEventListener('keydown', (e) => {
  if (e.ctrlKey && e.key === 'Enter') runAnalysis();
});
