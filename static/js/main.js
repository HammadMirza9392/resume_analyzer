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
  if (words === 0)         badge.className = 'word-count-badge neutral';
  else if (words < 200)   badge.className = 'word-count-badge short';
  else if (words <= 800)  badge.className = 'word-count-badge good';
  else                    badge.className = 'word-count-badge long';
}

/* ── FILE SELECT ─────────────────────────────────────────── */
function handleFileSelect(input) {
  const file = input.files[0];
  if (file) showFileName(file);
}

function showFileName(file) {
  const d = document.getElementById('file-name-display');
  d.textContent = '✓  ' + file.name + '  (' + (file.size / 1024).toFixed(0) + ' KB)';
  d.style.display = 'block';
}

/* ── DRAG & DROP ─────────────────────────────────────────── */
function handleDragOver(e) {
  e.preventDefault(); e.stopPropagation();
  document.getElementById('upload-zone').classList.add('dragover');
}
function handleDragLeave(e) {
  e.preventDefault(); e.stopPropagation();
  document.getElementById('upload-zone').classList.remove('dragover');
}
function handleDrop(e) {
  e.preventDefault(); e.stopPropagation();
  document.getElementById('upload-zone').classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (!file) return;
  const ext = file.name.split('.').pop().toLowerCase();
  if (ext !== 'pdf' && ext !== 'txt') { showError('Only PDF and TXT files are supported.'); return; }
  const input = document.getElementById('resume_file');
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  showFileName(file);
}

/* ── RUN ANALYSIS ────────────────────────────────────────── */
async function runAnalysis() {
  const resumeText    = document.getElementById('resume_text').value.trim();
  const jobDesc       = document.getElementById('job_description').value.trim();
  const resumeFile    = document.getElementById('resume_file').files[0];
  const errorBox      = document.getElementById('error-box');
  const btn           = document.getElementById('analyze-btn');

  errorBox.style.display = 'none';
  document.getElementById('results-section').style.display = 'none';

  if (!jobDesc) { showError('Please paste a job description.'); return; }
  const isUpload = document.getElementById('pane-upload').classList.contains('active');
  if (isUpload && !resumeFile) { showError('Please upload a PDF or TXT file.'); return; }
  if (!isUpload && !resumeText) { showError('Please paste your resume text.'); return; }

  btn.disabled = true;
  document.getElementById('btn-text').textContent = 'Analyzing...';
  document.getElementById('btn-spinner').style.display = 'inline-block';

  const fd = new FormData();
  fd.append('job_description', jobDesc);
  if (isUpload && resumeFile) fd.append('resume_file', resumeFile);
  else fd.append('resume_text', resumeText);

  try {
    const res  = await fetch('/analyze', { method: 'POST', body: fd });
    const data = await res.json();
    if (!res.ok || data.error) { showError(data.error || 'Something went wrong.'); return; }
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
  const colorMap = { green: '#22c55e', blue: '#3b82f6', yellow: '#f59e0b', red: '#ef4444' };

  // Match score
  const labelEl = document.getElementById('score-label');
  labelEl.textContent = data.label;
  labelEl.style.color = colorMap[data.color] || '#8b90a8';
  animateCounter(document.getElementById('score-value'), data.score, 1200, '%');
  drawGauge(data.score, data.color);

  // Breakdown bars
  animateBar('bar-tfidf', data.tfidf_score);
  animateBar('bar-skill', data.skill_score);
  document.getElementById('val-tfidf').textContent = data.tfidf_score + '%';
  document.getElementById('val-skill').textContent = data.skill_score + '%';

  // Stats
  animateCounter(document.getElementById('stat-matched'),       data.matched_skills.length,  800);
  animateCounter(document.getElementById('stat-missing-count'), data.missing_skills.length,  800);
  animateCounter(document.getElementById('stat-ats'),           data.ats_score,              1000);
  animateCounter(document.getElementById('stat-words'),         data.word_count,             900);

  // Skill tags
  renderTags('matched-skills-list',  data.matched_skills,   'tag-green', 'No matched skills found.');
  renderTags('missing-skills-list',  data.missing_skills,   'tag-red',   'No missing skills detected.');
  renderTags('missing-keywords-list',data.missing_keywords, 'tag-blue',  'No missing keywords.');
  renderTags('sections-list',        data.sections_found,   'tag-gray',  'No standard sections detected.');

  // Quality row
  renderQualityCard(data.quality_score, data.quality_issues);
  renderWritingCard(data.action_verbs, data.quantification, data.experience);
  renderContactCard(data.contact);

  // Exact fixes
  renderFixesCard(data.exact_fixes);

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

  window._lastResult = data;

  const section = document.getElementById('results-section');
  section.style.display = 'block';
  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ── QUALITY CARD ────────────────────────────────────────── */
function renderQualityCard(score, issues) {
  document.getElementById('quality-score-badge').textContent = score + ' / 100';
  animateBar('quality-bar-fill', score);

  const list = document.getElementById('quality-issues-list');
  list.innerHTML = '';

  if (!issues || issues.length === 0) {
    const p = createElement('p', 'ats-all-good', 'Resume quality checks all passed.');
    list.appendChild(p);
    return;
  }
  issues.forEach(issue => {
    const row = document.createElement('div');
    row.className = `quality-issue-item ${issue.severity}`;
    const icon = severityIcon(issue.severity);
    row.innerHTML = `<span class="quality-issue-icon">${icon}</span><span>${issue.text}</span>`;
    list.appendChild(row);
  });
}

/* ── WRITING QUALITY CARD ────────────────────────────────── */
function renderWritingCard(actionVerbs, quantification, experience) {
  const container = document.getElementById('writing-checks');
  container.innerHTML = '';

  const checks = [
    {
      label: 'Action Verbs',
      pass:  actionVerbs && actionVerbs.has_action_verbs,
      meta:  actionVerbs ? `${actionVerbs.count} found` : '0 found',
      failHint: 'Use: Developed, Built, Optimized, Led',
    },
    {
      label: 'Quantified Achievements',
      pass:  quantification && quantification.has_quantification,
      meta:  quantification ? `${quantification.metric_count} metrics` : '0 metrics',
      failHint: 'Add numbers: %, $, team size, users',
    },
    {
      label: 'Employment Dates',
      pass:  experience && experience.has_dates,
      meta:  experience ? `${experience.ranges_found} ranges` : '0 ranges',
      failHint: 'Add years to each job role',
    },
    {
      label: 'Experience Depth',
      pass:  experience && experience.total_years >= 1,
      meta:  experience ? `~${experience.total_years} yr${experience.total_years !== 1 ? 's' : ''}` : '0 yrs',
      failHint: 'Expand experience section',
    },
  ];

  checks.forEach(c => {
    container.appendChild(buildCheckRow(
      c.label,
      c.pass ? 'pass' : 'fail',
      c.meta,
      c.pass ? null : c.failHint
    ));
  });
}

/* ── CONTACT CARD ────────────────────────────────────────── */
function renderContactCard(contact) {
  const container = document.getElementById('contact-checks');
  const detail    = document.getElementById('contact-detail');
  container.innerHTML = '';
  detail.innerHTML = '';

  const fields = [
    { label: 'Email',    value: contact && contact.email    },
    { label: 'Phone',    value: contact && contact.phone    },
    { label: 'LinkedIn', value: contact && contact.linkedin },
    { label: 'GitHub',   value: contact && contact.github   },
  ];

  fields.forEach(f => {
    const status = f.value ? 'pass' : (f.label === 'LinkedIn' || f.label === 'GitHub' ? 'warn' : 'fail');
    container.appendChild(buildCheckRow(f.label, status, f.value ? '✓ Found' : '✗ Missing'));
  });

  // Show detected values
  const found = fields.filter(f => f.value);
  if (found.length > 0) {
    detail.innerHTML = found.map(f => `<b>${f.label}:</b> ${f.value}`).join('<br>');
  }
}

/* ── EXACT FIXES CARD ────────────────────────────────────── */
function renderFixesCard(fixes) {
  const list  = document.getElementById('fixes-list');
  const badge = document.getElementById('fixes-count-badge');
  list.innerHTML = '';

  if (!fixes || fixes.length === 0) {
    badge.textContent = '0 fixes';
    const p = createElement('p', '', 'No critical fixes needed. Great work!');
    p.style.color = 'var(--green)';
    p.style.fontSize = '14px';
    list.appendChild(p);
    return;
  }

  badge.textContent = fixes.length + ' fix' + (fixes.length !== 1 ? 'es' : '');

  // Sort by priority: high first
  const order = { high: 0, medium: 1, low: 2 };
  const sorted = [...fixes].sort((a, b) => order[a.priority] - order[b.priority]);

  sorted.forEach(fix => {
    const item = document.createElement('div');
    item.className = `fix-item ${fix.priority}`;
    item.innerHTML = `
      <div class="fix-left">
        <span class="fix-priority ${fix.priority}">${fix.priority}</span>
      </div>
      <div class="fix-right">
        <div class="fix-section">${escHtml(fix.section)}</div>
        <div class="fix-text">${escHtml(fix.fix)}</div>
      </div>`;
    list.appendChild(item);
  });
}

/* ── ATS CARD ────────────────────────────────────────────── */
function renderAtsCard(atsScore, issues) {
  document.getElementById('ats-score-badge').textContent = atsScore + ' / 100';
  animateBar('ats-bar-fill', atsScore);

  const list = document.getElementById('ats-issues-list');
  list.innerHTML = '';

  if (!issues || issues.length === 0) {
    list.appendChild(createElement('p', 'ats-all-good', 'Your resume passes all ATS compatibility checks.'));
  } else {
    issues.forEach(issue => {
      const div = document.createElement('div');
      div.className = 'ats-issue-item';
      div.textContent = issue;
      list.appendChild(div);
    });
  }
}

/* ── GAUGE ───────────────────────────────────────────────── */
function drawGauge(score, color) {
  const canvas = document.getElementById('scoreGauge');
  const ctx = canvas.getContext('2d');
  const cx = canvas.width / 2, cy = canvas.height / 2 + 10, r = 72;
  const colorMap = { green: '#22c55e', blue: '#3b82f6', yellow: '#f59e0b', red: '#ef4444' };
  const fill = colorMap[color] || '#6c63ff';

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.beginPath();
  ctx.arc(cx, cy, r, Math.PI, 2 * Math.PI);
  ctx.lineWidth = 14; ctx.strokeStyle = '#1a1d28'; ctx.lineCap = 'round'; ctx.stroke();

  ctx.beginPath();
  ctx.arc(cx, cy, r, Math.PI, Math.PI + (score / 100) * Math.PI);
  ctx.lineWidth = 14; ctx.strokeStyle = fill; ctx.lineCap = 'round'; ctx.stroke();
}

/* ── ANIMATIONS ──────────────────────────────────────────── */
function animateCounter(el, target, duration, suffix = '') {
  const startTime = performance.now();
  function step(now) {
    const p = Math.min((now - startTime) / duration, 1);
    const v = Math.round((1 - Math.pow(1 - p, 3)) * target);
    el.textContent = v + suffix;
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function animateBar(id, pct) {
  const el = document.getElementById(id);
  if (!el) return;
  el.style.width = '0%';
  requestAnimationFrame(() => requestAnimationFrame(() => {
    el.style.width = Math.min(pct, 100) + '%';
  }));
}

/* ── HELPERS ─────────────────────────────────────────────── */
function buildCheckRow(label, status, meta, hint) {
  const row  = document.createElement('div');
  row.className = 'check-row';
  const icon = status === 'pass' ? '✓' : status === 'warn' ? '~' : '✗';
  row.innerHTML = `
    <div class="check-icon ${status}">${icon}</div>
    <span class="check-label ${status}">${escHtml(label)}</span>
    <span class="check-meta">${escHtml(meta || '')}</span>`;
  if (hint) {
    const hintEl = document.createElement('div');
    hintEl.style.cssText = 'font-size:11px;color:var(--text3);padding-left:32px;margin-top:-4px;';
    hintEl.textContent = hint;
    const wrapper = document.createElement('div');
    wrapper.appendChild(row);
    wrapper.appendChild(hintEl);
    return wrapper;
  }
  return row;
}

function createElement(tag, cls, text) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  el.textContent = text;
  return el;
}

function severityIcon(sev) {
  return sev === 'high' ? '●' : sev === 'medium' ? '◐' : '○';
}

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function renderTags(containerId, items, tagClass, emptyMsg) {
  const c = document.getElementById(containerId);
  c.innerHTML = '';
  if (!items || items.length === 0) {
    c.innerHTML = `<span class="empty-msg">${emptyMsg}</span>`;
    return;
  }
  items.forEach(item => {
    const tag = document.createElement('span');
    tag.className = `tag ${tagClass}`;
    tag.textContent = item;
    c.appendChild(tag);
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

  const sep  = (c = '-', n = 62) => c.repeat(n);
  const list = (arr) => arr && arr.length ? arr.join(', ') : 'None detected';

  const lines = [
    'AI RESUME ANALYZER — FULL ANALYSIS REPORT',
    sep('='),
    '',
    'MATCH SCORES',
    sep(),
    `Overall Match Score   : ${data.score}%  — ${data.label}`,
    `Text Similarity Score : ${data.tfidf_score}%`,
    `Skill Match Score     : ${data.skill_score}%`,
    `Resume Quality Score  : ${data.quality_score} / 100`,
    `ATS Compatibility     : ${data.ats_score} / 100`,
    `Word Count            : ${data.word_count} words`,
    '',
    'CONTACT INFO',
    sep(),
    `Email    : ${data.contact?.email    || 'Not found'}`,
    `Phone    : ${data.contact?.phone    || 'Not found'}`,
    `LinkedIn : ${data.contact?.linkedin || 'Not found'}`,
    `GitHub   : ${data.contact?.github   || 'Not found'}`,
    '',
    'SKILLS',
    sep(),
    `Matched Skills   : ${list(data.matched_skills)}`,
    `Missing Skills   : ${list(data.missing_skills)}`,
    `Missing Keywords : ${list(data.missing_keywords)}`,
    `Sections Found   : ${list(data.sections_found)}`,
    '',
    'EXACT CHANGES NEEDED',
    sep(),
    ...(data.exact_fixes && data.exact_fixes.length
      ? data.exact_fixes.map((f, i) =>
          `${i + 1}. [${f.priority.toUpperCase()}] ${f.section}\n   ${f.fix}`)
      : ['No critical fixes needed.']),
    '',
    'ATS ISSUES',
    sep(),
    ...(data.ats_issues && data.ats_issues.length
      ? data.ats_issues.map(i => `• ${i}`)
      : ['All ATS checks passed.']),
    '',
    'RECOMMENDATIONS',
    sep(),
    ...data.recommendations.map((r, i) => `${i + 1}. ${r}`),
    '',
    sep('='),
    'Generated by AI Resume Analyzer — CS Dept, GGC Jhang, Semester 4',
    sep('='),
  ];

  const blob = new Blob([lines.join('\n')], { type: 'text/plain' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href = url;
  a.download = 'resume_analysis_report.txt';
  a.click();
  URL.revokeObjectURL(url);
}

/* ── KEYBOARD SHORTCUT ───────────────────────────────────── */
document.addEventListener('keydown', (e) => {
  if (e.ctrlKey && e.key === 'Enter') runAnalysis();
});
