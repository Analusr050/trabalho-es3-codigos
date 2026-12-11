import argparse
import re
from pathlib import Path

import markdown
from weasyprint import HTML

BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVOS = BASE_DIR.parent / "arrow_arquivos"

CSS = """
@page {
    size: A4;
    margin: 20mm 16mm 18mm 16mm;
    @bottom-center {
        content: counter(page) " / " counter(pages);
        font-size: 8pt;
        color: #666;
    }
}
body {
    font-family: "DejaVu Serif", serif;
    font-size: 9.8pt;
    line-height: 1.42;
    color: #111;
}
h1 {
    font-size: 16pt;
    margin-top: 16pt;
    padding-bottom: 4pt;
    border-bottom: 1pt solid #999;
    page-break-before: always;
}
h1:first-of-type {
    page-break-before: avoid;
}
h2 {
    font-size: 12.5pt;
    margin-top: 13pt;
}
h3 {
    font-size: 10.6pt;
    margin-top: 11pt;
}
p, li {
    text-align: justify;
}
code {
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 8.5pt;
}
pre {
    background: #f5f5f5;
    padding: 6pt;
    border-left: 2pt solid #bbb;
    white-space: pre-wrap;
    page-break-inside: avoid;
}
pre code {
    font-size: 8pt;
}
table {
    border-collapse: collapse;
    width: 100%;
    max-width: 100%;
    font-size: 8.2pt;
    margin: 8pt 0;
}
table.fichas {
    table-layout: fixed;
}
table.fichas td code,
table.fichas th code {
    font-size: 7.2pt;
}
table.fichas th:nth-child(1),
table.fichas td:nth-child(1) {
    width: 3.5%;
}
table.fichas th:nth-child(2),
table.fichas td:nth-child(2) {
    width: 29%;
}
table.fichas th:nth-child(3),
table.fichas td:nth-child(3) {
    width: 11%;
}
table.fichas th:nth-child(4),
table.fichas td:nth-child(4) {
    width: 28%;
}
table.fichas th:nth-child(5),
table.fichas td:nth-child(5) {
    width: 14%;
}
table.fichas th:nth-child(6),
table.fichas td:nth-child(6) {
    width: 14.5%;
}
table.first {
    table-layout: fixed;
}
table.first th:nth-child(1),
table.first td:nth-child(1) {
    width: 4%;
}
table.first th:nth-child(2),
table.first td:nth-child(2) {
    width: 7%;
}
table.first th:nth-child(3),
table.first td:nth-child(3) {
    width: 7%;
}
table.first th:nth-child(4),
table.first td:nth-child(4) {
    width: 12%;
}
table.first th:nth-child(5),
table.first td:nth-child(5) {
    width: 8%;
}
table.first th:nth-child(6),
table.first td:nth-child(6) {
    width: 16%;
}
table.first th:nth-child(7),
table.first td:nth-child(7) {
    width: 46%;
}
table.dobles {
    table-layout: fixed;
}
table.dobles th:nth-child(1),
table.dobles td:nth-child(1) {
    width: 22%;
}
table.dobles th:nth-child(2),
table.dobles td:nth-child(2) {
    width: 23%;
}
table.dobles th:nth-child(3),
table.dobles td:nth-child(3) {
    width: 15%;
}
table.dobles th:nth-child(4),
table.dobles td:nth-child(4) {
    width: 40%;
}
th, td {
    border: 0.5pt solid #888;
    padding: 2.5pt 3pt;
    vertical-align: top;
    box-sizing: border-box;
}
td, th {
    overflow-wrap: break-word;
    word-break: break-word;
}
td code, th code {
    overflow-wrap: break-word;
    word-break: break-word;
}
body > table:last-of-type {
    table-layout: fixed;
}
body > table:last-of-type th:nth-child(1),
body > table:last-of-type td:nth-child(1) {
    width: 9%;
}
body > table:last-of-type th:nth-child(2),
body > table:last-of-type td:nth-child(2) {
    width: 52%;
}
body > table:last-of-type th:nth-child(3),
body > table:last-of-type td:nth-child(3) {
    width: 39%;
}
th {
    background: #eee;
}
tr {
    page-break-inside: avoid;
}
blockquote {
    border-left: 3pt solid #ccc;
    margin: 8pt 0;
    padding-left: 8pt;
    color: #333;
}
a {
    color: #0645ad;
    text-decoration: none;
}
.toc ul {
    list-style: none;
    padding-left: 10pt;
    margin: 2pt 0;
}
.toc > ul {
    padding-left: 0;
}
.toc li {
    font-size: 9pt;
    margin: 1.5pt 0;
    text-align: left;
}
"""

EXTENSOES = ["tables", "fenced_code", "sane_lists", "codehilite", "toc"]


def main() -> None:
    parser = argparse.ArgumentParser(description="Converte o relatório consolidado em PDF.")
    parser.add_argument(
        "--md", type=Path, default=ARQUIVOS / "RELATORIO_CONSOLIDADO.md"
    )
    parser.add_argument(
        "--out", type=Path, default=ARQUIVOS / "RELATORIO_CONSOLIDADO.pdf"
    )
    args = parser.parse_args()

    texto = args.md.read_text(encoding="utf-8")
    corpo = markdown.markdown(
        texto,
        extensions=EXTENSOES,
        extension_configs={
            "codehilite": {"noclasses": True, "pygments_style": "friendly"},
            "toc": {"toc_depth": "1-2", "title": ""},
        },
    )
    corpo = re.sub(r'<li><a href="#sumario">Sumário</a></li>\s*', "", corpo)
    corpo = re.sub(
        r"<table>(\s*<thead>\s*<tr>\s*<th[^>]*>#</th>\s*<th>Teste \(arquivo:linha\)</th>)",
        r'<table class="fichas">\1',
        corpo,
    )
    corpo = re.sub(
        r"<table>(\s*<thead>\s*<tr>\s*<th[^>]*>#</th>\s*<th>F</th>)",
        r'<table class="first">\1',
        corpo,
    )
    corpo = re.sub(
        r"<table>(\s*<thead>\s*<tr>\s*<th>Teste</th>)",
        r'<table class="dobles">\1',
        corpo,
    )

    html = (
        "<html><head><meta charset='utf-8'><style>"
        + CSS
        + "</style></head><body>"
        + corpo
        + "</body></html>"
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    documento = HTML(string=html, base_url=str(args.md.parent)).render()
    documento.write_pdf(args.out)
    print(f"{args.out} — {len(documento.pages)} páginas")


if __name__ == "__main__":
    main()
