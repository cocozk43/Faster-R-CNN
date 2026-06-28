"""OMML (Office Math Markup Language) helper functions for python-docx.

Build Word equations as real OMML elements (not images). These render natively
in Word and LibreOffice, are searchable/editable, and don't require mathtext.

Usage:
    from omml_helpers import V, T, SUP, SUB, SUBSUP, FRAC, SUM, INT, PAREN, BRACKET, ABS, BAR, add_omath
    inner = ''.join([V('L'), T(' = '), SUBSUP(V('L'), T('rpn'), T('cls'))])
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_omath(p, inner)
"""

from lxml import etree

M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

# Single-letter + Greek lowercase = variables (italic)
_GREEK_LOWER = set('αβγδεζηθικλμνξοπρστυφχψω')


def _esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def T(text, italic=False):
    """Plain text run inside OMML.

    Use T() for multi-letter names (IoU, AP, TP, cls, rpn, smooth, log),
    numbers, and operators. For single-letter variables prefer V().
    """
    italic_xml = '<m:scr m:val="italic"/>' if italic else ''
    return (
        f'<m:r>'
        f'<m:rPr>'
        f'<m:rFonts m:ascii="Cambria Math" m:hAnsi="Cambria Math" m:eastAsia="Cambria Math"/>'
        f'{italic_xml}'
        f'</m:rPr>'
        f'<m:t xml:space="preserve">{_esc(text)}</m:t>'
        f'</m:r>'
    )


def V(text):
    """Variable — italic if single Latin letter or Greek lower, else roman."""
    if len(text) == 1 and (text.isalpha() or text in _GREEK_LOWER):
        return T(text, italic=True)
    return T(text)


def SUP(base, sup):
    return f'<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>'


def SUB(base, sub):
    return f'<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>'


def SUBSUP(base, sub='', sup=''):
    """Sub-and-superscript. Skip missing pieces."""
    sub_xml = f'<m:sub>{sub}</m:sub>' if sub else ''
    sup_xml = f'<m:sup>{sup}</m:sup>' if sup else ''
    if sub_xml and sup_xml:
        return f'<m:sSubSup><m:e>{base}</m:e>{sub_xml}{sup_xml}</m:sSubSup>'
    if sup_xml:
        return f'<m:sSup><m:e>{base}</m:e>{sup_xml}</m:sSup>'
    if sub_xml:
        return f'<m:sSub><m:e>{base}</m:e>{sub_xml}</m:sSub>'
    return base


def FRAC(num, den):
    return f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'


def NARY(chr, sub=None, sup=None, body=''):
    """N-ary operator (sum, integral, etc). chr is the operator character.

    NOTE: LibreOffice's Math engine has a bug rendering <m:nary> bodies
    for ∑ (sum) — body always shows as box. Integrals (∫) work fine.
    To stay compatible with both Word and LibreOffice, prefer SUM2() for
    sums and use NARY() directly only for integrals.
    """
    sub_xml = f'<m:sub>{sub}</m:sub>' if sub else ''
    sup_xml = f'<m:sup>{sup}</m:sup>' if sup else ''
    return f'<m:nary><m:naryPr><m:chr m:val="{chr}"/></m:naryPr>{sub_xml}{sup_xml}<m:e>{body}</m:e></m:nary>'


def SUM(sub=None, sup=None, body=''):
    """Sum — uses sSub(Σ, ...) instead of m:nary to bypass LibreOffice bug."""
    sigma = T('Σ')
    sub_xml = f'<m:sSub><m:e>{sigma}</m:e><m:sub>{sub}</m:sub></m:sSub>'
    if sup:
        # Convert sSub to sSubSup
        sub_xml = f'<m:sSubSup><m:e>{sigma}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>'
    return sub_xml + body


def INT(sub=None, sup=None, body=''):
    """Integral — m:nary works in LibreOffice for ∫."""
    return NARY('∫', sub=sub, sup=sup, body=body)


def DELIM(left, right, content):
    """Delimiters (parens, brackets, absolute value)."""
    return (
        f'<m:d>'
        f'<m:dPr>'
        f'<m:begChr m:val="{left}"/>'
        f'<m:endChr m:val="{right}"/>'
        f'</m:dPr>'
        f'<m:e>{content}</m:e>'
        f'</m:d>'
    )


def PAREN(content):
    return DELIM('(', ')', content)


def BRACKET(content):
    return DELIM('[', ']', content)


def ABS(content):
    return DELIM('|', '|', content)


def BAR(content):
    """Overline (for ŷ vector/hats)."""
    return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{content}</m:e></m:bar>'


def make_omath(inner):
    """Wrap inner XML with <m:oMath> and namespace declarations."""
    return (
        f'<m:oMath xmlns:m="{M_NS}" xmlns:w="{W_NS}">'
        f'{inner}'
        f'</m:oMath>'
    )


def add_omath(paragraph, inner):
    """Add an OMML equation to a paragraph (inline math)."""
    elem = etree.fromstring(make_omath(inner))
    paragraph._p.append(elem)


# ====================================================================
# The 7 equations from the paper, pre-built as OMML strings
# ====================================================================

def eq_3_1():
    """ℒ = ℒ_rpn^cls + ℒ_rpn^reg + ℒ_roi^cls + ℒ_roi^reg"""
    L = V('L')
    parts = [
        L, T(' = '),
        SUBSUP(L, T('rpn'), T('cls')), T(' + '),
        SUBSUP(L, T('rpn'), T('reg')), T(' + '),
        SUBSUP(L, T('roi'), T('cls')), T(' + '),
        SUBSUP(L, T('roi'), T('reg')),
    ]
    return ''.join(parts)


def eq_3_2():
    """ℒ_cls(y, ŷ) = -Σᵢ [yᵢ log ŷᵢ + (1-yᵢ) log(1-ŷᵢ)]

    Uses literal "[" / "]" / "(" / ")" text characters inside the Σ body to keep
    the OMML nesting depth ≤ 1 inside <m:nary><m:e>... LibreOffice's Math engine
    cannot render deeply nested structures inside n-ary body. Word handles it
    natively either way; this version is compatible with both.
    """
    L = V('L')
    y = V('y')
    yhat = BAR(y)
    i = V('i')
    yi = SUB(y, i)
    yhi = SUB(yhat, i)
    one = T('1')

    # SUM body — flat structure (only runs + sSubs, no OMML delimiters)
    sum_body = ''.join([
        T('['),
        yi, T(' log '), yhi,
        T(' + '),
        T('('), one, T(' − '), yi, T(')'),
        T(' log '),
        T('('), one, T(' − '), yhi, T(')'),
        T(']'),
    ])
    sum_part = SUM(sub=i, body=sum_body)

    # Left side
    left = ''.join([
        SUBSUP(L, T('cls'), ''),
        T('('), y, T(', '), yhat, T(')'),
    ])

    return ''.join([left, T(' = '), T('−'), sum_part])


def eq_3_3():
    """ℒ_reg(t, t*) = Σᵢ smooth_{L1}(tᵢ - tᵢ*)

    Uses literal "(" / ")" + sibling sub rather than nested sSub-in-sSub or
    OMML paren delimiter inside Σ body. See eq_3_2 docstring for rationale.
    """
    L = V('L')
    tvar = V('t')
    tstar = SUP(V('t'), T('*'))
    i = V('i')
    smooth = T('smooth')

    # SUM body — "smooth L_1 (t_i - t_i*)" as flat siblings
    sum_body = ''.join([
        smooth, T(' '),
        SUB(T('L'), T('1')),
        T('('),
        SUB(tvar, i), T(' − '), SUB(tstar, i),
        T(')'),
    ])
    sum_part = SUM(sub=i, body=sum_body)

    left = ''.join([
        SUBSUP(L, T('reg'), ''),
        PAREN(tvar + T(', ') + tstar),
    ])

    return ''.join([left, T(' = '), sum_part])


def eq_5_1():
    """IoU(B, G) = |B ∩ G| / |B ∪ G|"""
    B = V('B')
    G = V('G')

    inter = ABS(B + T(' ∩ ') + G)
    union = ABS(B + T(' ∪ ') + G)
    rhs = FRAC(inter, union)

    left = ''.join([T('IoU'), PAREN(B + T(', ') + G)])
    return ''.join([left, T(' = '), rhs])


def eq_5_2():
    """Precision(τ) = TP / (TP + FP)"""
    tau = V('τ')
    TP = T('TP')
    FP = T('FP')

    rhs = FRAC(TP, PAREN(TP + T(' + ') + FP))
    left = ''.join([T('Precision'), PAREN(tau)])
    return ''.join([left, T(' = '), rhs])


def eq_5_3():
    """Recall(τ) = TP / (TP + FN)"""
    tau = V('τ')
    TP = T('TP')
    FN = T('FN')

    rhs = FRAC(TP, PAREN(TP + T(' + ') + FN))
    left = ''.join([T('Recall'), PAREN(tau)])
    return ''.join([left, T(' = '), rhs])


def eq_5_4():
    """AP_c = ∫₀¹ P_c(R) dR, mAP = (1/C) Σ_{c=1}^C AP_c"""
    P = V('P')
    R = V('R')
    C = V('C')
    c = V('c')
    AP = T('AP')

    AP_c = SUB(AP, c)
    P_c = SUB(P, c)

    # AP_c = ∫₀¹ P_c(R) dR
    integral = INT(sub=T('0'), sup=T('1'),
                   body=''.join([P_c, PAREN(R), T(' d'), R]))
    eq1 = ''.join([AP_c, T(' = '), integral])

    # mAP = (1/C) Σ_{c=1}^C AP_c
    sum_lim = ''.join([c, T(' = '), T('1')])
    sum_part = SUM(sub=sum_lim, sup=C, body=AP_c)
    rhs2 = ''.join([PAREN(FRAC(T('1'), C)), sum_part])
    eq2 = ''.join([T('mAP'), T(' = '), rhs2])

    return ''.join([eq1, T(', '), eq2])


# Convenience: dictionary of all equations by label
EQUATIONS = {
    '4-1': eq_3_1(),
    '4-2': eq_3_2(),
    '4-3': eq_3_3(),
    '6-1': eq_5_1(),
    '6-2': eq_5_2(),
    '6-3': eq_5_3(),
    '6-4': eq_5_4(),
}