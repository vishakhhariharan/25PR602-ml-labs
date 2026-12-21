"""Polish a generated lab sheet: grid borders on fill-in tables, headings kept with the next paragraph,
table rows kept together."""
import sys

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

path = sys.argv[1]
first_bordered = int(sys.argv[2])          # index of the first table that students fill in
doc = docx.Document(path)


def borders(table):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "808080")
        b.append(e)
    tblPr.append(b)


for i, t in enumerate(doc.tables):
    for row in t.rows:                      # never split a row; keep the table on one page
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    if i >= first_bordered:
        borders(t)
        for row in t.rows:
            row.height = docx.shared.Pt(20)

for p in doc.paragraphs:                    # headings / sub-headings stay with what follows
    runs = [r for r in p.runs if r.text.strip()]
    if runs and all(r.bold for r in runs) and len(p.text) < 70:
        p.paragraph_format.keep_with_next = True

doc.save(path)
print("polished", len(doc.tables), "tables")
