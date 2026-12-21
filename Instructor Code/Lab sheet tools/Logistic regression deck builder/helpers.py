"""Slide helpers on top of deck_kit (cards, grids, formulas, code panels) shared by the lecture decks."""
from pathlib import Path

from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import deck_kit
from deck_kit import ACCENT, MUTED, PRIMARY, TEXT, TINT, rgb

SERIF = "Cambria"


class H:
    def __init__(self, deck, fig_dir, demo_dir):
        self.d, self.FIG, self.DEMO = deck, Path(fig_dir), Path(demo_dir)

    # ------------------------------------------------------------------ small pieces
    def L(self, name, a, b):
        src = (self.DEMO / name).read_text(encoding="utf-8").splitlines()
        return [(i, src[i - 1].rstrip()) for i in range(a, b + 1) if src[i - 1].strip()]

    def disc(self, s, x, y, dia, txt, fill=PRIMARY, color="FFFFFF", size=16):
        c = self.d.rect(s, x, y, dia, dia, fill, shape=MSO_SHAPE.OVAL, name=f"Marker {txt}")
        tf = c.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        self.d.rich(p, txt, size, color, bold=True)
        return c

    def card(self, s, x, y, w, h, head, body, num=None, fill=TINT, size=14, head_size=16, extra=None):
        d = self.d
        d.rect(s, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, name=f"Card {head}")
        tx = x + 0.22
        if num:
            self.disc(s, x + 0.2, y + 0.2, 0.5, num, size=15)
            tx = x + 0.85
        d.text(s, tx, y + 0.18, x + w - tx - 0.15, 0.55, head, head_size, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        if isinstance(body, list):
            d.bullets(s, x + 0.22, y + 0.85, w - 0.4, h - 1.0, body, size=size, gap=5)
        elif body:
            d.text(s, x + 0.22, y + 0.85, w - 0.4, h - 1.0, body, size, TEXT)
        if extra:
            d.text(s, x + 0.22, y + h - 0.55, w - 0.4, 0.4, extra, size - 1, MUTED, italic=True)

    def grid(self, s, items, cols, top=1.3, bottom=6.0, gap=0.25, **kw):
        rows = (len(items) + cols - 1) // cols
        w = (10.81 - gap * (cols - 1)) / cols
        h = (bottom - top - gap * (rows - 1)) / rows
        for i, it in enumerate(items):
            self.card(s, 2.04 + (i % cols) * (w + gap), top + (i // cols) * (h + gap), w, h, it[0], it[1],
                      num=it[2] if len(it) > 2 else None, extra=it[3] if len(it) > 3 else None, **kw)

    def formula(self, s, x, y, w, h, txt, size=22):
        self.d.rect(s, x, y, w, h, "FFFFFF", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, line=PRIMARY, name="Formula")
        self.d.text(s, x + 0.15, y, w - 0.3, h, txt, size, TEXT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
                    font=SERIF, name="Formula text")

    def heading(self, s, x, y, w, txt, size=16):
        self.d.text(s, x, y, w, 0.38, txt, size, PRIMARY, bold=True)

    def stat(self, s, x, y, w, h, big, lab, size=40):
        d = self.d
        d.rect(s, x, y, w, h, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Stat {lab[:20]}")
        d.text(s, x, y + 0.08, w, h * 0.58, big, size, PRIMARY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        d.text(s, x + 0.1, y + h * 0.62, w - 0.2, h * 0.36, lab, 14, TEXT, align=PP_ALIGN.CENTER)

    def code_box(self, s, x, y, w, lines, size=13):
        h = 0.3 + 0.27 * len(lines)
        self.d.rect(s, x, y, w, h, "2B1E23", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05, name="Code box")
        tb = self.d.text(s, x + 0.2, y + 0.15, w - 0.3, h - 0.2, lines, size, "F0E8EA", font="Consolas", name="Code box text")
        for p in tb.text_frame.paragraphs:
            p.space_after = 0
        return h

    def arrow(self, s, x, y, w, h, rot=0, fill=ACCENT):
        a = self.d.rect(s, x, y, w, h, fill, shape=MSO_SHAPE.RIGHT_ARROW, name="Arrow")
        a.rotation = rot
        return a

    def node(self, s, x, y, w, h, txt, fill=PRIMARY, color="FFFFFF", size=14, bold=True):
        b = self.d.rect(s, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15, name=f"Box {txt[:20]}")
        tf = b.text_frame
        tf.margin_left = tf.margin_right = 45720
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, ln in enumerate(txt.split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            self.d.rich(p, ln, size if i == 0 else size - 2, color, bold=bold and i == 0)
        return b

    def line(self, s, x1, y1, x2, y2, color="9A9A9A", w=1.5):
        ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        ln.line.color.rgb = rgb(color)
        ln.line.width = Pt(w)
        return ln

    # ------------------------------------------------------------------ whole slides
    def fig_slide(self, title, sec, fig, bullets=None, band=None, fig_w=6.4, table=None, notes=None, head=None):
        d = self.d
        s = d.frame(title, sec)
        bottom = 6.0 if band else 6.85
        d.fit_picture(s, self.FIG / fig, 2.04, 1.2, fig_w, bottom - 1.25, name="Figure")
        x, w, y = 2.04 + fig_w + 0.4, 10.81 - fig_w - 0.4, 1.35
        if head:
            self.heading(s, x, y, w, head)
            y += 0.5
        if table:
            rows, widths, size = table
            d.table(s, rows, x, y, widths, size=size, row_h=0.38)
            y += 0.38 * len(rows) + 0.35
        if bullets:
            d.bullets(s, x, y, w, bottom - y, bullets, size=15, gap=8)
        if band:
            d.band(s, band)
        if notes:
            d.notes(s, notes)
        return s

    def wide_fig(self, title, sec, fig, band=None, notes=None, below=None, fig_h=None):
        d = self.d
        s = d.frame(title, sec)
        bottom = 6.0 if band else 6.85
        fh = fig_h or (bottom - 1.25 - (0.9 if below else 0))
        d.fit_picture(s, self.FIG / fig, 2.04, 1.2, 10.81, fh, name="Figure")
        if below:
            d.text(s, 2.04, 1.3 + fh, 10.81, bottom - 1.3 - fh, below, 15, TEXT)
        if band:
            d.band(s, band)
        if notes:
            d.notes(s, notes)
        return s

    def table_slide(self, title, sec, rows, widths, band=None, intro=None, notes=None, size=14, row_h=0.44, top=1.3):
        d = self.d
        s = d.frame(title, sec)
        y = top
        if intro:
            d.text(s, 2.04, y, 10.81, 0.45, intro, 16, TEXT)
            y += 0.65
        d.table(s, rows, 2.04, y, widths, size=size, row_h=row_h)
        if band:
            d.band(s, band)
        if notes:
            d.notes(s, notes)
        return s, y + row_h * len(rows)

    def takeaways(self, title, sec, items, band, notes):
        d = self.d
        s = d.frame(title, sec)
        n = len(items)
        h = min(0.95, (4.7 - 0.15 * (n - 1)) / n)
        for i, it in enumerate(items):
            y = 1.3 + i * (h + 0.15)
            d.rect(s, 2.04, y, 10.81, h, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12, name=f"Point {i + 1}")
            self.disc(s, 2.25, y + (h - 0.55) / 2, 0.55, str(i + 1))
            d.text(s, 3.05, y, 9.6, h, it, 17, TEXT, anchor=MSO_ANCHOR.MIDDLE)
        d.band(s, band)
        d.notes(s, notes)
        return s

    def practice(self, title, sec, qs, answers):
        d = self.d
        s = d.frame(title, sec)
        self.heading(s, 2.04, 1.25, 10.8, "Try these on your own, then check with a classmate")
        for i, q in enumerate(qs):
            y = 1.8 + i * 0.83
            self.disc(s, 2.04, y + 0.05, 0.45, f"Q{i + 1}", fill=ACCENT, color="2B2B2B", size=12)
            d.text(s, 2.7, y, 10.1, 0.78, q, 15, TEXT, anchor=MSO_ANCHOR.MIDDLE)
        d.notes(s, "ANSWERS. " + " ".join(f"Q{i + 1}: {a}" for i, a in enumerate(answers)))
        return s

    def code(self, title, sec, name, ranges, items, band=None, notes=None, mono=12):
        lines = sum((self.L(name, a, b) for a, b in ranges), [])
        s = self.d.code_slide(title, sec, name, lines, items, band=band, mono_size=mono)
        if notes:
            self.d.notes(s, notes)
        return s

    def code_side(self, title, sec, name, ranges, items, band=None, notes=None, mono=11.5, width=60, pw=6.6):
        from deck_kit import C_COM, CODE_BG, CODE_NUM, CODE_TXT, MONO
        d = self.d
        s = d.frame(title, sec)
        shown = d.wrap_code(sum((self.L(name, a, b) for a, b in ranges), []), width)
        lh = 0.245
        ph = 0.42 + lh * len(shown)
        bottom = 6.05 if band else 6.88
        if 1.18 + ph > bottom:
            d.warnings.append(f"slide {d.n} '{title}': code panel too tall ({1.18 + ph:.2f})")
        d.rect(s, 2.04, 1.18, pw, ph, CODE_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.03, name="Code panel")
        d.text(s, 2.04 + pw - 3.0, 1.22, 2.9, 0.22, name, 9, C_COM, align=PP_ALIGN.RIGHT, name="Code file")
        nums = s.shapes.add_textbox(Inches(2.08), Inches(1.40), Inches(0.5), Inches(lh * len(shown)))
        body = s.shapes.add_textbox(Inches(2.64), Inches(1.40), Inches(pw - 0.7), Inches(lh * len(shown)))
        nums.name, body.name = "Line numbers", "Code"
        for tb in (nums, body):
            tf = tb.text_frame
            tf.word_wrap = False
            for side in ("left", "right", "top", "bottom"):
                setattr(tf, f"margin_{side}", 0)
        for i, (no, txt) in enumerate(shown):
            pn = nums.text_frame.paragraphs[0] if i == 0 else nums.text_frame.add_paragraph()
            pc = body.text_frame.paragraphs[0] if i == 0 else body.text_frame.add_paragraph()
            for p in (pn, pc):
                p.line_spacing = Pt(lh * 72)
                p.space_after = p.space_before = Pt(0)
            pn.alignment = PP_ALIGN.RIGHT
            r = pn.add_run()
            r.text = str(no) if no else ""
            r.font.name, r.font.size, r.font.color.rgb = MONO, Pt(mono - 1), rgb(CODE_NUM)
            for tok, col in d.code_runs(txt) or [(" ", CODE_TXT)]:
                r = pc.add_run()
                r.text = tok
                r.font.name, r.font.size, r.font.color.rgb = MONO, Pt(mono), rgb(col)
        x = 2.04 + pw + 0.3
        w = 12.85 - x
        y = 1.25
        for lab, txt in items:
            plain = txt.replace("*", "").replace("`", "")
            n_lines = max(1, -(-len(plain) // int((w - 0.9) * 11.5)))
            h = 0.235 * n_lines + 0.17
            badge = d.rect(s, x, y + 0.01, 0.78, 0.28, ACCENT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.3, name=f"Badge {lab}")
            tf = badge.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            d.rich(p, lab, 10.5, "2B2B2B", bold=True)
            d.text(s, x + 0.9, y, w - 0.9, h, txt, 13, TEXT, name=f"Explain {lab}")
            y += h
        if y > bottom + 0.05:
            d.warnings.append(f"slide {d.n} '{title}': side explanations overflow ({y:.2f})")
        if band:
            d.band(s, band)
        if notes:
            d.notes(s, notes)
        return s
