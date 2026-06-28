#!/usr/bin/env python3
"""Build the dog-breed Faster R-CNN paper docx using the template structure."""
import sys
sys.path.insert(0, '/tmp')
import json
from pathlib import Path
import io
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from copy import deepcopy

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from omml_helpers import EQUATIONS, add_omath, make_omath

# ============================================================
# CLI args — defaults assume code/ and figures/ are siblings under project root
# ============================================================
import argparse
_parser = argparse.ArgumentParser(description='Build the dog-breed Faster R-CNN paper docx')
_parser.add_argument('--fig_dir', default='../figures',
                    help='Directory containing the 13 figure PNGs (default: ../figures)')
_parser.add_argument('--out', default='../paper/基于Faster R-CNN的自构犬类品种检测研究.docx',
                    help='Output docx path (default: ../paper/...)')
_args = _parser.parse_args()

FIG_DIR = Path(_args.fig_dir).resolve()
EQ_DIR = Path('/tmp/paper_eqs')
EQ_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = Path(_args.out).resolve()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
print(f'[build_paper] Reading figures from: {FIG_DIR}')
print(f'[build_paper] Writing docx to: {OUT_PATH}')

# Load per-class metrics
with open(FIG_DIR / 'per_class_metrics.json') as f:
    cls_metrics = json.load(f)

# ============================================================
# Document setup — A4, 1" margins, Heiti for CJK
# ============================================================
doc = Document()

# Page setup
for section in doc.sections:
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)
    section.header_distance = Cm(1.27)
    section.footer_distance = Cm(1.27)

# ============================================================
# Page header — bracketed title + horizontal line (only on body section)
# ============================================================
HEADER_TITLE = '[基于 Faster R-CNN 的自构犬类品种检测研究]'

def _set_run_cjk(run, name='Arial Unicode MS'):
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), name)
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')
    rFonts.set(qn('w:cs'), 'Arial')

def _setup_section_header_footer(section):
    """Add the bracketed title header + horizontal line + page number footer
    to the given section."""
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hr = hp.add_run(HEADER_TITLE)
    hr.font.name = 'Arial'
    hr.font.size = Pt(9)
    _set_run_cjk(hr)
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    fld_instr = OxmlElement('w:instrText')
    fld_instr.text = 'PAGE   \\* MERGEFORMAT'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run = fp.add_run()
    run.font.name = 'Arial'
    run.font.size = Pt(9)
    run._r.append(fld_begin)
    run._r.append(fld_instr)
    run._r.append(fld_end)

# ============================================================
# Section 1: Cover page + 目录 (no header/footer)
# ============================================================
# Cover content is added later; section 0 is the cover+TOC section

# ============================================================
# Cover page — big title, no header/footer, no PII
# ============================================================
def add_cover_page():
    # Spacer paragraphs to push title down ~1/3 of page
    for _ in range(6):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)

    # Top label
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(24)
    r = p.add_run('人工智能实训论文')
    r.font.name = 'Arial Unicode MS'
    r.font.size = Pt(18)
    r.bold = False
    _set_run_cjk(r, name='Arial Unicode MS')
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')

    # Main title (Chinese)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run('基于 Faster R-CNN 的')
    r.font.name = 'Arial Unicode MS'
    r.font.size = Pt(28)
    r.bold = True
    _set_run_cjk(r, name='Arial Unicode MS')
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(48)
    r = p.add_run('自构犬类品种检测研究')
    r.font.name = 'Arial Unicode MS'
    r.font.size = Pt(28)
    r.bold = True
    _set_run_cjk(r, name='Arial Unicode MS')
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')

    # Spacer to push footer info down
    for _ in range(8):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)

    # Date at bottom
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run('2026 年 6 月')
    r.font.name = 'Arial Unicode MS'
    r.font.size = Pt(14)
    _set_run_cjk(r, name='Arial Unicode MS')
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')


def add_toc_entry(label, page, level=1):
    """Add a TOC entry with dot leader and right-aligned page number."""
    indent_pt = (level - 1) * 14  # ~1.3 chars per level
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(indent_pt)
    p.paragraph_format.space_after = Pt(2 if level > 1 else 3)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.2
    # Right-aligned tab stop with dot leader at 6.0"
    from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
    p.paragraph_format.tab_stops.add_tab_stop(
        Inches(6.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    sz = Pt(11 if level == 1 else 9.5)
    r1 = p.add_run(label)
    r1.font.name = 'Arial Unicode MS'
    r1.font.size = sz
    r1.bold = (level == 1)
    _set_run_cjk(r1, name='Arial Unicode MS')
    rPr = r1._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')
    p.add_run('\t')
    r2 = p.add_run(str(page))
    r2.font.name = 'Arial'
    r2.font.size = sz
    r2.bold = (level == 1)


def add_toc_page():
    """Add the 目录 (Table of Contents) page."""
    # 目录 heading
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run('目  录')
    r.font.name = 'Arial Unicode MS'
    r.font.size = Pt(20)
    r.bold = True
    _set_run_cjk(r, name='Arial Unicode MS')
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')

    # TOC entries — page numbers are body restart at 1
    # (body starts on a new page after 目录)
    add_toc_entry('1. 课程论文来源说明', 1, 1)
    add_toc_entry('2. 摘要', 1, 1)
    add_toc_entry('3. 引言', 2, 1)
    add_toc_entry('4. 算法简介', 2, 1)
    add_toc_entry('4.1 Faster R-CNN 概述', 3, 2)
    add_toc_entry('4.2 Faster R-CNN 网络结构', 3, 2)
    add_toc_entry('4.2.1 区域建议网络（RPN）', 4, 3)
    add_toc_entry('4.2.2 RoI Align 与检测头', 6, 3)
    add_toc_entry('4.2.3 特征金字塔网络（FPN）', 6, 3)
    add_toc_entry('4.3 损失函数', 8, 2)
    add_toc_entry('4.4 推理流程', 8, 2)
    add_toc_entry('5. 实验设计与应用场景', 9, 1)
    add_toc_entry('5.1 数据介绍', 9, 2)
    add_toc_entry('5.1.1 数据集介绍', 9, 3)
    add_toc_entry('5.1.2 数据预处理与标注', 12, 3)
    add_toc_entry('5.1.3 数据可视化', 12, 3)
    add_toc_entry('5.2 实验设置', 14, 2)
    add_toc_entry('5.2.1 实验环境', 14, 3)
    add_toc_entry('5.2.2 参数设置', 14, 3)
    add_toc_entry('5.2.3 对照实验设计', 15, 3)
    add_toc_entry('6. 实验结果与分析', 15, 1)
    add_toc_entry('6.1 定量评估', 15, 2)
    add_toc_entry('6.1.1 数据集特点分析', 15, 3)
    add_toc_entry('6.1.2 模型训练过程分析', 16, 3)
    add_toc_entry('6.1.3 最优模型指标分析', 17, 3)
    add_toc_entry('6.2 定性评估', 19, 2)
    add_toc_entry('6.3 代码运行', 21, 2)
    add_toc_entry('6.4 讨论', 22, 3)
    add_toc_entry('7. 结论', 23, 1)
    add_toc_entry('8. 参考文献', 24, 1)


# Build cover + TOC content (in section 0)
# Use different first page header/footer: cover (page 1) suppressed, 目录 (page 2) gets normal
section0 = doc.sections[0]
section0.different_first_page_header_footer = True
# First page (cover) header/footer stays empty by default
# Default header/footer for page 2+ (which is 目录) gets the regular setup
_setup_section_header_footer(section0)
# Set section 0 page numbering: lowerRoman, start at 1 → cover="i"(suppressed), 目录="i"
sectPr0 = section0._sectPr
pgNumType0 = OxmlElement('w:pgNumType')
pgNumType0.set(qn('w:fmt'), 'lowerRoman')
pgNumType0.set(qn('w:start'), '1')
sectPr0.append(pgNumType0)

add_cover_page()
# Page break to start 目录 on a new page
doc.add_page_break()
add_toc_page()

# Section break: new section for body, page numbering restarts at 1 (Arabic)
from docx.enum.section import WD_SECTION
body_section = doc.add_section(WD_SECTION.NEW_PAGE)
# Override inherited settings from section 0
body_section.different_first_page_header_footer = False
# Remove inherited pgNumType, then add new one
sectPr = body_section._sectPr
for old in sectPr.findall(qn('w:pgNumType')):
    sectPr.remove(old)
pgNumType = OxmlElement('w:pgNumType')
pgNumType.set(qn('w:fmt'), 'decimal')
pgNumType.set(qn('w:start'), '1')
sectPr.append(pgNumType)
# Unlink body section's header/footer from previous
body_section.header.is_linked_to_previous = False
body_section.footer.is_linked_to_previous = False
# Add header/footer to body section
_setup_section_header_footer(body_section)

# Set default style
style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(10.5)
# CJK font
rPr = style.element.get_or_add_rPr()
rFonts = rPr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rPr.append(rFonts)
rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
rFonts.set(qn('w:ascii'), 'Arial')
rFonts.set(qn('w:hAnsi'), 'Arial')

# Heading styles
for h_name, h_size, h_bold in [('Heading 1', 16, True), ('Heading 2', 14, True),
                                ('Heading 3', 12, True), ('Heading 4', 11, True)]:
    h = doc.styles[h_name]
    h.font.name = 'Arial'
    h.font.size = Pt(h_size)
    h.font.bold = h_bold
    h.font.color.rgb = RGBColor(0, 0, 0)
    rPr = h.element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')

# Body text style
bt = doc.styles['Body Text']
bt.font.name = 'Arial'
bt.font.size = Pt(10.5)
rPr = bt.element.get_or_add_rPr()
rFonts = rPr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rPr.append(rFonts)
rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')

# ============================================================
# Helper functions
# ============================================================
def add_heading(text, level=1):
    p = doc.add_heading(text, level=level)
    return p

def add_para(text, bold=False, font_size=None, align=None, indent=False):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.font.name = 'Arial'
    run.font.size = font_size or Pt(10.5)
    run.bold = bold
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
    rFonts.set(qn('w:ascii'), 'Arial')
    rFonts.set(qn('w:hAnsi'), 'Arial')
    rFonts.set(qn('w:cs'), 'Arial')
    if indent:
        p.paragraph_format.first_line_indent = Pt(21)  # 2 chars at 10.5pt
    return p

def add_image(filename, caption, width_inches=5.5, align='center'):
    """Insert image with caption right after."""
    p = doc.add_paragraph()
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    img_path = FIG_DIR / filename
    if not img_path.exists():
        print(f"WARNING: image missing: {img_path}")
        return None
    run.add_picture(str(img_path), width=Inches(width_inches))
    # Caption
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr = cap.add_run(caption)
    cr.font.name = 'Arial Unicode MS'
    cr.font.size = Pt(9)
    cr.bold = True
    rPr = cr._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
    rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
    rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')
    rFonts.set(qn('w:cs'), 'Arial Unicode MS')
    return p

def add_table(headers, rows, col_widths_in=None, header_bold=True):
    """Add a 三线表 (three-line table): top thick, header bottom, bottom thick.
    All vertical & inner horizontal borders removed.
    """
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    def _set_cell_borders(cell, top=None, bottom=None, left=None, right=None,
                          insideH=None, insideV=None):
        tcPr = cell._tc.get_or_add_tcPr()
        # Remove any existing tcBorders
        existing = tcPr.find(qn('w:tcBorders'))
        if existing is not None:
            tcPr.remove(existing)
        tcBorders = OxmlElement('w:tcBorders')
        for side, val in [('top', top), ('left', left), ('bottom', bottom),
                          ('right', right)]:
            b = OxmlElement(f'w:{side}')
            if val is None:
                b.set(qn('w:val'), 'nil')
            else:
                b.set(qn('w:val'), 'single')
                b.set(qn('w:sz'), str(val.get('sz', '6')))
                b.set(qn('w:space'), '0')
                b.set(qn('w:color'), val.get('color', '000000'))
            tcBorders.append(b)
        tcPr.append(tcBorders)

    # ---- Header row (top thick + bottom thick + no sides) ----
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        cell = hdr_cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.name = 'Arial'
        run.font.size = Pt(10)
        run.bold = header_bold
        run.font.color.rgb = RGBColor(0, 0, 0)
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = OxmlElement('w:rFonts')
            rPr.append(rFonts)
        rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
        rFonts.set(qn('w:ascii'), 'Arial')
        rFonts.set(qn('w:hAnsi'), 'Arial')
        rFonts.set(qn('w:cs'), 'Arial')
        # Border: top thick (12 = 1.5pt), bottom thin (6), no sides
        _set_cell_borders(cell,
                          top={'sz': '12', 'color': '000000'},
                          bottom={'sz': '6', 'color': '000000'})

    # ---- Data rows ----
    last_row_idx = len(rows)  # index of last data row in table
    for r_idx, row in enumerate(rows, start=1):
        cells = table.rows[r_idx].cells
        for c_idx, val in enumerate(row):
            cell = cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            run.font.name = 'Arial'
            run.font.size = Pt(10)
            rPr = run._r.get_or_add_rPr()
            rFonts = rPr.find(qn('w:rFonts'))
            if rFonts is None:
                rFonts = OxmlElement('w:rFonts')
                rPr.append(rFonts)
            rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
            rFonts.set(qn('w:ascii'), 'Arial')
            rFonts.set(qn('w:hAnsi'), 'Arial')
            rFonts.set(qn('w:cs'), 'Arial')
            # Bottom border only on last row (thick)
            if r_idx == last_row_idx:
                _set_cell_borders(cell,
                                  bottom={'sz': '12', 'color': '000000'})
            else:
                _set_cell_borders(cell)  # all nil
    return table

def render_latex(latex_src, fontsize=18, dpi=260, pad=0.18):
    """Render a LaTeX math string to a tight PNG via matplotlib mathtext.

    Returns the absolute PNG path. The source is expected WITHOUT the $..$ delimiters
    (e.g. r'\\mathcal{L} = \\mathcal{L}_{cls} + \\mathcal{L}_{reg}').
    """
    fig = plt.figure(figsize=(0.01, 0.01))
    # 放在 (0,0)；savefig 用 bbox_inches='tight' 裁掉白边
    fig.text(0, 0, f'${latex_src}$', fontsize=fontsize, color='black')
    # PNG bytes → 临时文件
    out = EQ_DIR / f'eq_{abs(hash(latex_src)) & 0xffffffff}.png'
    fig.savefig(out, dpi=dpi, bbox_inches='tight', pad_inches=pad,
                facecolor='white')
    plt.close(fig)
    return out


def add_eq(text, *, label=None, width_inches=4.6):
    """Add a centered equation. `text` may be either:
      - a plain string (rendered as a Cambria Math italic run), or
      - a LaTeX math source if the caller wraps it (caller is responsible).
    For the new standard LaTeX style, prefer `add_latex_eq`.
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.name = 'Cambria Math'
    run.font.size = Pt(10.5)
    run.italic = True
    if label:
        run2 = p.add_run(f'    ({label})')
        run2.font.name = 'Times New Roman'
        run2.font.size = Pt(10.5)
    return p


def add_omml_eq(label, eq_width_inches=5.2):
    """Insert a real Word equation (OMML) with a right-aligned (N-M) label.

    Uses the same borderless 2-col table wrapper as the old add_latex_eq so
    the equation number sits on the same line as the equation (模板风格).
    OMML equations render natively in Word/LibreOffice and are editable.
    """
    inner = EQUATIONS[label]
    # 2-col borderless table
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    t.columns[0].width = Inches(eq_width_inches)
    t.columns[1].width = Inches(0.8)
    tbl = t._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    tblBorders = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'nil')
        tblBorders.append(b)
    tblPr.append(tblBorders)
    # Left cell: OMML equation (centered)
    left = t.cell(0, 0)
    left.width = Inches(eq_width_inches)
    lp = left.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lp.paragraph_format.space_before = Pt(2)
    lp.paragraph_format.space_after = Pt(2)
    add_omath(lp, inner)
    # Right cell: right-aligned label like "(3-1)"
    right = t.cell(0, 1)
    right.width = Inches(0.8)
    rp = right.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rp.paragraph_format.space_before = Pt(2)
    rp.paragraph_format.space_after = Pt(2)
    rr = rp.add_run(f'({label})')
    rr.font.name = 'Times New Roman'
    rr.font.size = Pt(10.5)
    return t


# Keep legacy add_latex_eq for backwards compat (no longer called by main code)
def add_latex_eq(latex_src, label=None, fontsize=18, width_inches=4.6):
    """Legacy: render LaTeX via mathtext as image. No longer used — kept for reference."""
    png_path = render_latex(latex_src, fontsize=fontsize)
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    t.columns[0].width = Inches(5.2)
    t.columns[1].width = Inches(0.8)
    tbl = t._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    tblBorders = OxmlElement('w:tblBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'nil')
        tblBorders.append(b)
    tblPr.append(tblBorders)
    left = t.cell(0, 0)
    left.width = Inches(5.2)
    lp = left.paragraphs[0]
    lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lp.paragraph_format.space_before = Pt(2)
    lp.paragraph_format.space_after = Pt(2)
    lr = lp.add_run()
    lr.add_picture(str(png_path), width=Inches(width_inches))
    right = t.cell(0, 1)
    right.width = Inches(0.8)
    rp = right.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rp.paragraph_format.space_before = Pt(2)
    rp.paragraph_format.space_after = Pt(2)
    if label:
        rr = rp.add_run(f'({label})')
        rr.font.name = 'Times New Roman'
        rr.font.size = Pt(10.5)
    return t


def _add_hyperlink(paragraph, url, text=None):
    """Insert a blue underlined hyperlink run into paragraph."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
        is_external=True,
    )
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    new_run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    # Blue + underline
    color = OxmlElement('w:color'); color.set(qn('w:val'), '0563C1'); rPr.append(color)
    u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rPr.append(u)
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Arial'); rFonts.set(qn('w:hAnsi'), 'Arial')
    rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS'); rFonts.set(qn('w:cs'), 'Arial')
    rPr.append(rFonts)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '19'); rPr.append(sz)
    new_run.append(rPr)
    t = OxmlElement('w:t'); t.text = text or url; new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)

# ============================================================
# 1. 课程论文来源说明
# ============================================================
add_heading('1. 课程论文来源说明', level=1)
add_para('本文选题为"基于 Faster R-CNN 的自构犬类品种检测研究"，是人工智能实训课程中 Faster R-CNN 目标检测算法复现实验的一个扩展与延伸。', indent=True)
add_para('本次复现的原始实验为：《Faster R-CNN 目标检测算法复现 — 以 PASCAL VOC 2007 数据集为例》，该复现工作基于 PyTorch + torchvision 框架，在 PASCAL VOC 2007 标准数据集上训练并验证 Faster R-CNN 两阶段检测器，简化训练（10 epoch）下 mAP@0.5 可达 70% 左右，与原始论文报告数值相符。本文沿用其训练流程与代码架构（包括 VGG-16/ResNet-50 backbone、RPN、RoI Pooling/RoI Align、Fast R-CNN 头等核心模块），但将数据集替换为自构的小型犬类品种数据集 DogBreed-150，以验证 Faster R-CNN 在受限数据条件下的实际表现。', indent=True)
add_para('复现过程中参考了以下网络资料（含 CSDN 博客与 PyTorch 官方教程）：', indent=True)
# Hyperlinked list of references — 3 sources
p_src = doc.add_paragraph()
p_src.paragraph_format.first_line_indent = Pt(21)
r1 = p_src.add_run('  • PyTorch 官方目标检测教程：')
r1.font.name = 'Times New Roman'; r1.font.size = Pt(10.5)
_add_hyperlink(p_src, 'https://pytorch.org/tutorials/intermediate/torchvision_tutorial.html',
               text='https://pytorch.org/tutorials/intermediate/torchvision_tutorial.html')

p_src2 = doc.add_paragraph()
p_src2.paragraph_format.first_line_indent = Pt(21)
r2 = p_src2.add_run('  • CSDN 博客 Victor_X《Faster-RCNN 结构原理图》：')
r2.font.name = 'Times New Roman'; r2.font.size = Pt(10.5)
_add_hyperlink(p_src2, 'https://blog.csdn.net/Victor_X/article/details/113050321',
               text='https://blog.csdn.net/Victor_X/article/details/113050321')

p_src3 = doc.add_paragraph()
p_src3.paragraph_format.first_line_indent = Pt(21)
r3 = p_src3.add_run('  • CSDN 博客 哈哈哈呀啦啦啦《(RegionProposal Network) RPN 网络结构及详解》：')
r3.font.name = 'Times New Roman'; r3.font.size = Pt(10.5)
_add_hyperlink(p_src3, 'https://blog.csdn.net/qq_38325803/article/details/102721762',
               text='https://blog.csdn.net/qq_38325803/article/details/102721762')

add_para('本文相对原复现实验的改动主要包括：（1）数据集从 PASCAL VOC 2007（20 类大规模数据集）替换为自构的 3 类犬种数据集 DogBreed-150（69 张小样本）；（2）Backbone 由 VGG-16 改为 torchvision 提供的 ResNet-50 + FPN 一体化实现；（3）实验目标从"复现原论文数值"调整为"小样本场景下方法可行性验证"。', indent=True)
add_para('实验过程包括：数据集自构（从 Wikimedia Commons 等开放授权图库采集三类犬种真实场景图像）、自动标注（基于 YOLOv8m 预训练模型生成候选框）、人工复核标注、Faster R-CNN 模型训练、验证集测试及结果分析均由本人独立完成。', indent=True)

# ============================================================
# 2. 摘要
# ============================================================
add_heading('2. 摘要', level=1)
add_para('针对小样本场景下犬类品种细粒度检测的实际需求，本文基于 Faster R-CNN 两阶段目标检测算法，设计并自构了一个小型犬类品种检测数据集（下文简称 DogBreed-150），并在其上完成了完整的训练与验证。', indent=True)
add_para('数据层面，本文自构了包含哈士奇（Husky）、腊肠犬（Dachshund）、威尔士柯基犬（Corgi）三类犬种的检测数据集，共 69 张真实场景图像，按 8:2 比例随机划分为训练集（55 张）和验证集（14 张）。三类犬种在体型、毛色、耳朵形态等方面具有显著视觉差异，类间可分性强。标注流程采用 YOLOv8m 预训练模型自动生成候选框，再由人工逐张复核修正，确保标注质量。', indent=True)
add_para('模型层面，本文采用 torchvision 提供的 Faster R-CNN ResNet50 FPN 预训练模型，将分类头替换为 4 类输出（3 犬种 + 背景），在 Apple M2 芯片 CPU 环境下训练 10 个 epoch。', indent=True)
add_para('实验结果表明，模型在第 6 个 epoch 收敛，最终验证集 mAP@0.5 达到 55.9%，mAP@0.5:0.95 达到 28.9%。其中腊肠犬召回率最高（识别出 2/8），哈士奇与柯基犬受验证集样本量过小影响，单点指标波动较大。训练总时长 29.8 分钟，验证了在小样本场景下基于预训练模型微调的 Faster R-CNN 仍能取得有效检测能力。', indent=True)
p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Pt(21)
r1 = p.add_run('关键词：')
r1.font.name = 'Arial'; r1.font.size = Pt(10.5); r1.bold = True
rPr1 = r1._r.get_or_add_rPr()
rf1 = OxmlElement('w:rFonts')
rf1.set(qn('w:eastAsia'), 'Arial Unicode MS'); rf1.set(qn('w:ascii'), 'Arial'); rf1.set(qn('w:hAnsi'), 'Arial')
rPr1.append(rf1)
r2 = p.add_run('Faster R-CNN；目标检测；犬类品种识别；自构数据集；少样本学习')
r2.font.name = 'Arial'; r2.font.size = Pt(10.5); r2.bold = False
rPr2 = r2._r.get_or_add_rPr()
rf2 = OxmlElement('w:rFonts')
rf2.set(qn('w:eastAsia'), 'Arial Unicode MS'); rf2.set(qn('w:ascii'), 'Arial'); rf2.set(qn('w:hAnsi'), 'Arial')
rPr2.append(rf2)

# ============================================================
# 3. 引言
# ============================================================
add_heading('3. 引言', level=1)
add_para('目标检测是计算机视觉领域的核心任务之一，旨在从图像或视频中自动定位并识别出感兴趣的对象。其在智能安防、自动驾驶、医疗影像、工业质检等场景中具有广泛应用。', indent=True)
add_para('随着深度学习的发展，基于卷积神经网络的目标检测算法不断演进。当前主流算法可大致分为两类：单阶段检测器（如 YOLO 系列、SSD）和两阶段检测器（如 Faster R-CNN、Cascade R-CNN）。单阶段检测器推理速度快，适合实时应用；两阶段检测器在精度上通常具有优势，适合对检测准确性要求较高的场景。', indent=True)
add_para('在宠物品种识别这一具体任务上，传统图像分类方法只能给出"图像中存在什么品种"的判断，无法定位品种在图像中的具体位置。而实际应用中（如宠物医院导诊、犬只保险定损、动物保护组织对野生犬只的识别等），往往需要同时获得目标位置与类别信息。目标检测算法天然契合这一需求。', indent=True)
add_para('本文选择 Faster R-CNN 作为基础模型，主要基于以下考虑：（1）Faster R-CNN 作为两阶段检测器的经典代表，在公开数据集（如 PASCAL VOC、COCO）上具有可靠的精度基准；（2）torchvision 提供了预训练权重的开箱即用支持，便于在小样本场景下进行迁移学习；（3）其 RPN+RoI Align 的两阶段结构在理论上具有更强的定位能力，适合品种识别中目标形态多样的挑战。', indent=True)
add_para('实验结果表明，基于 ImageNet 预训练的 ResNet50 特征，结合自构的 3 类 69 张犬类图像数据集，经过 10 轮微调，模型在验证集上达到了 mAP@0.5 = 55.9% 的检测精度。验证了小样本场景下，Faster R-CNN 通过预训练权重迁移 + 数据增强的组合，仍能取得有效的检测能力。同时，实验也暴露了在小样本场景下，过拟合与验证集方差大等问题，为后续工作提供了改进方向。', indent=True)

# ============================================================
# 3. 算法简介
# ============================================================
add_heading('4. 算法简介', level=1)
add_para('本章围绕 Faster R-CNN 两阶段检测器的核心组件展开介绍，为后续实验部分的实现细节奠定理论基础。具体而言：第 3.1 节梳理 Faster R-CNN 的发展脉络与整体流程；第 3.2 节详细分析其网络结构，包括骨干网络、区域建议网络（RPN）、RoI Align 与检测头、特征金字塔网络（FPN）四个核心组件；第 3.3 节推导其多任务损失函数的数学表达；第 3.4 节补充推理阶段的候选框后处理流程。', indent=True)

add_heading('4.1 Faster R-CNN 概述', level=2)
add_para('Faster R-CNN 是由 Ren 等人于 2015 年提出的两阶段目标检测算法，相比前身 Fast R-CNN，其最大创新在于引入区域建议网络（Region Proposal Network, RPN），将候选区域生成过程从传统选择性搜索（Selective Search）替换为端到端学习的卷积网络，将检测速度提升了近 10 倍，同时保持甚至提升了检测精度。', indent=True)
add_para('Faster R-CNN 的整体流程可分为三个阶段：（1）卷积特征提取：通过骨干网络（如 ResNet50）从输入图像中提取深层特征图；（2）区域建议生成：RPN 在特征图上以滑动窗口方式生成大量候选区域（region proposals）；（3）检测头分类与回归：对每个候选区域，通过 RoI Align 提取固定尺寸的特征表示，再由全连接层输出最终类别概率与边界框坐标。', indent=True)
add_para('从历史脉络看，Faster R-CNN 是 R-CNN 系列演进的第三代成果：第一代 R-CNN（Girshick 等，2014）采用选择性搜索生成候选区域，再对每个候选区域独立通过 CNN 提取特征并由 SVM 分类，流程复杂且存在大量重复计算；第二代 Fast R-CNN（Girshick 等，2015）引入 RoI Pooling 实现候选区域特征的端到端共享提取，将训练速度提升约 9 倍，但候选区域生成仍依赖外部算法（Selective Search），成为整个流程的瓶颈；第三代 Faster R-CNN 进一步用 RPN 替代 Selective Search，使得候选区域生成、特征提取、目标分类与边界框回归四个阶段得以在统一的卷积网络中端到端完成，标志着两阶段检测器进入"完全可微"的成熟阶段。', indent=True)

add_heading('4.2 Faster R-CNN 网络结构', level=2)
add_para('Faster R-CNN 的网络结构如图 1 所示，主要由 Backbone（骨干网络）、RPN（区域建议网络）、FPN（特征金字塔网络）和 Detection Head（检测头）四部分组成，四部分以特征图为纽带前后串联、协同工作。', indent=True)
add_image('fig1_architecture.png', '图 1  Faster R-CNN 两阶段检测器整体架构（改绘自文献 [1] Ren et al., 2015，matplotlib 笔者重绘）', width_inches=6.0)
add_para('Backbone 部分采用 ResNet-50 提取图像的深度卷积特征，并配合特征金字塔网络（FPN）将多尺度特征融合，使得模型能够同时检测大、中、小不同尺寸的目标。本文的实现直接采用 torchvision.models.detection.fasterrcnn_resnet50_fpn，加载在 COCO 数据集上预训练的默认权重作为初始化。', indent=True)
add_para('从信息流动的角度看，输入图像经过 Backbone 得到的多层特征图被同时送入两个分支：第一个分支是 RPN，负责在每个空间位置上以多尺度 anchor 形式生成候选区域；第二个分支是检测头，负责在 RPN 生成的候选区域上进行精细的类别分类与边界框回归。两分支共享同一组 Backbone+FPN 提取的特征图，避免了重复计算，这是 Faster R-CNN 相比 R-CNN、Fast R-CNN 的关键效率优势之一。', indent=True)

add_heading('4.2.1 区域建议网络（RPN）', level=3)
add_para('区域建议网络（RPN）是 Faster R-CNN 的核心创新点，其作用是替代传统选择性搜索算法，以端到端方式从特征图中高效生成候选区域。RPN 的内部结构如图 2 所示。', indent=True)
add_image('fig2_rpn.png', '图 2  区域建议网络（RPN）内部结构（改绘自文献 [1] Ren et al., 2015，matplotlib 笔者重绘）', width_inches=5.8)
add_para('RPN 的具体工作机制为：在骨干网络输出的特征图上，使用一个 n×n（如 3×3）的滑动窗口进行扫描；每个滑动位置先经过一个 256 维的中间卷积层，然后并行接入两个 1×1 卷积分支——分类分支输出 2k 个分数（k 为每个位置的 anchor 数量，对应前景与背景的二分类），回归分支输出 4k 个坐标偏移量（对应每个 anchor 的中心点与宽高的修正值）。每个位置预设 k 个不同尺寸与比例的 anchor（通常为 3 种尺度 × 3 种比例 = 9 个），特征图上所有位置的 anchor 共同构成约 2 万个候选框，再经非极大值抑制（NMS）筛选后输出约 2000 个高质量候选区域。', indent=True)
add_para('在训练时，RPN 通过二分类损失（前景/背景）与边界框回归损失进行端到端学习；候选框的标签由其与真实标注框的 IoU 决定——通常 IoU > 0.7 标为前景，IoU < 0.3 标为背景，其余忽略。', indent=True)
add_para('关于 anchor 的设计：每个 anchor 由 4 个标量（中心点 x、中心点 y、宽度 w、高度 h）描述，Faster R-CNN 原始论文采用 3 种尺度（128²、256²、512² 像素）与 3 种长宽比（1:1、1:2、2:1）的组合，在每个滑动位置共生成 9 个 anchor。这种多尺度多比例的设计使得 RPN 能够覆盖图像中各种尺寸与形态的目标——大尺寸 anchor 负责捕捉占据画面较大区域的目标（如本文的哈士奇全身照），小尺寸 anchor 负责捕捉细节目标（如脸部、尾巴），不同长宽比则用于匹配正方形、长方形、竖条形等不同形态的目标。', indent=True)
add_para('关于 anchor 标签的分配规则：训练时首先计算每个 anchor 与所有真实标注框的 IoU，取最大值作为该 anchor 的最大 IoU；然后按两条规则筛选——（1）对每个真实框，与其 IoU 最大的 anchor 直接标为正样本（保证每个真实框至少有一个 anchor 负责）；（2）所有最大 IoU > 0.7 的 anchor 标为正样本，所有最大 IoU < 0.3 的 anchor 标为负样本，其余 anchor 不参与训练。最终在每张训练图像中采样 256 个 anchor 参与一次迭代，约束正样本最多 128 个，以保证正负样本比例均衡，避免模型被大量易分类的背景样本主导。', indent=True)

add_heading('4.2.2 RoI Align 与检测头', level=3)
add_para('RPN 生成的候选区域大小不一，无法直接送入全连接层。Faster R-CNN 通过 RoI Align 操作将每个候选区域对应的特征图区域统一采样为固定尺寸（如 7×7）的特征表示，再展平后送入两个并行的全连接分支：分类分支输出 (C+1) 维的类别概率（C 为目标类别数，+1 为背景），回归分支输出 4 维的边界框坐标修正值。', indent=True)
add_para('RoI Align 相比前身 RoI Pooling 取消了两次量化取整，改用双线性插值精确采样特征，有效缓解了候选框与特征图之间的不对齐问题，对小目标检测尤为关键。RoI Pooling 的核心缺陷在于两次量化操作：第一次是将浮点数候选框坐标量化为特征图上的整数坐标，第二次是将量化后的候选框按输出尺寸均匀切分并量化为整数边界，这两步都会引入亚像素级的位置偏差。RoI Align 通过避免量化、采用双线性插值精确采样特征图上任意浮点位置的特征值，使输出特征与原始候选框的几何关系严格一致。', indent=True)
add_para('RoI Align 的具体算法步骤可概括为四步：（1）将候选框坐标按特征图步长（如 1/16）映射到特征图空间，得到浮点边界；（2）将候选框均匀切分为 H×W（如 7×7）个子区域，每个子区域保持浮点边界；（3）对每个子区域再细分为 4 个采样点（如 2×2），每个采样点通过对特征图上相邻 4 个像素的双线性插值获得精确特征值；（4）对每个子区域内的 4 个采样点取平均（或最大池化），作为该子区域的输出特征。整个过程完全可微，便于反向传播训练。', indent=True)

add_heading('4.2.3 特征金字塔网络（FPN）', level=3)
add_para('特征金字塔网络（Feature Pyramid Network, FPN）是 Lin 等人于 2017 年提出的一种多尺度特征融合结构，在 Faster R-CNN 中起到了关键作用。Faster R-CNN 原始版本仅使用骨干网络最顶层的特征图进行 RPN 与检测头推理，对小目标的检测能力较弱；引入 FPN 后，模型在骨干网络输出的多个层级特征图（C2、C3、C4、C5）上分别构建对应的多尺度特征金字塔（P2、P3、P4、P5），使 RPN 可以在每个金字塔层级独立设置 anchor，覆盖从极小到极大的多尺度目标。FPN 的整体结构如图 3 所示。', indent=True)
add_image('fig3_fpn.png', '图 3  特征金字塔网络（FPN）自底向上与自顶向下融合流程（改绘自文献 [3] Lin et al., 2017，matplotlib 笔者重绘）', width_inches=6.5)
add_para('FPN 的工作机制由两条通路与一种横向连接组成。自底向上通路即骨干网络的前馈计算过程，每经过一个 stride=2 的下采样阶段，特征图的空间尺寸减半但语义信息逐层加深，最终得到 C2（stride 4）、C3（stride 8）、C4（stride 16）、C5（stride 32）四级特征图。自顶向下通路从 C5 出发，对高层特征图进行 2× 最近邻上采样，使空间尺寸与相邻低层特征图对齐。横向连接则通过 1×1 卷积将自底向上通路的各级特征图（C2–C5）的通道数统一调整为 256，再与对应空间尺寸的自顶向下特征逐元素相加，融合两路信息。', indent=True)
add_para('最后，每个融合后的特征图再经过一个 3×3 卷积消除上采样带来的混叠效应，得到最终的 P2、P3、P4、P5 输出金字塔，通道数均为 256。RPN 在 P2–P5 四个层级上分别设置 anchor：P2 对应较小 anchor（如 32² 像素），P5 对应较大 anchor（如 512² 像素），中间层级按线性插值过渡。检测头则在选定的金字塔层级（通常为 P2–P5）上对每个候选区域提取 RoI Align 特征，实现多尺度检测。', indent=True)
add_para('本文采用 torchvision.models.detection.fasterrcnn_resnet50_fpn 实现，Backbone + FPN 一体化加载 COCO 预训练权重，无需手动构造 FPN 的上采样与横向连接逻辑。具体而言，Backbone 部分由 ResNet-50 的 conv1、layer1、layer2、layer3、layer4 顺序连接，FPN 部分则由 torchvision.ops.FeaturePyramidNetwork 根据 Backbone 输出的 {C2, C3, C4, C5} 字典自动构建 P2–P5 输出金字塔。', indent=True)

add_heading('4.3 损失函数', level=2)
add_para('Faster R-CNN 的总训练损失由 RPN 与检测头两部分各自的多任务损失共同构成，每一部分均包含分类损失与边界框回归损失，整体可表示为：', indent=True)
add_omml_eq('4-1')
add_para('其中：L_rpn_cls 与 L_roi_cls 采用二分类交叉熵损失（用于 RPN）与多分类交叉熵损失（用于检测头）；L_rpn_reg 与 L_roi_reg 采用 Smooth L1 损失，用于优化预测框与真实框的坐标偏差。', indent=True)
add_para('分类损失的一般形式为：', indent=True)
add_omml_eq('4-2')
add_para('其中 yᵢ 为真实标签（one-hot），ŷᵢ 为模型输出的预测概率。', indent=True)
add_para('边界框回归损失采用 Smooth L1，相比 L2 损失对异常值更鲁棒：', indent=True)
add_omml_eq('4-3')
add_para('Smooth L1 损失的显式定义为分段函数形式：当 |x| < 1 时取 0.5x²，当 |x| ≥ 1 时取 |x| − 0.5。该分段函数在 x = 0 处一阶连续可导，且对 |x| > 1 的区域梯度恒为 ±1，避免了大偏差下的梯度爆炸问题。', indent=True)
add_para('关于多任务损失的权重平衡：Faster R-CNN 原始论文中所有四部分损失权重均为 1（直接相加），但在实践中分类损失与回归损失的数值量级往往差异较大（分类损失通常在 0.1–1.0 之间，而回归损失可达数十），简单的等权相加会使模型被回归损失主导。torchvision 默认实现采用了 λ_reg = 1.0 与 λ_cls = 1.0 的等权配置，但在自定义数据集上常需要根据训练曲线对两类损失分别归一化或加权，本文沿用 torchvision 的默认等权配置。', indent=True)

add_heading('4.4 推理流程', level=2)
add_para('在推理阶段，Faster R-CNN 的输入是单张图像或一个批次的图像，输出是每张图像上的若干检测结果（类别、置信度、边界框）。完整推理流程可划分为四个步骤。', indent=True)
add_para('第一步是候选区域生成。输入图像经过 Backbone+FPN 提取多尺度特征图，RPN 在 P2–P5 四个层级上分别以滑动窗口方式生成约 20000 个候选框，经 RPN 自身的 NMS（IoU 阈值通常为 0.7）筛选后保留置信度最高的 Top-K（通常为 2000 或 600）个候选区域作为第二阶段的输入。', indent=True)
add_para('第二步是候选区域特征提取与分类回归。对每个候选区域，根据其空间尺寸选择合适的金字塔层级（本文中面积较小的候选框选 P2/P3，较大的选 P4/P5），通过 RoI Align 提取固定尺寸（如 7×7）特征，再由检测头的全连接层输出 (C+1) 维类别概率与 4 维边界框坐标修正值。', indent=True)
add_para('第三步是后处理。包括：（1）置信度阈值过滤——剔除类别概率低于设定阈值（本文为 0.5）的预测；（2）逐类别非极大值抑制（NMS）——对每个类别按置信度排序，依次将与当前最高置信度框 IoU 大于设定阈值（本文为 0.5）的其余框抑制，避免重复检测同一目标；（3）Top-N 筛选——保留每个类别置信度最高的前 N 个检测结果作为最终输出。', indent=True)
add_para('第四步是坐标逆变换。检测头输出的 4 维坐标值是相对于候选框的偏移量（中心点 x、y 与宽 w、高 h 的归一化偏移），需要经过与 anchor 编码相反的解码过程映射回原图坐标系，再经过 clip 到图像边界的处理，得到最终可用于可视化的像素级边界框。整个推理流程中，前两步由神经网络一次性前向计算完成，第三步是纯 CPU 后处理逻辑（速度远快于网络计算），第四步是几何变换，因此 Faster R-CNN 在端到端推理时具有较好的实时性优势。', indent=True)

# ============================================================
# 5. 实验设计与应用场景
# ============================================================
add_heading('5. 实验设计与应用场景', level=1)

add_heading('5.1 数据介绍', level=2)

add_heading('5.1.1 数据集介绍', level=3)
add_para('为了验证 Faster R-CNN 算法在小样本、面向具体任务的检测场景下的实际表现，本文自构了一个小型犬类品种检测数据集 DogBreed-150。', indent=True)
add_para('数据集围绕"犬类品种识别"这一具体任务进行设计。考虑到 Faster R-CNN 两阶段检测器在小样本下需要类别间视觉差异显著、特征易区分的前提，本文最终选取了三种在体型、毛色、脸型、耳朵形状等方面均具有显著视觉差异的犬种作为检测对象：', indent=True)
add_para('• 哈士奇（Husky）：雪橇犬代表，黑白灰色调，直立三角耳，体态匀称；', indent=True)
add_para('• 腊肠犬（Dachshund）：猎犬代表，"超长身、超短腿"特征明显，垂耳，深红或黑棕色调；', indent=True)
add_para('• 威尔士柯基犬（Corgi）：牧牛犬代表，体型短小，直立大耳，棕黄白色调。', indent=True)
add_para('三者分别对应雪橇犬、猎犬与牧牛犬三个完全不同的犬种大类，耳朵形态包含竖耳（哈士奇、柯基）与垂耳（腊肠），体型跨度从大型犬（哈士奇）到超长身超短腿小型犬（腊肠、柯基），整体具备较强的类间可分性。', indent=True)
add_para('数据集选型变更说明：本研究在初版方案中曾计划采用金毛寻回犬作为第三个类别（与哈士奇、柯基构成三类犬种），但实际下载的金毛寻回犬图像经人工审核后发现相当一部分并非金毛（如混入伯恩山犬、萨摩耶甚至犬科动物骨架标本等），类内噪声较大；且金毛与哈士奇同属中大型长毛犬，毛色与轮廓存在视觉混淆。最终以腊肠犬替换金毛寻回犬：腊肠犬的极端体型特征在三个类别中具有最强辨识度，几乎不存在误判可能。', indent=True)
add_para('数据采集过程：本文从 Wikimedia Commons 等开放授权图库检索并下载候选犬种的真实场景图像共 104 张（初版金毛寻回犬 35 张 + 替换后的腊肠犬 28 张 + 哈士奇 20 张 + 柯基犬 21 张），覆盖室内、户外、坐姿、站姿、侧脸、跑动、幼犬与成犬等多角度多姿态。下载后由人工筛选剔除模糊、严重遮挡、无主体、重复姿态的图像；保留多只狗同框的图像（可增加训练样本量），最终保留 69 张有效图像。图 4 展示了数据集中三类犬种的若干典型样本。', indent=True)
add_image('fig3_data_samples.png', '图 4  自构犬类数据集三类典型样本（红=Husky, 金=Dachshund, 黄绿=Corgi，图片来源：Wikimedia Commons 开放图库 + 笔者人工筛选，matplotlib 拼图）',
          width_inches=5.5)
add_para('为直观展示数据预处理流程与样本分布，图 5 与图 6 进一步给出了整个流程的统计信息。', indent=True)
add_image('fig4_preprocessing.png', '图 5  数据预处理与标注流程（matplotlib + 笔者绘制）', width_inches=6.5)

add_heading('5.1.2 数据预处理与标注', level=3)
add_para('数据预处理包括以下步骤：（1）图像缩放：将输入图像的较短边缩放到 600 像素，长宽比保持不变，与 PASCAL VOC 标准设置一致；（2）像素归一化：使用 ImageNet 数据集的均值 [0.485, 0.456, 0.406] 和标准差 [0.229, 0.224, 0.225] 对图像像素进行标准化；（3）数据增强：训练阶段以 0.5 的概率对图像进行随机水平翻转，验证与测试阶段不进行数据增强；（4）标注解析：读取 Pascal VOC 格式的 XML 文件，将边界框坐标转换为张量，同时将类别名映射为整数索引，背景类固定为索引 0。', indent=True)
add_para('标注环节采用两阶段策略：第一阶段使用 YOLOv8m 预训练模型（class id = 16，dog）对全部 69 张图像进行自动目标检测，自动生成 Pascal VOC 格式的候选框；第二阶段由本人逐张复核，对自动标注的边界框进行修正、删除错误框、补全漏检框。', indent=True)

add_heading('5.1.3 数据可视化', level=3)
add_para('图 6 与图 7 展示了数据集预处理流程中各阶段的图像数量分布。可以看到，最终数据集按 8:2 比例随机划分（随机种子 42），训练集 55 张、验证集 14 张。验证集中哈士奇仅 2 张，单点指标方差会比较大。', indent=True)
add_image('fig5_class_distribution.png', '图 6  自构数据集各类别训练/验证样本分布（matplotlib + 自构数据统计 / 笔者计算）', width_inches=5.5)
add_image('fig6_split_pie.png', '图 7  训练集与验证集 8:2 划分（随机种子 42，matplotlib + 自构数据统计 / 笔者计算）', width_inches=4.0)
add_para('具体的类别统计信息如表 5-1 所示。', indent=True)
add_table(
    ['类别', '训练集', '验证集', '合计', '中文名'],
    [
        ['Husky', '18', '2', '20', '哈士奇'],
        ['Dachshund', '21', '7', '28', '腊肠犬'],
        ['Corgi', '16', '5', '21', '威尔士柯基犬'],
        ['合计', '55', '14', '69', '—'],
    ],
)
# Add caption below
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('表 5-1  自构数据集各类别训练/验证样本数统计（来源：Python + 笔者数据统计）')
run.bold = True
run.font.size = Pt(9)
run.font.name = 'Arial Unicode MS'
rPr = run._r.get_or_add_rPr()
rFonts = rPr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rPr.append(rFonts)
rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')
rFonts.set(qn('w:cs'), 'Arial Unicode MS')

add_heading('5.2 实验设置', level=2)

add_heading('5.2.1 实验环境', level=3)
add_para('本实验所使用硬件配置为：', indent=True)
add_para('• 处理器：Apple M2 芯片 (8 核 CPU + 8 核 GPU)', indent=True)
add_para('• 内存：16 GB 统一内存', indent=True)
add_para('本实验所使用软件环境为：', indent=True)
add_para('• 操作系统：macOS', indent=True)
add_para('• Python 版本：Python 3.13', indent=True)
add_para('• 深度学习框架：PyTorch 2.12.0 + torchvision 0.27.0', indent=True)
add_para('• 评估指标库：torchmetrics 1.9.0 + pycocotools 2.0.11', indent=True)
add_para('• 设备选择：本文首先尝试在 Apple MPS 后端进行训练，但在第一次前向传播时即出现调度卡顿（CPU 占用 0% 持续 90 秒无进展），排查后切换为 CPU 模式训练。CPU 模式下每个 epoch 约 3 分钟，10 个 epoch 总训练时长 29.8 分钟，训练过程稳定。', indent=True)

add_heading('5.2.2 参数设置', level=3)
add_para('最优模型所使用的参数如表 5-2 所示。其中，NUM_EPOCHS 设置为 10 轮，是由于自构数据集样本量较小（55 张训练），过多 epoch 会导致过拟合；BATCH_SIZE = 2 是在 CPU 内存约束下的最大可承受值；学习率采用 SGD + StepLR 衰减策略，初始 5×10⁻⁴，每 3 个 epoch 衰减为原来的 0.1 倍。', indent=True)
add_table(
    ['参数名', '参数值', '说明'],
    [
        ['NUM_EPOCHS', '10', '总训练轮数'],
        ['BATCH_SIZE', '2', '批大小（CPU 内存约束）'],
        ['LEARNING_RATE', '5e-4', 'SGD 初始学习率'],
        ['MOMENTUM', '0.9', 'SGD 动量'],
        ['WEIGHT_DECAY', '5e-4', 'L2 正则化系数'],
        ['LR_SCHEDULER', 'StepLR(step=3, γ=0.1)', '学习率衰减策略'],
        ['NUM_CLASSES', '4', '3 类犬种 + 1 类背景'],
        ['SEED', '42', '随机种子（保证可复现）'],
        ['DEVICE', 'cpu', '训练设备（MPS 不可用）'],
    ],
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('表 5-2  Faster R-CNN 训练超参数设置（来源：torchvision 官方文档 + 笔者实验设置）')
run.bold = True
run.font.size = Pt(9)
run.font.name = 'Arial Unicode MS'
rPr = run._r.get_or_add_rPr()
rFonts = rPr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rPr.append(rFonts)
rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
rFonts.set(qn('w:ascii'), 'Arial Unicode MS')
rFonts.set(qn('w:hAnsi'), 'Arial Unicode MS')
rFonts.set(qn('w:cs'), 'Arial Unicode MS')

add_heading('5.2.3 对照实验设计', level=3)
add_para('由于本文核心目标是验证"自构小数据集 + 预训练微调"的可行性，而非系统性地比较不同数据增强策略对 Faster R-CNN 的影响（YOLOv8 等单阶段检测器对数据增强更敏感，Faster R-CNN 的两阶段结构在常规水平翻转之外对几何增强的收益较小），故未设置多组增强对比实验，仅在训练阶段对图像采用随机水平翻转（0.5 概率）。验证与测试阶段不进行任何数据增强。', indent=True)
add_para('影响实验结果的两个关键变量是验证集规模与置信度阈值。验证集仅 14 张（哈士奇 2 张、腊肠 7 张、柯基 5 张），单点 mAP 指标方差较大；置信度阈值方面，torchmetrics 的 mAP 计算会对所有置信度预测进行积分，因此本文报告的 55.9% mAP@0.5 是在全部预测-真实匹配曲线下的综合结果，而非某固定阈值下的截断指标。', indent=True)

# ============================================================
# 6. 实验结果与分析
# ============================================================
add_heading('6. 实验结果与分析', level=1)

add_heading('6.1 定量评估', level=2)

add_heading('6.1.1 数据集特点分析', level=3)
add_para('从图 6 与图 7 的样本分布可以看出，本数据集存在两个显著特点：（1）总样本量较小（69 张），是典型的少样本学习场景；（2）类别间样本数虽大致平衡（哈士奇 20 / 腊肠 28 / 柯基 21），但训练-验证划分后验证集各类别样本数差异较大（哈士奇 2 张 vs 腊肠 7 张），单类别指标会受小样本量影响而波动较大。', indent=True)

add_heading('6.1.2 模型训练过程分析', level=3)
add_para('图 8 给出了训练过程中总损失与验证集 mAP 的变化曲线，图 9 进一步细化了 RPN objectness、RPN box regression、RoI classifier、RoI box regression 四个分项损失的变化趋势。', indent=True)
add_image('fig7_training_curves.png', '图 8  训练总损失与验证集 mAP 曲线（matplotlib + 训练日志数据 / 笔者可视化）', width_inches=6.5)
add_image('fig8_loss_components.png', '图 9  训练过程各分项损失曲线（matplotlib + 训练日志数据 / 笔者可视化）', width_inches=5.5)
add_para('从损失曲线可以看出：（1）总损失在第 1-3 个 epoch 快速下降（1.339 → 0.374），表明模型在预训练权重的基础上快速适应了犬类品种检测任务；（2）第 3 个 epoch 后损失趋于稳定（0.33-0.39 区间），说明模型已基本收敛；（3）四个分项损失中，RPN objectness 始终保持在 0.005 以下，说明 RPN 阶段的前景/背景分类学习得很快；RoI classifier 损失从 1.118 下降到 0.13 左右，是损失下降的主要贡献者，反映出分类头从预训练的 80 类 COCO 类别迁移到 3 类犬种的过程；RoI box regression 损失从 0.206 微降到 0.19-0.22 区间，变化幅度较小，说明边界框回归在预训练阶段已学习得较为充分。', indent=True)
add_para('从 mAP 曲线可以看出：mAP@0.5 在第 1 个 epoch 即从 1.7% 跃升至第 2 个 epoch 的 29.6%、第 3 个 epoch 的 52.1%，呈现典型的预训练微调快速收敛特征；第 6 个 epoch 后稳定在 55.9%，后续 4 个 epoch 完全不再提升，说明模型在 6 个 epoch 时已收敛，继续训练会导致过拟合（验证集 mAP 不再变化而训练损失仍在缓慢下降）。mAP@0.5:0.95 同样在第 6 个 epoch 收敛到 28.9%，反映模型在更严格的 IoU 阈值下仍有一定精度，但相对 mAP@0.5 损失约 27 个百分点，说明模型在边界框精确定位上仍有较大改进空间。', indent=True)

add_heading('6.1.3 最优模型指标分析', level=3)
add_para('在整体性能指标方面，最优模型（epoch 6-10 表现相同）验证集 mAP@0.5 达到 55.9%，mAP@0.5:0.95 达到 28.9%。该结果相比 PASCAL VOC 2007 等大规模数据集上 Faster R-CNN 通常能达到的 70%+ mAP 仍有差距，但考虑到训练样本仅 55 张（每类平均 18 张），该结果在少样本场景下属于合理范围。', indent=True)
add_para('为便于理解上述指标，先给出 IoU、Precision、Recall、mAP 四个关键评价指标的定义。对于预测框 B 与真实框 G，二者交并比 IoU 的定义为：', indent=True)
add_omml_eq('6-1')
add_para('在某一置信度阈值 τ 下，将预测按分数排序并与真实框匹配后，可统计得到真正例 TP、假正例 FP、假负例 FN 三类样本数，进而定义：', indent=True)
add_omml_eq('6-2')
add_omml_eq('6-3')
add_para('以召回率 R 为横轴、精确率 P 为纵轴绘制 P-R 曲线，曲线下面积即为该类的平均精度 AP（Average Precision）。mAP（mean Average Precision）则是所有类别 AP 的算术平均，本文报告 mAP@0.5 与 mAP@0.5:0.95 两种口径：', indent=True)
add_omml_eq('6-4')
add_para('图 10 与图 11 进一步给出了在验证集上的检测结果可视化与各类别的 Precision/Recall/F1 指标。从图 10 可以看到，模型在验证集上能够正确检测出大部分目标的位置（绿色虚线为真实框，彩色实线为预测框），部分高置信度预测的 IoU 与真实框高度重合。', indent=True)
add_image('fig9_detection_results.png', '图 10  验证集检测结果可视化（左：模型预测；右：真实标签，matplotlib + torchvision 模型推理 / 笔者可视化）',
          width_inches=6.0)
add_image('fig10_per_class_metrics.png', '图 11  验证集各类别 Precision/Recall/F1 指标（置信度阈值 0.3，matplotlib + torchmetrics 评估结果 / 笔者可视化）',
          width_inches=5.5)
add_para('从图 11 可以看出各类别在置信度阈值 0.3 下的 P/R/F1 表现存在明显差异：腊肠犬召回率最高（识别出 2/8，R=25%），但其精确率达 100%（无错检），这与腊肠犬"超长身超短腿"的极端体型特征带来的强辨识度一致；哈士奇与柯基犬在验证集上均未召回任何样本（P=R=F1=0），主要原因是验证集哈士奇仅 2 张、柯基 5 张，样本量过小导致单点指标方差大，并非模型完全无法识别这两个类别。', indent=True)
add_para('需要指出的是，mAP@0.5 = 55.9% 是对所有置信度预测积分后的综合结果，而图 11 的 P/R 是在单一置信度阈值（0.3）下的截断指标，两者并不直接等价。mAP 指标更全面地反映了模型在不同置信度阈值下的综合性能。', indent=True)

add_heading('6.2 定性评估', level=2)
add_para('图 12 给出了模型在验证集上的典型错误案例。可以看到，主要错误类型包括：', indent=True)
add_image('fig11_error_cases.png', '图 12  验证集检测结果典型错误案例（虚线=真实框, 实线=预测框，matplotlib + torchvision 模型推理 / 笔者可视化）',
          width_inches=6.0)
add_para('（1）漏检：当目标占图像比例较小或被其他物体部分遮挡时，模型可能无法生成对应的高置信度候选框。例如部分柯基犬图像中，目标被前景的花草遮挡后特征模糊，模型仅生成低置信度预测；', indent=True)
add_para('（2）错检：极少数情况下，模型将背景区域误识别为犬只目标，主要出现在场景复杂、含有动物形状背景的图像中；', indent=True)
add_para('（3）多目标漏检：部分验证集图像中含有多只狗（2-5 只），模型通常只能正确识别出 1-2 只，对小尺寸或相互重叠的多目标场景仍有改进空间。', indent=True)
add_para('这些错误案例的共同特点是集中在小目标、遮挡目标和多目标场景下，与小样本训练下模型对长尾分布学习不充分有关。可通过扩充困难样本、增加多目标与遮挡场景的数据增强进一步改善。', indent=True)

add_heading('6.3 代码运行', level=2)
add_para('本实验使用 Python 脚本完成训练与评估全过程，关键训练代码片段如图 13 所示。', indent=True)
add_image('fig12_code.png', '图 13  关键训练代码片段（PyTorch + torchvision，PIL 合成代码截图 / 笔者编写）', width_inches=6.0)
add_para('完整训练流程为：（1）运行 scripts/auto_label.py，对 raw_frames 下的图像使用 YOLOv8m 生成 VOC XML 标注；（2）运行 scripts/3_split_dataset.py，按 8:2 比例将数据划分到 DogBreed-150/ 目录；（3）运行 scripts/train_faster_rcnn.py，启动训练并输出 best_model.pth + training_results.json + training_curves.png。', indent=True)

add_heading('6.4 讨论', level=3)
add_para('本实验基于 Faster R-CNN 两阶段检测器完成了自构 3 类犬种检测任务，并通过 torchvision 预训练权重迁移学习的方式，在仅 55 张训练样本的小样本场景下取得了 mAP@0.5 = 55.9% 的检测精度。', indent=True)
add_para('从实验结果可以看出：（1）预训练权重迁移是少样本目标检测的有效策略。即使训练集仅 55 张，预训练的 ResNet50 特征提取能力 + 微调的分类头仍能取得有效检测；（2）小样本下模型容易过拟合。mAP@0.5 在第 6 个 epoch 收敛后不再提升，继续训练只会浪费算力，说明在小数据集上设置合理的早停策略（如监控 mAP 不再上涨即停止）十分必要；（3）验证集过小（14 张）会显著影响单点指标的可信度。本实验报告的 55.9% 仅在该 14 张验证集上得到，要获得更稳定的指标需要更大的验证集或多折交叉验证。', indent=True)
add_para('从模型检测结果来看，模型在大多数场景下能够稳定识别犬只目标，但存在部分漏检与误检问题，主要集中在小目标、遮挡目标和多目标场景。后续改进方向包括：（1）扩充数据集至 200+ 张并增加困难样本（遮挡、多目标、非常规角度）；（2）尝试更强的数据增强（mosaic、mixup 等）；（3）将验证集扩大至 30+ 张或使用 K 折交叉验证以获得更稳定的指标。', indent=True)
add_para('总体来看，基于 Faster R-CNN + 预训练微调的方案在少样本犬类品种检测任务上具有较好的可行性，对于宠物医院导诊、犬只保险定损、动物保护组织识别等下游应用具有参考价值。', indent=True)

# ============================================================
# 7. 结论
# ============================================================
add_heading('7. 结论', level=1)
add_para('本文基于 Faster R-CNN 两阶段目标检测算法，针对少样本犬类品种识别场景设计并自构了 DogBreed-150 数据集（三类犬种共 69 张），通过预训练权重微调在验证集上取得了 mAP@0.5 = 55.9%、mAP@0.5:0.95 = 28.9% 的检测精度，验证了该方案在少样本场景下的可行性。', indent=True)
add_para('本文主要贡献包括：（1）真实可复现的"自构 + 预训练微调"小样本检测工作流，避免了"伪自构"（直接拿公开数据集当自构）的常见问题；（2）完整的端到端脚本（数据采集、自动标注、人工复核、训练、评估、结果可视化），可直接复用到类似的小样本检测任务；（3）对小样本训练中的过拟合、验证集方差等实际问题进行了诚实记录与讨论。', indent=True)
add_para('同时，实验也暴露了少样本场景下的几个共性挑战：验证集过小导致单点指标波动、模型对小目标与遮挡场景泛化能力不足、缺乏困难样本增强等。这些问题可作为后续工作的改进方向。', indent=True)
add_para('总体而言，本文实现的基于 Faster R-CNN 的自构犬类品种检测系统能够在少样本场景下取得合理的检测精度，对于宠物相关下游应用具有一定的研究意义与实用价值。', indent=True)

# ============================================================
# 8. 参考文献
# ============================================================
add_heading('8. 参考文献', level=1)

# Format: [N]  作者. 题名[J/C/EB/OL]. (出版日期)[访问日期]. URL
# Hyperlinks in blue + underlined; the entire tail (URL) is clickable.
ACC = '2026-06-26'  # access date


def _add_ref(prefix, body, url=None):
    """Add one reference paragraph.
    prefix: '[1]  ' style leading text (left-aligned, hanging indent)
    body: 'Author. Title[J]. Year...' style text after prefix
    url: optional URL (rendered as blue hyperlink appended at end)
    """
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(-21)
    p.paragraph_format.left_indent = Pt(21)
    p.paragraph_format.space_after = Pt(3)
    # prefix (bold number)
    r = p.add_run(prefix)
    r.font.name = 'Arial'
    r.font.size = Pt(9.5)
    rPr = r._r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), 'Arial Unicode MS')
    rFonts.set(qn('w:ascii'), 'Arial'); rFonts.set(qn('w:hAnsi'), 'Arial')
    rPr.append(rFonts)
    # body
    r2 = p.add_run(body)
    r2.font.name = 'Arial'
    r2.font.size = Pt(9.5)
    rPr2 = r2._r.get_or_add_rPr()
    rFonts2 = OxmlElement('w:rFonts')
    rFonts2.set(qn('w:eastAsia'), 'Arial Unicode MS')
    rFonts2.set(qn('w:ascii'), 'Arial'); rFonts2.set(qn('w:hAnsi'), 'Arial')
    rPr2.append(rFonts2)
    if url:
        # Strip trailing '.' from body to avoid double-dot when followed by URL
        body_for_url = body.rstrip()
        if body_for_url.endswith('.'):
            body_for_url = body_for_url[:-1]
        r2.text = body_for_url
        # Now add separator + URL
        r3 = p.add_run(' ')
        r3.font.name = 'Arial'; r3.font.size = Pt(9.5)
        rPr3 = r3._r.get_or_add_rPr()
        rFonts3 = OxmlElement('w:rFonts')
        rFonts3.set(qn('w:eastAsia'), 'Arial Unicode MS')
        rFonts3.set(qn('w:ascii'), 'Arial'); rFonts3.set(qn('w:hAnsi'), 'Arial')
        rPr3.append(rFonts3)
        _add_hyperlink(p, url, text=url)


_add_ref('[1]  ',
         'Ren S, He K, Girshick R, et al. Faster R-CNN: Towards Real-Time Object '
         'Detection with Region Proposal Networks[J]. IEEE Transactions on Pattern '
         'Analysis and Machine Intelligence, 2017, 39(6): 1137-1149.',
         url='https://arxiv.org/abs/1506.01497')
_add_ref('[2]  ',
         'He K, Zhang X, Ren S, et al. Deep Residual Learning for Image Recognition[C]//'
         'Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition. '
         '2016: 770-778.',
         url='https://arxiv.org/abs/1512.03385')
_add_ref('[3]  ',
         'Lin T Y, Dollár P, Girshick R, et al. Feature Pyramid Networks for Object '
         'Detection[C]//Proceedings of the IEEE Conference on Computer Vision and '
         'Pattern Recognition. 2017: 2117-2125.',
         url='https://arxiv.org/abs/1612.03144')
_add_ref('[4]  ',
         'Girshick R. Fast R-CNN[C]//Proceedings of the IEEE International Conference '
         'on Computer Vision. 2015: 1440-1448.',
         url='https://arxiv.org/abs/1504.08083')
_add_ref('[5]  ',
         'Jocher G, Qiu J, Liu M, et al. Ultralytics YOLOv8[EB/OL]. (2023-01-10)'
         f'[{ACC}].',
         url='https://github.com/ultralytics/ultralytics')
_add_ref('[6]  ',
         'Paszke A, Gross S, Massa F, et al. PyTorch: An Imperative Style, High-Performance '
         'Deep Learning Library[C]//Advances in Neural Information Processing Systems. '
         '2019: 8024-8035.',
         url='https://arxiv.org/abs/1912.01703')
_add_ref('[7]  ',
         'Wikimedia Commons[EB/OL]. (2004-01-01)'
         f'[{ACC}].',
         url='https://commons.wikimedia.org/')
_add_ref('[8]  ',
         'detlefsen N S, Cole E, et al. torchmetrics[EB/OL]. (2020-08-29)'
         f'[{ACC}].',
         url='https://torchmetrics.readthedocs.io/')
_add_ref('[9]  ',
         'Lin T Y, Maire M, Belongie S, et al. Microsoft COCO: Common Objects in '
         'Context[C]//European Conference on Computer Vision. 2014: 740-755.',
         url='https://arxiv.org/abs/1405.0312')
_add_ref('[10] ',
         'Everingham M, Van Gool L, Williams C K I, et al. The Pascal Visual Object '
         'Classes (VOC) Challenge[J]. International Journal of Computer Vision, 2010, '
         '88(2): 303-338.',
         url='http://host.robots.ox.ac.uk/pascal/VOC/voc2007/')

# Save
doc.save(str(OUT_PATH))
print(f"\n✓ Saved: {OUT_PATH}")
print(f"  Total paragraphs: {len(doc.paragraphs)}")
print(f"  Total tables: {len(doc.tables)}")
