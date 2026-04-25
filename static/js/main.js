/* ── TAB SWITCHING ───────────────────────────────────────── */
function switchTab(tab) {
  document.getElementById('tab-paste').classList.toggle('active', tab === 'paste');
  document.getElementById('tab-upload').classList.toggle('active', tab === 'upload');
  document.getElementById('pane-paste').classList.toggle('active', tab === 'paste');
  document.getElementById('pane-upload').classList.toggle('active', tab === 'upload');
}

/* ── WORD COUNT ──────────────────────────────────────────── */
function updateWordCount(textarea) {
  const words = textarea.value.trim() ? textarea.value.trim().split(/\s+/).length : 0;
  const badge = document.getElementById('word-count-badge');
  badge.textContent = words + ' words';
  if (words === 0) {
    badge.className = 'word-count-badge neutral';
  } else if (words < 200) {
    badge.className = 'word-count-badge short';
  } else if (words <= 800) {
    badge.className = 'word-count-badge good';
  } else {
    badge.className = 'word-count-badge long';
  }
}

/* ── FILE SELECT ─────────────────────────────────────────── */
function handleFileSelect(input) {
  const file = input.files[0];
  if (!file) return;
  showFileName(file);
}

function showFileName(file) {
  const display = document.getElementById('file-name-display');
  display.textContent = '✓  ' + file.name + '  (' + (file.size / 1024).toFixed(0) + ' KB)';
  display.style.display = 'block';
}

/* ── DRAG & DROP ─────────────────────────────────────────── */
function handleDragOver(e) {
  e.preventDefault();
  e.stopPropagation();
  document.getElementById('upload-zone').classList.add('dragover');
}

function handleDragLeave(e) {
  e.preventDefault();
  e.stopPropagation();
  document.getElementById('upload-zone').classList.remove('dragover');
}

function handleDrop(e) {
  e.preventDefault();
  e.stopPropagation();
  document.getElementById('upload-zone').classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (!file) return;
  const ext = file.name.split('.').pop().toLowerCase();
  if (ext !== 'pdf' && ext !== 'txt') {
    showError('Only PDF and TXT files are supported.');
    return;
  }
  const input = document.getElementById('resume_file');
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  showFileName(file);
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

  if (!jobDescription) { showError('Please paste a job description.'); return; }

  const isUploadTab = document.getElementById('pane-upload').classList.contains('active');
  if (isUploadTab && !resumeFile) { showError('Please upload a PDF or TXT file.'); return; }
  if (!isUploadTab && !resumeText) { showError('Please paste your resume text.'); return; }

  btn.disabled = true;
  document.getElementById('btn-text').textContent = 'Analyzing...';
  document.getElementById('btn-spinner').style.display = 'inline-block';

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
  // Score value + label
  const colorMap = { green: '#22c55e', blue: '#3b82f6', yellow: '#f59e0b', red: '#ef4444' };
  const labelEl = document.getElementById('score-label');
  labelEl.textContent = data.label;
  labelEl.style.color = colorMap[data.color] || '#8b90a8';

  // Animate score counter
  animateCounter(document.getElementById('score-value'), data.score, 1200, '%');

  // Draw gauge
  drawGauge(data.score, data.color);

  // Breakdown bars
  animateBar('bar-tfidf', data.tfidf_score);
  animateBar('bar-skill', data.skill_score);
  document.getElementById('val-tfidf').textContent = data.tfidf_score + '%';
  document.getElementById('val-skill').textContent = data.skill_score + '%';

  // Stats (animated counters)
  animateCounter(document.getElementById('stat-matched'), data.matched_skills.length, 800);
  animateCounter(document.getElementById('stat-missing-count'), data.missing_skills.length, 800);
  animateCounter(document.getElementById('stat-ats'), data.ats_score, 1000);
  animateCounter(document.getElementById('stat-words'), data.word_count, 900);

  // Tag lists
  renderTags('matched-skills-list', data.matched_skills, 'tag-green', 'No matched skills found.');
  renderTags('missing-skills-list', data.missing_skills, 'tag-red', 'No missing skills detected.');
  renderTags('missing-keywords-list', data.missing_keywords, 'tag-blue', 'No missing keywords.');
  renderTags('sections-list', data.sections_found, 'tag-gray', 'No standard sections detected.');

  // ATS card
  renderAtsCard(data.ats_score, data.ats_issues);

  // Recommendations
  const recsList = document.getElementById('recs-list');
  recsList.innerHTML = '';
  data.recommendations.forEach(rec => {
    const li = document.createElement('li');
    li.textContent = rec;
    recsList.appendChild(li);
  });

  // Store data for download
  window._lastResult = data;

  // Show and scroll
  const section = document.getElementById('results-section');
  section.style.display = 'block';
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ── ATS CARD ────────────────────────────────────────────── */
function renderAtsCard(atsScore, issues) {
  document.getElementById('ats-score-badge').textContent = atsScore + ' / 100';
  animateBar('ats-bar-fill', atsScore);

  const list = document.getElementById('ats-issues-list');
  list.innerHTML = '';

  if (!issues || issues.length === 0) {
    const p = document.createElement('p');
    p.className = 'ats-all-good';
    p.textContent = 'Your resume passes all ATS compatibility checks.';
    list.appendChild(p);
  } else {
    issues.forEach(issue => {
      const div = document.createElement('div');
      div.className = 'ats-issue-item';
      div.textContent = issue;
      list.appendChild(div);
    });
  }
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

  const colorMap = { green: '#22c55e', blue: '#3b82f6', yellow: '#f59e0b', red: '#ef4444' };
  const fillColor = colorMap[color] || '#6c63ff';

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, endAngle);
  ctx.lineWidth = 14;
  ctx.strokeStyle = '#1a1d28';
  ctx.lineCap = 'round';
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r, startAngle, scoreAngle);
  ctx.lineWidth = 14;
  ctx.strokeStyle = fillColor;
  ctx.lineCap = 'round';
  ctx.stroke();
}

/* ── ANIMATIONS ──────────────────────────────────────────── */
function animateCounter(el, target, duration, suffix = '') {
  const start = 0;
  const startTime = performance.now();
  function step(now) {
    const elapsed = now - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = Math.round(start + eased * (target - start));
    el.textContent = current + suffix;
    if (progress < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function animateBar(id, pct) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.width = '0%';
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      el.style.width = Math.min(pct, 100) + '%';
    });
  });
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
  const badge = document.getElementById('word-count-badge');
  badge.textContent = '0 words';
  badge.className = 'word-count-badge neutral';
  window._lastResult = null;
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ── DOWNLOAD REPORT ─────────────────────────────────────── */
function downloadReport() {
  const data = window._lastResult;
  if (!data) return;

  const line = (char, len = 60) => char.repeat(len);
  const lines = [
    'AI RESUME ANALYZER — ANALYSIS REPORT',
    line('='),
    '',
    `Match Score       : ${data.score}%  (${data.label})`,
    `Text Similarity   : ${data.tfidf_score}%`,
    `Skill Match       : ${data.skill_score}%`,
    `ATS Score         : ${data.ats_score} / 100`,
    `Word Count        : ${data.word_count} words`,
    '',
    line('-'),
    'MATCHED SKILLS',
    line('-'),
    data.matched_skills.length > 0
      ? data.matched_skills.join(', ')
      : 'None detected',
    '',
    line('-'),
    'MISSING SKILLS',
    line('-'),
    data.missing_skills.length > 0
      ? data.missing_skills.join(', ')
      : 'None detected',
    '',
    line('-'),
    'MISSING KEYWORDS',
    line('-'),
    data.missing_keywords.length > 0
      ? data.missing_keywords.join(', ')
      : 'None detected',
    '',
    line('-'),
    'SECTIONS DETECTED',
    line('-'),
    data.sections_found.length > 0
      ? data.sections_found.join(', ')
      : 'None detected',
    '',
    line('-'),
    'ATS COMPATIBILITY ISSUES',
    line('-'),
    data.ats_issues.length > 0
      ? data.ats_issues.map(i => '• ' + i).join('\n')
      : 'All ATS checks passed.',
    '',
    line('-'),
    'IMPROVEMENT RECOMMENDATIONS',
    line('-'),
    ...data.recommendations.map((r, i) => `${i + 1}. ${r}`),
    '',
    line('='),
    'Generated by AI Resume Analyzer — GGC Jhang, CS Dept, Semester 4',
    line('='),
  ];

  const blob = new Blob([lines.join('\n')], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'resume_analysis_report.txt';
  a.click();
  URL.revokeObjectURL(url);
}

/* ── KEYBOARD SHORTCUT ───────────────────────────────────── */
document.addEventListener('keydown', (e) => {
  if (e.ctrlKey && e.key === 'Enter') runAnalysis();
});
