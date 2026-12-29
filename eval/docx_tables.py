"""A minimal .docx writer (standard library only) for the report tables: landscape A4, one caption under each table,
header rows that repeat on a new page, thin rules as in a printed table. Word, Pages and Google Docs open it."""
import re
import zipfile
from xml.sax.saxutils import escape

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
WIDTH = 14570           # text width in twentieths of a point: A4 landscape with margins of 2 cm


def run(text, bold=False, size=16):
    return (f'<w:r><w:rPr>{"<w:b/>" if bold else ""}<w:sz w:val="{size}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(str(text))}</w:t></w:r>')


def paragraph(text, bold=False, size=18, style="", keep=False, after=80):
    return (f'<w:p><w:pPr>{f"<w:pStyle w:val={chr(34)}{style}{chr(34)}/>" if style else ""}{"<w:keepNext/>" if keep else ""}'
            f'<w:spacing w:before="0" w:after="{after}"/></w:pPr>{run(text, bold, size)}</w:p>')


def widths(table):
    """Column widths by the longest line a column needs; headers may wrap at spaces."""
    need = []
    for j, c in enumerate(table.columns):
        cells = max((len(row[j]) for row in table.cells()), default=1)
        word = max(len(w) for w in re.split(r"\s", c))
        need.append(max(min(cells, 26), word, 4) + 2)
    total = min(WIDTH, 135 * sum(need))
    return [round(total * n / sum(need)) for n in need]


def grid(table):
    size = widths(table)
    rule = lambda side, sz: f'<w:{side} w:val="single" w:sz="{sz}" w:space="0" w:color="444444"/>'

    def row(cells, header=False, bold=(), top=False):
        out = ['<w:tr><w:trPr><w:cantSplit/>' + ("<w:tblHeader/>" if header else "") + "</w:trPr>"]
        for j, x in enumerate(cells):
            border = f'<w:tcBorders>{rule("bottom", 6)}</w:tcBorders>' if header else f'<w:tcBorders>{rule("top", 4)}</w:tcBorders>' if top else ""
            out.append(f'<w:tc><w:tcPr><w:tcW w:w="{size[j]}" w:type="dxa"/>{border}</w:tcPr><w:p><w:pPr><w:keepNext/><w:spacing w:before="20" w:after="20"/>'
                       f'</w:pPr>{run(x, header or j in bold, 14)}</w:p></w:tc>')
        return "".join(out) + "</w:tr>"
    grouped = table.columns[0] in ("Metric", "Group")
    rows = table.cells()
    body = [row(cells, bold={j for j, c in enumerate(table.columns) if (i, c) in table.bold}, top=grouped and i > 0 and cells[0] != rows[i - 1][0])
            for i, cells in enumerate(rows)]
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(size)}" w:type="dxa"/><w:tblBorders>{rule("top", 10)}{rule("bottom", 10)}</w:tblBorders>'
            '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
            + "".join(f'<w:gridCol w:w="{s}"/>' for s in size) + "</w:tblGrid>" + row(table.columns, header=True) + "".join(body) + "</w:tbl>")


def write(path, tables, intro=()):
    parts = [paragraph(x) for x in intro]
    for t in tables:
        parts += [paragraph(t.name, True, 24, "Heading2", keep=True), grid(t), paragraph(t.caption, size=18, after=40), *(paragraph(n, size=16, after=20) for n in t.notes),
                  paragraph("")]
    document = (f'{HEAD}<w:document xmlns:w="{W}"><w:body>{"".join(parts)}<w:sectPr><w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>'
                '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>')
    styles = (f'{HEAD}<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri" w:eastAsia="Calibri"/>'
              '<w:sz w:val="20"/></w:rPr></w:rPrDefault></w:docDefaults><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
              '<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:pPr><w:outlineLvl w:val="1"/></w:pPr></w:style></w:styles>')
    pkg = "http://schemas.openxmlformats.org/package/2006"
    office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    main = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    files = {
        "[Content_Types].xml": f'{HEAD}<Types xmlns="{pkg}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                               f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="{main}.document.main+xml"/>'
                               f'<Override PartName="/word/styles.xml" ContentType="{main}.styles+xml"/></Types>',
        "_rels/.rels": f'{HEAD}<Relationships xmlns="{pkg}/relationships"><Relationship Id="rId1" Type="{office}/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": f'{HEAD}<Relationships xmlns="{pkg}/relationships"><Relationship Id="rId1" Type="{office}/styles" Target="styles.xml"/></Relationships>',
        "word/document.xml": document, "word/styles.xml": styles}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(zipfile.ZipInfo(name), text, zipfile.ZIP_DEFLATED)       # a fixed date: the same tables give the same file
