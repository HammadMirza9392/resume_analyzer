"""
report_generator.py - Professional PDF report for AI Resume Analyzer
"""

import io
import math
from datetime import datetime
from xml.sax.saxutils import escape as _xml_escape

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak,
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.lib.colors import HexColor

# ── Page geometry ─────────────────────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN    = 18 * mm
CONTENT_W = PAGE_W - 2 * MARGIN

# ── Color palette ─────────────────────────────────────────────────────────────
C = {
    'purple':   HexColor('#6c63ff'),
    'purple_l': HexColor('#ede9ff'),
    'purple_d': HexColor('#4f46e5'),
    'green':    HexColor('#22c55e'),
    'green_l':  HexColor('#dcfce7'),
    'red':      HexColor('#ef4444'),
    'red_l':    HexColor('#fee2e2'),
    'blue':     HexColor('#3b82f6'),
    'blue_l':   HexColor('#dbeafe'),
    'yellow':   HexColor('#f59e0b'),
    'yellow_l': HexColor('#fef3c7'),
    'orange':   HexColor('#f97316'),
    'orange_l': HexColor('#ffedd5'),
    'teal':     HexColor('#14b8a6'),
    'teal_l':   HexColor('#ccfbf1'),
    'plum':     HexColor('#a855f7'),
    'plum_l':   HexColor('#faf5ff'),
    'dark':     HexColor('#1a1d28'),
    'mid':      HexColor('#374151'),
    'gray':     HexColor('#6b7280'),
    'lgray':    HexColor('#e5e7eb'),
    'xgray':    HexColor('#f3f4f6'),
    'white':    colors.white,
}


def esc(text):
    """XML-escape dynamic text for ReportLab Paragraph markup."""
    return _xml_escape(str(text)) if text else ''


def hex6(c):
    """Return #rrggbb string from a ReportLab color object."""
    r = int(c.red   * 255 + 0.5)
    g = int(c.green * 255 + 0.5)
    b = int(c.blue  * 255 + 0.5)
    return f'#{r:02x}{g:02x}{b:02x}'


def score_color(s):
    if s >= 75: return C['green']
    if s >= 55: return C['blue']
    if s >= 35: return C['yellow']
    return C['red']

def score_color_light(s):
    if s >= 75: return C['green_l']
    if s >= 55: return C['blue_l']
    if s >= 35: return C['yellow_l']
    return C['red_l']

def priority_color(p):
    return C['red'] if p == 'high' else C['yellow'] if p == 'medium' else C['gray']

def priority_color_light(p):
    return C['red_l'] if p == 'high' else C['yellow_l'] if p == 'medium' else C['xgray']


# ── Paragraph style factory ───────────────────────────────────────────────────

def S(name='body', **kw):
    defaults = dict(fontName='Helvetica', fontSize=10,
                    textColor=C['mid'], spaceAfter=2, leading=14)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)


# ── Drawing helpers ───────────────────────────────────────────────────────────

def ring_chart(score: float, color, size: float = 110) -> Drawing:
    d  = Drawing(size, size)
    cx = cy = size / 2
    r  = size / 2 - 10
    sw = 13
    n  = 72
    filled = max(0, min(n, round(score / 100 * n)))

    for i in range(n):
        a1 = math.radians(90 - i * (360 / n))
        a2 = math.radians(90 - (i + 1) * (360 / n))
        d.add(Line(cx + r * math.cos(a1), cy + r * math.sin(a1),
                   cx + r * math.cos(a2), cy + r * math.sin(a2),
                   strokeColor=C['lgray'], strokeWidth=sw, strokeLineCap=1))

    for i in range(filled):
        a1 = math.radians(90 - i * (360 / n))
        a2 = math.radians(90 - (i + 1) * (360 / n))
        d.add(Line(cx + r * math.cos(a1), cy + r * math.sin(a1),
                   cx + r * math.cos(a2), cy + r * math.sin(a2),
                   strokeColor=color, strokeWidth=sw, strokeLineCap=1))

    d.add(String(cx, cy + 6, f'{int(score)}%',
                 fontSize=19, fontName='Helvetica-Bold',
                 fillColor=C['dark'], textAnchor='middle'))
    return d


def hbar(pct: float, color, width: float, height: float = 11) -> Drawing:
    d = Drawing(width, height + 4)
    d.add(Rect(0, 2, width, height,
               fillColor=C['lgray'], strokeColor=None, rx=5, ry=5))
    filled = max(0, min(float(width), float(width) * float(pct) / 100))
    if filled > 1:
        d.add(Rect(0, 2, filled, height,
                   fillColor=color, strokeColor=None, rx=5, ry=5))
    return d


# ── Section header ────────────────────────────────────────────────────────────

def section_head(title: str, subtitle: str = '') -> Table:
    rows = [[Paragraph(f'<b>{esc(title)}</b>',
                       S('sh', fontName='Helvetica-Bold', fontSize=13,
                         textColor=C['purple_d']))]]
    if subtitle:
        rows.append([Paragraph(esc(subtitle),
                               S('ss', fontSize=9, textColor=C['gray']))])
    t = Table(rows, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C['purple_l']),
        ('LEFTPADDING',   (0, 0), (-1, -1), 12),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 12),
        ('TOPPADDING',    (0, 0), (0, 0),   10),
        ('BOTTOMPADDING', (0, -1), (0, -1), 10),
        ('TOPPADDING',    (0, 1), (0, 1),   2),
    ]))
    return t


# ── Tag grid ──────────────────────────────────────────────────────────────────

def tag_grid(items: list, bg, fg, cols: int = 4):
    if not items:
        return Paragraph('<i>None detected.</i>',
                         S('ne', fontSize=9, textColor=C['gray']))
    padded = list(items) + [''] * ((-len(items)) % cols)
    rows   = [padded[i:i + cols] for i in range(0, len(padded), cols)]
    style  = ParagraphStyle('tg', fontName='Helvetica-Bold', fontSize=8,
                            textColor=fg, alignment=TA_CENTER)
    table_rows = [[Paragraph(esc(cell), style) if cell else Paragraph('', style)
                   for cell in row]
                  for row in rows]
    cw = CONTENT_W / cols
    t  = Table(table_rows, colWidths=[cw] * cols, rowHeights=18)
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), bg),
        ('ALIGN',         (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',    (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING',   (0, 0), (-1, -1), 4),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 4),
        ('GRID',          (0, 0), (-1, -1), 0.5, C['white']),
    ]))
    return t


# ── Check row ─────────────────────────────────────────────────────────────────

def check_row(label: str, passed: bool, detail: str = '') -> Paragraph:
    icon = 'OK' if passed else 'NO'
    ic   = '#22c55e' if passed else '#ef4444'
    detail_part = (f'  <font size="8" color="#9ca3af">{esc(detail)}</font>'
                   if detail else '')
    txt = (f'<font color="{ic}"><b>[{icon}]</b></font>  {esc(label)}'
           + detail_part)
    return Paragraph(txt, S('cr', fontSize=10, textColor=C['mid'], leading=16))


# ── Stats row ─────────────────────────────────────────────────────────────────

def stats_row(stats: list) -> Table:
    val_row = [Paragraph(f'<b>{esc(str(v))}</b>',
                         S(f'sv{i}', fontName='Helvetica-Bold', fontSize=20,
                           textColor=fg, alignment=TA_CENTER))
               for i, (_, v, _, fg) in enumerate(stats)]
    lbl_row = [Paragraph(esc(str(l)),
                         S(f'sl{i}', fontSize=8, textColor=C['gray'],
                           alignment=TA_CENTER))
               for i, (l, _, _, _) in enumerate(stats)]
    cw = CONTENT_W / len(stats)
    t  = Table([val_row, lbl_row], colWidths=[cw] * len(stats),
               rowHeights=[30, 16])
    ts = [
        ('ALIGN',         (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID',          (0, 0), (-1, -1), 0.5, C['lgray']),
    ]
    for i, (_, _, bg, _) in enumerate(stats):
        ts.append(('BACKGROUND', (i, 0), (i, 1), bg))
    t.setStyle(TableStyle(ts))
    return t


# ── Fix items ─────────────────────────────────────────────────────────────────

def fix_items(fixes: list) -> list:
    order    = {'high': 0, 'medium': 1, 'low': 2}
    sorted_f = sorted(fixes or [], key=lambda x: order.get(x.get('priority', 'low'), 2))
    out = []
    for fix in sorted_f:
        p    = fix.get('priority', 'low')
        bg   = priority_color_light(p)
        pc   = priority_color(p)
        ph   = hex6(pc)
        sec  = fix.get('section', '')
        text = fix.get('fix', '')

        pri_cell = Paragraph(
            f'<font color="{ph}"><b>{esc(p.upper())}</b></font>',
            S('fp', fontSize=8, fontName='Helvetica-Bold',
              alignment=TA_CENTER, textColor=pc))
        sec_cell = Paragraph(
            f'<b>{esc(sec)}</b>',
            S('fs', fontSize=8, fontName='Helvetica-Bold', textColor=C['dark']))
        txt_cell = Paragraph(
            esc(text),
            S('ft', fontSize=10, textColor=C['mid'], leading=14))

        row_tbl = Table(
            [[pri_cell, [sec_cell, Spacer(1, 4), txt_cell]]],
            colWidths=[26 * mm, CONTENT_W - 26 * mm],
        )
        row_tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), bg),
            ('LEFTPADDING',   (0, 0), (-1, -1), 8),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
            ('TOPPADDING',    (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN',         (0, 0), (0, 0),   'CENTER'),
            ('LINEAFTER',     (0, 0), (0, 0),   2, pc),
        ]))
        out.append(row_tbl)
        out.append(Spacer(1, 5))
    return out


# ── Page footer ───────────────────────────────────────────────────────────────

def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(C['gray'])
    canvas.drawString(MARGIN, 12 * mm,
                      'AI Resume Analyzer  |  CS Dept, GGC Jhang  |  Semester 4')
    canvas.drawRightString(PAGE_W - MARGIN, 12 * mm, f'Page {doc.page}')
    canvas.restoreState()


# ── Master generate function ──────────────────────────────────────────────────

def generate_pdf(data: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=22 * mm,
        title='AI Resume Analysis Report',
        author='AI Resume Analyzer - GGC Jhang',
    )

    story = []
    now   = datetime.now().strftime('%B %d, %Y  %I:%M %p')

    # Safe data extraction
    score      = float(data.get('score',        0) or 0)
    tfidf_s    = float(data.get('tfidf_score',  0) or 0)
    skill_s    = float(data.get('skill_score',  0) or 0)
    ats_s      = float(data.get('ats_score',    0) or 0)
    quality_s  = float(data.get('quality_score',0) or 0)
    word_cnt   = int(data.get('word_count',     0) or 0)
    label      = str(data.get('label', 'N/A') or 'N/A')
    matched    = list(data.get('matched_skills',  []) or [])
    missing    = list(data.get('missing_skills',  []) or [])
    keywords   = list(data.get('missing_keywords',[]) or [])
    sections   = list(data.get('sections_found',  []) or [])
    fixes      = list(data.get('exact_fixes',     []) or [])
    ats_issues = list(data.get('ats_issues',      []) or [])
    recs       = list(data.get('recommendations', []) or [])
    contact    = dict(data.get('contact',         {}) or {})
    q_issues   = list(data.get('quality_issues',  []) or [])
    av         = dict(data.get('action_verbs',    {}) or {})
    quant      = dict(data.get('quantification',  {}) or {})
    exp        = dict(data.get('experience',      {}) or {})

    sc   = score_color(score)
    sc_l = score_color_light(score)

    # ══════════════════════════════════════════════════════
    # PAGE 1 — TITLE + MATCH SCORE + STATS
    # ══════════════════════════════════════════════════════

    # Title bar
    title_tbl = Table([[
        Paragraph(f'<font size="18"><b>AI Resume Analyzer</b></font>',
                  S('t1', fontName='Helvetica-Bold', fontSize=18,
                    textColor=C['white'])),
        Paragraph(f'<font size="9">{esc(now)}</font>',
                  S('t2', fontSize=9, textColor=HexColor('#c4c8ff'),
                    alignment=TA_RIGHT)),
    ]], colWidths=[CONTENT_W * 0.65, CONTENT_W * 0.35])
    title_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C['purple']),
        ('TOPPADDING',    (0, 0), (-1, -1), 16),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
        ('LEFTPADDING',   (0, 0), (-1, -1), 16),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 16),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 14))

    # Match score section header
    story.append(section_head('Match Score Analysis',
                              'Composite score = 55% text similarity + 45% skill overlap'))
    story.append(Spacer(1, 10))

    # Score ring + breakdown bars side-by-side
    ring_d  = ring_chart(score, sc, size=110)
    bar_w   = CONTENT_W - 140

    right_items = [
        Paragraph(f'<font size="16"><b>{esc(label)}</b></font>',
                  S('ll', fontName='Helvetica-Bold', fontSize=16, textColor=sc)),
        Spacer(1, 8),
        Paragraph('<font size="9" color="#6b7280">Text Similarity</font>',
                  S('bl1', fontSize=9, textColor=C['gray'])),
        Spacer(1, 3),
        hbar(tfidf_s, C['purple'], bar_w),
        Paragraph(f'<b>{tfidf_s:.0f}%</b>',
                  S('bv1', fontName='Helvetica-Bold', fontSize=10, textColor=C['purple'])),
        Spacer(1, 8),
        Paragraph('<font size="9" color="#6b7280">Skill Match</font>',
                  S('bl2', fontSize=9, textColor=C['gray'])),
        Spacer(1, 3),
        hbar(skill_s, C['green'], bar_w),
        Paragraph(f'<b>{skill_s:.0f}%</b>',
                  S('bv2', fontName='Helvetica-Bold', fontSize=10, textColor=C['green'])),
    ]

    score_tbl = Table([[ring_d, right_items]],
                      colWidths=[120, CONTENT_W - 120])
    score_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), sc_l),
        ('TOPPADDING',    (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ('LEFTPADDING',   (0, 0), (-1, -1), 12),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 12),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(score_tbl)
    story.append(Spacer(1, 10))

    # Stats row
    stat_data = [
        ('Skills Matched',  str(len(matched)),           C['green_l'],  C['green']),
        ('Skills Missing',  str(len(missing)),           C['red_l'],    C['red']),
        ('ATS Score',       f'{ats_s:.0f}/100',          C['orange_l'], C['orange']),
        ('Resume Quality',  f'{quality_s:.0f}/100',      C['plum_l'],   C['plum']),
        ('Word Count',      str(word_cnt),                C['blue_l'],   C['blue']),
    ]
    story.append(stats_row(stat_data))
    story.append(Spacer(1, 16))

    # ══════════════════════════════════════════════════════
    # SKILLS ANALYSIS
    # ══════════════════════════════════════════════════════
    story.append(section_head('Skills Analysis'))
    story.append(Spacer(1, 10))

    skills_tbl = Table([
        [
            Paragraph('<b>Matched Skills</b>',
                      S('mth', fontName='Helvetica-Bold', fontSize=11, textColor=C['green'])),
            Paragraph('<b>Missing Skills</b>',
                      S('mis', fontName='Helvetica-Bold', fontSize=11, textColor=C['red'])),
        ],
        [
            tag_grid(matched, C['green_l'], C['green'], cols=3),
            tag_grid(missing, C['red_l'],   C['red'],   cols=3),
        ],
    ], colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    skills_tbl.setStyle(TableStyle([
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING',    (0, 0), (-1, -1), 10),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('BACKGROUND',    (0, 0), (0, -1),  HexColor('#f0fdf4')),
        ('BACKGROUND',    (1, 0), (1, -1),  HexColor('#fef2f2')),
        ('GRID',          (0, 0), (-1, -1), 0.5, C['lgray']),
    ]))
    story.append(skills_tbl)
    story.append(Spacer(1, 10))

    if keywords:
        story.append(Paragraph('<b>Missing Keywords from Job Description</b>',
                               S('kh', fontName='Helvetica-Bold', fontSize=11,
                                 textColor=C['blue'])))
        story.append(Spacer(1, 6))
        story.append(tag_grid(keywords, C['blue_l'], C['blue'], cols=5))
        story.append(Spacer(1, 10))

    if sections:
        story.append(Paragraph('<b>Resume Sections Detected</b>',
                               S('sfh', fontName='Helvetica-Bold', fontSize=11,
                                 textColor=C['mid'])))
        story.append(Spacer(1, 6))
        story.append(tag_grid(sections, C['xgray'], C['mid'], cols=5))
        story.append(Spacer(1, 14))

    # ── Quality / Contact / Writing ───────────────────────────────────────────
    story.append(section_head('Resume Quality & Contact Info'))
    story.append(Spacer(1, 10))

    # Quality bar (inline drawing)
    bar_total = float(CONTENT_W * 0.4 - 24)
    q_filled  = max(0.0, min(bar_total, bar_total * quality_s / 100))
    qc        = score_color(quality_s)
    q_bar_d   = Drawing(bar_total, 15)
    q_bar_d.add(Rect(0, 1, bar_total, 12, fillColor=C['lgray'], strokeColor=None, rx=5, ry=5))
    if q_filled > 1:
        q_bar_d.add(Rect(0, 1, q_filled, 12, fillColor=qc, strokeColor=None, rx=5, ry=5))

    qual_items = [
        Paragraph('<b>Resume Quality</b>',
                  S('qh', fontName='Helvetica-Bold', fontSize=11, textColor=C['plum'])),
        Paragraph(f'<b><font size="14" color="{hex6(qc)}">{quality_s:.0f}</font>/100</b>',
                  S('qs', fontName='Helvetica-Bold', fontSize=10, textColor=C['mid'])),
        Spacer(1, 4),
        q_bar_d,
        Spacer(1, 8),
    ]
    for qi in (q_issues or [])[:6]:
        sev   = qi.get('severity', 'low') if isinstance(qi, dict) else 'low'
        text  = qi.get('text', str(qi)) if isinstance(qi, dict) else str(qi)
        sev_c = '#ef4444' if sev == 'high' else '#f59e0b' if sev == 'medium' else '#9ca3af'
        qual_items.append(Paragraph(
            f'<font color="{sev_c}">&#x25CF;</font>  {esc(text)}',
            S('qi', fontSize=9, textColor=C['mid'], leading=14)))
        qual_items.append(Spacer(1, 3))

    contact_items = [
        Paragraph('<b>Contact Info</b>',
                  S('ch', fontName='Helvetica-Bold', fontSize=11, textColor=C['blue'])),
        Spacer(1, 8),
        check_row('Email',    bool(contact.get('email')),
                              str(contact.get('email') or 'Not found')),
        Spacer(1, 4),
        check_row('Phone',    bool(contact.get('phone')),
                              str(contact.get('phone') or 'Not found')),
        Spacer(1, 4),
        check_row('LinkedIn', bool(contact.get('linkedin')),
                              str(contact.get('linkedin') or 'Not found')),
        Spacer(1, 4),
        check_row('GitHub',   bool(contact.get('github')),
                              str(contact.get('github') or 'Not found')),
    ]

    writing_items = [
        Paragraph('<b>Writing Quality</b>',
                  S('wh', fontName='Helvetica-Bold', fontSize=11, textColor=C['teal'])),
        Spacer(1, 8),
        check_row('Action Verbs',
                  bool(av.get('has_action_verbs')),
                  f"{av.get('count', 0)} verbs found"),
        Spacer(1, 4),
        check_row('Quantified Results',
                  bool(quant.get('has_quantification')),
                  f"{quant.get('metric_count', 0)} metrics"),
        Spacer(1, 4),
        check_row('Employment Dates',
                  bool(exp.get('has_dates')),
                  f"{exp.get('ranges_found', 0)} date ranges"),
        Spacer(1, 4),
        check_row('Experience Depth',
                  int(exp.get('total_years', 0) or 0) >= 1,
                  f"~{exp.get('total_years', 0)} year(s)"),
    ]

    quality_tbl = Table(
        [[qual_items, contact_items, writing_items]],
        colWidths=[CONTENT_W * 0.4, CONTENT_W * 0.3, CONTENT_W * 0.3],
    )
    quality_tbl.setStyle(TableStyle([
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING',   (0, 0), (-1, -1), 12),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 12),
        ('BACKGROUND',    (0, 0), (0, -1),  C['plum_l']),
        ('BACKGROUND',    (1, 0), (1, -1),  C['blue_l']),
        ('BACKGROUND',    (2, 0), (2, -1),  C['teal_l']),
        ('GRID',          (0, 0), (-1, -1), 0.5, C['lgray']),
    ]))
    story.append(quality_tbl)
    story.append(Spacer(1, 16))

    # ══════════════════════════════════════════════════════
    # PAGE 3 — ACTION PLAN + ATS + RECOMMENDATIONS
    # ══════════════════════════════════════════════════════
    story.append(PageBreak())

    # Exact fixes
    n_fixes = len(fixes)
    story.append(section_head(
        f'Action Plan  -  {n_fixes} Exact Fix{"es" if n_fixes != 1 else ""}',
        'HIGH priority first - fix these to increase your match score',
    ))
    story.append(Spacer(1, 10))

    if fixes:
        story.extend(fix_items(fixes))
    else:
        story.append(Paragraph(
            '[OK]  No critical fixes needed. Your resume is well-structured.',
            S('nf', fontSize=11, textColor=C['green'])))
    story.append(Spacer(1, 16))

    # ATS compatibility
    story.append(section_head('ATS Compatibility Check',
                              'How well your resume passes Applicant Tracking Systems'))
    story.append(Spacer(1, 10))

    ats_bar_w = float(CONTENT_W - 20)
    ats_filled = max(0.0, min(ats_bar_w, ats_bar_w * ats_s / 100))
    ats_bar_d = Drawing(ats_bar_w, 15)
    ats_bar_d.add(Rect(0, 1, ats_bar_w, 12, fillColor=C['lgray'], strokeColor=None, rx=5, ry=5))
    if ats_filled > 1:
        ats_bar_d.add(Rect(0, 1, ats_filled, 12, fillColor=C['orange'], strokeColor=None, rx=5, ry=5))

    ats_items = [
        Paragraph(f'<b><font size="18" color="{hex6(C["orange"])}">{ats_s:.0f}</font>/100</b>',
                  S('ab', fontName='Helvetica-Bold', fontSize=11, textColor=C['mid'])),
        Spacer(1, 4),
        ats_bar_d,
        Spacer(1, 10),
    ]
    if ats_issues:
        for issue in ats_issues:
            ats_items.append(Paragraph(
                f'<font color="#f97316"><b>[!]</b></font>  {esc(str(issue))}',
                S('ai', fontSize=10, textColor=C['mid'], leading=15)))
            ats_items.append(Spacer(1, 4))
    else:
        ats_items.append(Paragraph(
            '<font color="#22c55e"><b>[OK]</b></font>  Your resume passes all ATS checks.',
            S('ap', fontSize=10, textColor=C['mid'])))

    ats_tbl = Table([[ ats_items ]], colWidths=[CONTENT_W])
    ats_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C['orange_l']),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BOX',           (0, 0), (-1, -1), 1.5, C['orange']),
    ]))
    story.append(ats_tbl)
    story.append(Spacer(1, 16))

    # Recommendations
    story.append(section_head('Improvement Recommendations'))
    story.append(Spacer(1, 10))

    if recs:
        rec_rows = []
        for i, rec in enumerate(recs, 1):
            bg = C['purple_l'] if i % 2 == 1 else C['white']
            num_cell = Paragraph(
                f'<b>{i}</b>',
                S(f'rn{i}', fontName='Helvetica-Bold', fontSize=14,
                  textColor=C['purple'], alignment=TA_CENTER))
            txt_cell = Paragraph(
                esc(rec),
                S(f'rt{i}', fontSize=10, textColor=C['mid'], leading=14))
            rec_rows.append([num_cell, txt_cell])

        recs_tbl = Table(rec_rows,
                         colWidths=[20 * mm, CONTENT_W - 20 * mm])
        ts = [
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN',         (0, 0), (0, -1),  'CENTER'),
            ('TOPPADDING',    (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING',   (0, 0), (-1, -1), 10),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
            ('LINEAFTER',     (0, 0), (0, -1),  1.5, C['purple']),
        ]
        for i in range(len(recs)):
            bg = C['purple_l'] if i % 2 == 0 else C['white']
            ts.append(('BACKGROUND', (0, i), (-1, i), bg))
        recs_tbl.setStyle(TableStyle(ts))
        story.append(recs_tbl)
    else:
        story.append(Paragraph('No recommendations — great job!',
                               S('nr', fontSize=10, textColor=C['green'])))

    story.append(Spacer(1, 16))

    # Footer bar
    footer_tbl = Table([[
        Paragraph('AI Resume Analyzer  |  CS Dept, GGC Jhang  |  Semester 4',
                  S('f1', fontSize=9, textColor=C['white'])),
        Paragraph(f'Generated: {esc(now)}',
                  S('f2', fontSize=9, textColor=HexColor('#c4c8ff'),
                    alignment=TA_RIGHT)),
    ]], colWidths=[CONTENT_W * 0.6, CONTENT_W * 0.4])
    footer_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C['purple']),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
    ]))
    story.append(footer_tbl)

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buf.getvalue()
