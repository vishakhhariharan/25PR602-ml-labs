"""Slide-building kit reproducing the 'Open Defense' deck design in its original crimson palette (python-pptx)."""
import math
import re
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.util import Emu, Inches, Pt

# ------------------------------------------------------------------ palette (the template's own crimson)
PRIMARY = "A7103D"       # title bar, title panel, dividers
SIDEBAR = "6E0F25"       # sidebar background (darker shade, as in the template)
SIDE_TXT = "F3D3DB"      # sidebar text
SUBTLE = "F5C6D2"        # section label on title bar, divider subtitle
TINT = "F7E1E7"          # takeaway band / table banding
ACCENT = "E9A23B"        # amber: line badges, kicker, highlights
TEXT = "262626"
MUTED = "6B6B6B"
CODE_BG = "2B1E23"
CODE_TXT = "F0E8EA"
CODE_NUM = "8E7078"
C_KEY = "F2C46D"
C_STR = "A8D5A2"
C_COM = "B79AA2"
C_NUM = "F4A3A3"
C_FN = "8FD3E8"
RULE = "9C4A60"          # sidebar rule
BORDER = "EBC9D2"        # table cell borders

FONT = "Calibri"
MONO = "Consolas"
SECTIONS = ["Overview", "1  PCA", "2  Ensembles", "3  Naive Bayes",
            "4  RL Basics", "4  RL Methods", "4  Deep RL", "Conclusion"]
FOOTER = "Machine Learning: PCA, Ensembles, Naive Bayes and RL  |  Vishakh K H"


def rgb(h):
    return RGBColor.from_string(h)


class Deck:
    def __init__(self, template, assets):
        self.prs = Presentation(template)
        self.assets = Path(assets)
        sld_ids = self.prs.slides._sldIdLst
        for sld in list(sld_ids):                       # remove all template slides, keep master / theme / size
            self.prs.part.drop_rel(sld.rId)
            sld_ids.remove(sld)
        self.blank = [l for l in self.prs.slide_layouts if l.name == "Blank"][0]
        self.n = 0
        self.warnings = []

    # ------------------------------------------------------------------ primitives
    def new_slide(self):
        s = self.prs.slides.add_slide(self.blank)
        for ph in list(s.placeholders):
            ph._element.getparent().remove(ph._element)
        self.n += 1
        return s

    def rect(self, s, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, radius=None, name=None):
        sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
        if line:
            sh.line.color.rgb = rgb(line)
            sh.line.width = Pt(1)
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
        if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = radius
        if name:
            sh.name = name
        return sh

    def text(self, s, x, y, w, h, content, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, font=FONT, margin=0.0, spacing=None, name=None, italic=False):
        """content: str (with **bold** and `code` markup) or list of such strings (one paragraph each)."""
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.auto_size = None
        tf.vertical_anchor = anchor
        for side in ("left", "right", "top", "bottom"):
            setattr(tf, f"margin_{side}", Inches(margin))
        paras = content if isinstance(content, list) else [content]
        for i, ptxt in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            if spacing:
                p.space_after = Pt(spacing)
            self.rich(p, ptxt, size, color, bold, font, italic)
        if name:
            tb.name = name
        return tb

    def rich(self, p, txt, size, color, bold=False, font=FONT, italic=False):
        for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", txt):
            if not part:
                continue
            r = p.add_run()
            if part.startswith("**"):
                r.text = part[2:-2]
                r.font.bold = True
                r.font.color.rgb = rgb(color)
                r.font.name = font
            elif part.startswith("`"):
                r.text = part[1:-1]
                r.font.name = MONO
                r.font.color.rgb = rgb(PRIMARY if color in (TEXT, MUTED) else color)
                r.font.bold = bold
            else:
                r.text = part
                r.font.bold = bold
                r.font.color.rgb = rgb(color)
                r.font.name = font
            r.font.size = Pt(size if not part.startswith("`") else size - 0.5)
            r.font.italic = italic

    def bullets(self, s, x, y, w, h, items, size=15, color=TEXT, gap=8):
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        for side in ("left", "right", "top", "bottom"):
            setattr(tf, f"margin_{side}", Inches(0))
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(gap)
            r = p.add_run()
            r.text = "■  "
            r.font.size = Pt(size - 6)
            r.font.color.rgb = rgb(PRIMARY)
            r.font.name = FONT
            self.rich(p, it, size, color)
        return tb

    def picture(self, s, path, x, y, w=None, h=None, name=None):
        kw = {}
        if w:
            kw["width"] = Inches(w)
        if h:
            kw["height"] = Inches(h)
        pic = s.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)
        if name:
            pic.name = name
        return pic

    def fit_picture(self, s, path, x, y, w, h, name=None):
        """Insert an image as large as possible inside the box (x, y, w, h), centred."""
        from PIL import Image
        iw, ih = Image.open(path).size
        scale = min(w / iw, h / ih)
        pw, ph = iw * scale, ih * scale
        return self.picture(s, path, x + (w - pw) / 2, y + (h - ph) / 2, w=pw, h=ph, name=name)

    # ------------------------------------------------------------------ slide frames
    def title_slide(self, kicker, title, details):
        s = self.new_slide()
        self.rect(s, 0, 0, 4.30, 7.5, PRIMARY, name="Title panel")
        self.fit_picture(s, self.assets / "logo_white.png", 0.51, 3.30, 3.28, 1.1, name="Amrita logo")
        self.text(s, 0.40, 5.00, 3.50, 1.00, ["Amrita Vishwa Vidyapeetham", "Amritapuri Campus"], 15, "FFFFFF",
                  align=PP_ALIGN.CENTER)
        self.text(s, 4.90, 1.00, 7.90, 0.50, kicker, 16, PRIMARY, bold=True)
        self.text(s, 4.90, 1.55, 7.90, 2.60, title, 38, TEXT, bold=True, anchor=MSO_ANCHOR.TOP)
        self.rect(s, 4.90, 4.30, 1.40, 0.06, PRIMARY, name="Title rule")
        tb = self.text(s, 4.90, 4.60, 7.90, 2.00, details[0], 24, TEXT, bold=True)
        for line, sz, col, b in details[1:]:
            p = tb.text_frame.add_paragraph()
            self.rich(p, line, sz, col, b)
        return s

    def divider(self, title, subtitle, art, section):
        s = self.new_slide()
        self.rect(s, 0, 0, 13.333, 7.5, PRIMARY, name="Divider background")
        self.fit_picture(s, self.assets / art, 7.57, 0.97, 5.31, 4.72, name="Section illustration")
        self.text(s, 0.55, 2.00, 7.0, 1.50, title, 40, "FFFFFF", bold=True, anchor=MSO_ANCHOR.BOTTOM)
        self.rect(s, 0.55, 3.55, 1.20, 0.06, "FFFFFF", name="Divider rule")
        self.text(s, 0.55, 3.75, 7.0, 1.20, subtitle, 20, SUBTLE)
        self.picture(s, self.assets / "logo_badge.png", 10.28, 6.98, w=1.22, name="Amrita logo footer")
        self.text(s, 11.96, 7.02, 0.88, 0.36, str(self.n), 18, SUBTLE, align=PP_ALIGN.RIGHT)
        return s

    def frame(self, title, section):
        """Content slide: sidebar, title bar, section label, footer, logo, page number."""
        s = self.new_slide()
        self.rect(s, 0, 0, 1.56, 7.5, SIDEBAR, name="Sidebar background")
        self.text(s, 0.14, 0.25, 1.39, 0.25, "CONTENTS", 9, SIDE_TXT, bold=True, name="Sidebar heading")
        ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.14), Inches(0.64), Inches(1.42), Inches(0.64))
        ln.line.color.rgb = rgb(RULE)
        ln.line.width = Pt(0.75)
        for i, sec in enumerate(SECTIONS):
            active = sec == section
            box = self.rect(s, 0.07, 0.78 + 0.46 * i, 1.42, 0.39, "FFFFFF" if active else SIDEBAR,
                            shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18, name=f"Sidebar item {i + 1}")
            tf = box.text_frame
            tf.margin_left, tf.margin_right = Inches(0.1), Inches(0.05)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            self.rich(p, sec, 11, PRIMARY if active else SIDE_TXT, bold=active)
        self.rect(s, 1.56, 0, 11.773, 0.95, PRIMARY, name="Title bar")
        self.text(s, 2.04, 0.20, 8.6, 0.55, title, 20.5, "FFFFFF", bold=True, anchor=MSO_ANCHOR.MIDDLE, name="Title")
        self.text(s, 10.55, 0.36, 2.30, 0.26, section, 10.5, SUBTLE, align=PP_ALIGN.RIGHT, name="Section label")
        self.text(s, 2.04, 7.08, 7.07, 0.22, FOOTER, 9, MUTED, name="Footer")
        self.picture(s, self.assets / "logo_badge.png", 10.63, 7.04, w=1.08, name="Amrita logo footer")
        self.text(s, 11.96, 7.02, 0.88, 0.36, str(self.n), 18, MUTED, align=PP_ALIGN.RIGHT, name="Slide number")
        return s

    def band(self, s, txt, y=6.19):
        self.rect(s, 2.04, y, 10.81, 0.70, TINT, name="Takeaway band")
        self.rect(s, 2.04, y, 0.08, 0.70, PRIMARY, name="Takeaway mark")
        self.text(s, 2.25, y, 10.5, 0.70, txt, 15, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE, name="Takeaway")

    # ------------------------------------------------------------------ tables
    def table(self, s, rows, x, y, widths, size=11, row_h=0.32, header=True):
        nr, nc = len(rows), len(rows[0])
        gt = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * nr))
        tbl = gt.table
        tblPr = tbl._tbl.tblPr
        for att in ("bandRow", "firstRow"):
            tblPr.set(att, "0")
        style = tblPr.find("{http://schemas.openxmlformats.org/drawingml/2006/main}tableStyleId")
        if style is not None:
            style.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"   # 'No Style, Table Grid'
        for j, w in enumerate(widths):
            tbl.columns[j].width = Inches(w)
        for i in range(nr):
            tbl.rows[i].height = Inches(row_h)
            for j in range(nc):
                c = tbl.cell(i, j)
                c.margin_left = c.margin_right = Inches(0.07)
                c.margin_top = c.margin_bottom = Inches(0.03)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                c.fill.solid()
                if i == 0 and header:
                    c.fill.fore_color.rgb = rgb(PRIMARY)
                else:
                    c.fill.fore_color.rgb = rgb(TINT if i % 2 == 0 else "FFFFFF")
                tf = c.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
                self.rich(p, str(rows[i][j]), size, "FFFFFF" if (i == 0 and header) else TEXT, bold=(i == 0 and header))
                self._cell_borders(c)
        return gt

    @staticmethod
    def _cell_borders(cell, color=BORDER):
        tcPr = cell._tc.get_or_add_tcPr()
        ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
        # schema order: lnL, lnR, lnT, lnB must precede the cell fill
        for pos, tag in enumerate(("lnL", "lnR", "lnT", "lnB")):
            ln = etree.Element(f"{{{ns}}}{tag}", w="6350")
            sf = etree.SubElement(ln, f"{{{ns}}}solidFill")
            etree.SubElement(sf, f"{{{ns}}}srgbClr", val=color)
            tcPr.insert(pos, ln)

    def df_table(self, s, df, x, y, widths, size=11, row_h=0.30, index=False, fmt=None):
        rows = [([df.index.name or ""] if index else []) + [str(c) for c in df.columns]]
        for idx, r in df.iterrows():
            vals = [fmt(v) if fmt else v for v in r.values]
            rows.append(([idx] if index else []) + vals)
        return self.table(s, rows, x, y, widths, size=size, row_h=row_h)

    # ------------------------------------------------------------------ code slides
    KEYWORDS = {"import", "from", "as", "def", "return", "for", "in", "if", "else", "elif", "and", "or", "not",
                "None", "True", "False", "lambda", "with", "while", "is"}

    def code_runs(self, line):
        tokens = re.finditer(r"(#.*$)|('[^']*'|\"[^\"]*\")|(\b\d+\.?\d*(?:e-?\d+)?\b)|([A-Za-z_]\w*)(?=\()|([A-Za-z_]\w*)|(\s+)|(.)", line)
        out = []
        for m in tokens:
            com, st, num, fn, word, ws, other = m.groups()
            if com:
                out.append((com, C_COM))
            elif st:
                out.append((st, C_STR))
            elif num:
                out.append((num, C_NUM))
            elif fn:
                out.append((fn, C_KEY if fn in self.KEYWORDS else C_FN))
            elif word:
                out.append((word, C_KEY if word in self.KEYWORDS else CODE_TXT))
            else:
                out.append((ws or other, CODE_TXT))
        return out

    @staticmethod
    def wrap_code(lines, width=96):
        """lines: list of (number, text). Long lines are split; continuation lines have no number."""
        out = []
        for no, txt in lines:
            # inline comments are aligned with long runs of spaces in the source; two spaces are enough on a slide
            txt = re.sub(r"(\S)\s{3,}#", r"\1  #", txt)
            first = True
            while len(txt) > width:
                cut = max(txt.rfind(", ", 0, width), txt.rfind(" ", 0, width))
                cut = cut + 1 if cut > 20 else width
                out.append((no if first else None, txt[:cut].rstrip()))
                indent = len(txt) - len(txt.lstrip()) + 4
                txt = " " * indent + txt[cut:].lstrip()
                first = False
            out.append((no if first else None, txt))
        return out

    def code_slide(self, title, section, file_label, lines, items, band=None, mono_size=12):
        """lines: list of (number, text); items: list of (label, explanation)."""
        s = self.frame(title, section)
        shown = self.wrap_code(lines)
        lh = 0.255
        ph = 0.42 + lh * len(shown)
        self.rect(s, 2.04, 1.18, 10.81, ph, CODE_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04, name="Code panel")
        self.text(s, 9.3, 1.22, 3.45, 0.22, file_label, 9, C_COM, align=PP_ALIGN.RIGHT, name="Code file")
        nums = s.shapes.add_textbox(Inches(2.10), Inches(1.40), Inches(0.55), Inches(lh * len(shown)))
        code = s.shapes.add_textbox(Inches(2.72), Inches(1.40), Inches(10.05), Inches(lh * len(shown)))
        nums.name, code.name = "Line numbers", "Code"
        for tb in (nums, code):
            tf = tb.text_frame
            tf.word_wrap = False
            for side in ("left", "right", "top", "bottom"):
                setattr(tf, f"margin_{side}", Inches(0))
        for i, (no, txt) in enumerate(shown):
            pn = nums.text_frame.paragraphs[0] if i == 0 else nums.text_frame.add_paragraph()
            pc = code.text_frame.paragraphs[0] if i == 0 else code.text_frame.add_paragraph()
            for p in (pn, pc):
                p.line_spacing = Pt(lh * 72)
                p.space_after = Pt(0)
                p.space_before = Pt(0)
            pn.alignment = PP_ALIGN.RIGHT
            r = pn.add_run()
            r.text = str(no) if no else ""
            r.font.name, r.font.size, r.font.color.rgb = MONO, Pt(mono_size - 1), rgb(CODE_NUM)
            for tok, col in self.code_runs(txt) or [(" ", CODE_TXT)]:
                r = pc.add_run()
                r.text = tok
                r.font.name, r.font.size, r.font.color.rgb = MONO, Pt(mono_size), rgb(col)
        # explanations in two balanced columns
        top = 1.18 + ph + 0.28
        bottom = 6.05 if band else 6.88
        est = []
        for lab, txt in items:
            plain = re.sub(r"[`*]", "", txt)
            lines_n = max(1, math.ceil(len(plain) / 60))
            est.append(0.215 * lines_n + 0.16)
        total = sum(est)
        cols, acc, split = [[], []], 0, len(items)
        for i, h in enumerate(est):
            if acc + h / 2 > total / 2 and split == len(items):
                split = i
            acc += h
        cols[0], cols[1] = list(range(split)), list(range(split, len(items)))
        if not cols[1] and len(items) > 1:
            cols = [list(range(len(items) - 1)), [len(items) - 1]]
        self.last_free_top = top                      # lowest point used by explanations (for an optional figure)
        for ci, idxs in enumerate(cols):
            x = 2.04 + ci * 5.5
            y = top
            for i in idxs:
                lab, txt = items[i]
                badge = self.rect(s, x, y + 0.01, 0.78, 0.28, ACCENT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.3,
                                  name=f"Badge {lab}")
                tf = badge.text_frame
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                self.rich(p, lab, 10.5, "2B2B2B", bold=True)
                self.text(s, x + 0.9, y, 4.4, est[i], txt, 12.5, TEXT, name=f"Explain {lab}")
                y += est[i]
            self.last_free_top = max(self.last_free_top, y)
            if y > bottom + 0.05:
                self.warnings.append(f"slide {self.n} '{title}': explanations overflow ({y:.2f} > {bottom})")
        if band:
            self.band(s, band)
        return s

    # ------------------------------------------------------------------ theme colours
    def apply_theme(self):
        theme_part = self.prs.slide_master.part.part_related_by(RT.THEME)
        xml = theme_part.blob.decode("utf8")
        repl = {"dk2": SIDEBAR, "lt2": TINT, "accent1": PRIMARY, "accent2": ACCENT, "accent3": "4E9F8E",
                "accent4": "7A6FA8", "accent5": "3C8DBC", "accent6": "5B5B5B"}
        for tag, val in repl.items():
            xml = re.sub(rf"(<a:{tag}>\s*<a:srgbClr val=\")[0-9A-Fa-f]{{6}}", rf"\g<1>{val}", xml)
        xml = re.sub(r'(<a:clrScheme name=")[^"]*', r"\1Open Defense Crimson", xml)
        theme_part._blob = xml.encode("utf8")

    @staticmethod
    def notes(s, txt):
        s.notes_slide.notes_text_frame.text = txt

    def save(self, path):
        # PowerPoint refuses files containing shapes with a negative or zero size
        for i, s in enumerate(self.prs.slides, 1):
            for sh in s.shapes:
                if sh.width is None:
                    continue
                is_line = sh.shape_type == 9
                if sh.width < 0 or sh.height < 0 or (not is_line and (sh.width == 0 or sh.height == 0)):
                    raise ValueError(f"slide {i}: shape '{sh.name}' has an invalid size")
        self.apply_theme()
        self.prs.save(path)
