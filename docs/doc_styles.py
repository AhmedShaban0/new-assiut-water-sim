import base64
import os

def img_data_uri(path: str) -> str:
    if not os.path.exists(path):
        return ""
    ext = os.path.splitext(path)[1].lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg" if ext in ("jpg", "jpeg") else "image/svg+xml"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"

CSS = """
@page {
  size: A4 portrait;
  margin: 22mm 18mm 22mm 18mm;
}
@page :first {
  margin: 14mm 16mm 14mm 16mm;
}

* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  font-family: "Segoe UI", "Calibri", "Arial", sans-serif;
  font-size: 10.2pt;
  line-height: 1.52;
  color: #1E293B;
  background: #FFFFFF;
}

/* Cover Page */
.cover-page {
  page-break-after: always;
  min-height: 266mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 4mm 2mm;
}
.cover-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 2.5px solid #1B365D;
  padding-bottom: 10px;
}
.cover-header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}
.cover-logo-uni {
  height: 82px;
  width: auto;
  object-fit: contain;
}
.cover-uni-text h3 {
  margin: 0;
  font-size: 14pt;
  font-weight: 800;
  color: #1B365D;
  letter-spacing: 0.4px;
}
.cover-uni-text p {
  margin: 2px 0 0 0;
  font-size: 10pt;
  font-weight: 600;
  color: #E87722;
}
.cover-logo-brand {
  height: 46px;
  width: auto;
  object-fit: contain;
}
.cover-center {
  text-align: center;
  margin: 9mm 0 6mm 0;
}
.cover-badge {
  display: inline-block;
  padding: 5px 16px;
  border-radius: 999px;
  background: #FFF7ED;
  border: 1px solid #FDBA74;
  color: #C2410C;
  font-size: 9pt;
  font-weight: 700;
  letter-spacing: 0.9px;
  text-transform: uppercase;
  margin-bottom: 14px;
}
.cover-title {
  margin: 0;
  font-size: 25pt;
  font-weight: 800;
  color: #1B365D;
  line-height: 1.2;
}
.cover-subtitle {
  margin: 12px auto 0 auto;
  max-width: 90%;
  font-size: 12.5pt;
  font-weight: 600;
  color: #0E7490;
  line-height: 1.4;
}
.cover-divider {
  width: 90px;
  height: 4px;
  background: linear-gradient(90deg, #1B365D, #0E7490, #E87722);
  margin: 18px auto;
  border-radius: 2px;
}
.cover-doc-type {
  font-size: 15pt;
  font-weight: 700;
  color: #475569;
  margin: 6px 0 4px 0;
}
.cover-faculty {
  font-size: 11pt;
  color: #334155;
  margin: 0;
}
.cover-kpi-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin: 6mm 0 5mm 0;
}
.cover-kpi {
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-top: 3px solid #0E7490;
  border-radius: 6px;
  padding: 9px 10px;
  text-align: center;
}
.cover-kpi .val {
  font-size: 12.5pt;
  font-weight: 800;
  color: #1B365D;
}
.cover-kpi .lbl {
  font-size: 7.8pt;
  color: #64748B;
  margin-top: 2px;
}
.cover-meta-grid {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: 18px;
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-radius: 8px;
  padding: 16px 20px;
  margin-top: 8mm;
}
.cover-meta-box h4 {
  margin: 0 0 8px 0;
  font-size: 9.5pt;
  font-weight: 700;
  color: #1B365D;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 1px solid #CBD5E1;
  padding-bottom: 4px;
}
.team-list {
  list-style: none;
  margin: 0;
  padding: 0;
  font-size: 9.6pt;
}
.team-list li {
  padding: 3.5px 0;
  display: flex;
  justify-content: space-between;
  border-bottom: 1px dashed #E2E8F0;
}
.team-list li:last-child { border-bottom: none; }
.team-leader {
  font-weight: 700;
  color: #0F172A;
}
.team-placeholder {
  color: #94A3B8;
  font-style: italic;
}
.cover-footer {
  text-align: center;
  border-top: 1.5px solid #CBD5E1;
  padding-top: 8px;
  font-size: 8.8pt;
  color: #64748B;
}

/* Chapters & Headings */
.chapter-break {
  page-break-before: always;
}
h1.chapter-title {
  font-size: 18pt;
  font-weight: 800;
  color: #1B365D;
  margin: 0 0 12px 0;
  padding-bottom: 6px;
  border-bottom: 2.5px solid #1B365D;
  display: flex;
  align-items: baseline;
  gap: 10px;
}
h1.chapter-title .ch-num {
  color: #E87722;
  font-weight: 800;
}
h2 {
  font-size: 12.8pt;
  font-weight: 700;
  color: #1B365D;
  margin: 16px 0 7px 0;
  page-break-after: avoid;
}
h3 {
  font-size: 10.8pt;
  font-weight: 700;
  color: #0E7490;
  margin: 12px 0 5px 0;
  page-break-after: avoid;
}
p {
  margin: 0 0 8.5px 0;
  text-align: justify;
}
ul, ol {
  margin: 4px 0 10px 0;
  padding-left: 20px;
}
li {
  margin-bottom: 4px;
}

/* TOC */
.toc-list {
  list-style: none;
  padding: 0;
  margin: 6px 0 14px 0;
}
.toc-item {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 3px 0;
  border-bottom: 1px dotted #CBD5E1;
}
.toc-ch {
  font-weight: 700;
  color: #1B365D;
  margin-top: 6px;
  font-size: 10.3pt;
}
.toc-sub {
  padding-left: 18px;
  color: #334155;
  font-size: 9.4pt;
}
.toc-tag {
  font-size: 8.5pt;
  color: #64748B;
  font-family: Consolas, monospace;
}

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 6px 0;
  font-size: 8.8pt;
  page-break-inside: auto;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
  background: #1B365D;
  color: #FFFFFF;
  font-weight: 700;
  text-align: left;
  padding: 6px 8px;
  border: 1px solid #1B365D;
}
td {
  padding: 5.5px 8px;
  border: 1px solid #CBD5E1;
  vertical-align: top;
}
tbody tr:nth-child(even) {
  background: #F4F7FA;
}
.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.table-caption {
  text-align: center;
  font-size: 8.8pt;
  font-style: italic;
  color: #475569;
  margin: 2px 0 12px 0;
  page-break-before: avoid;
}

/* Badges */
.badge-pass {
  display: inline-block;
  padding: 1.5px 7px;
  border-radius: 4px;
  background: #DCFCE7;
  color: #166534;
  font-weight: 700;
  font-size: 7.8pt;
}
.badge-fail {
  display: inline-block;
  padding: 1.5px 7px;
  border-radius: 4px;
  background: #FEE2E2;
  color: #991B1B;
  font-weight: 700;
  font-size: 7.8pt;
}
.badge-warn {
  display: inline-block;
  padding: 1.5px 7px;
  border-radius: 4px;
  background: #FEF3C7;
  color: #92400E;
  font-weight: 700;
  font-size: 7.8pt;
}

/* Equations */
.eq-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #F8FAFC;
  border: 1px solid #E2E8F0;
  border-left: 3.5px solid #0E7490;
  border-radius: 4px;
  padding: 8px 14px;
  margin: 8px 0 10px 0;
  page-break-inside: avoid;
}
.eq-math {
  font-family: "Cambria Math", "Georgia", "Times New Roman", serif;
  font-size: 10.8pt;
  color: #0F172A;
  flex: 1;
  text-align: center;
}
.eq-num {
  font-family: "Segoe UI", sans-serif;
  font-size: 9pt;
  font-weight: 700;
  color: #64748B;
  margin-left: 12px;
}
.frac {
  display: inline-flex;
  flex-direction: column;
  vertical-align: middle;
  text-align: center;
  margin: 0 3px;
  font-size: 0.92em;
}
.frac .top {
  border-bottom: 1px solid #0F172A;
  padding: 0 3px 1px 3px;
}
.frac .bot {
  padding: 1px 3px 0 3px;
}

/* Callout & Code */
.callout {
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-left: 4px solid #1B365D;
  border-radius: 4px;
  padding: 9px 13px;
  margin: 10px 0;
  page-break-inside: avoid;
}
.callout.warn {
  background: #FFFBEB;
  border-color: #FDE68A;
  border-left-color: #D97706;
}
.callout.info {
  background: #F0F9FF;
  border-color: #BAE6FD;
  border-left-color: #0E7490;
}
.callout-title {
  font-weight: 700;
  color: #1B365D;
  margin-bottom: 4px;
  font-size: 9.5pt;
}
pre.code-block {
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-left: 3.5px solid #1B365D;
  border-radius: 4px;
  padding: 9px 12px;
  font-family: "Consolas", "Courier New", monospace;
  font-size: 8.1pt;
  line-height: 1.42;
  color: #0F172A;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 8px 0 10px 0;
  page-break-inside: avoid;
}
code {
  font-family: "Consolas", "Courier New", monospace;
  font-size: 8.8pt;
  background: #F1F5F9;
  padding: 1px 4px;
  border-radius: 3px;
  color: #0F172A;
}

/* Figures */
.figure-block {
  margin: 10px 0 12px 0;
  text-align: center;
  page-break-inside: avoid;
}
.figure-block img {
  max-width: 100%;
  max-height: 112mm;
  object-fit: contain;
  border: 1px solid #CBD5E1;
  border-radius: 5px;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
}
.figure-block.screenshot img {
  max-height: 105mm;
  border: 1.5px solid #334155;
}
.figure-caption {
  font-size: 8.8pt;
  font-style: italic;
  color: #475569;
  margin-top: 5px;
}

/* Summary Boxes */
.chapter-summary {
  background: #F1F5F9;
  border-top: 2px solid #1B365D;
  padding: 10px 14px;
  margin-top: 14px;
  border-radius: 0 0 5px 5px;
  page-break-inside: avoid;
}
.chapter-summary h4 {
  margin: 0 0 5px 0;
  color: #1B365D;
  font-size: 10pt;
}

/* Gantt */
.gantt-fill {
  background: #0E7490 !important;
  color: #FFFFFF;
  text-align: center;
  font-weight: 700;
}
.gantt-fill-orange {
  background: #E87722 !important;
  color: #FFFFFF;
  text-align: center;
  font-weight: 700;
}

.kpi-grid-4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin: 10px 0 12px 0;
  page-break-inside: avoid;
}
.kpi-card {
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-top: 3px solid #1B365D;
  border-radius: 5px;
  padding: 8px 10px;
  text-align: center;
}
.kpi-card .k-val {
  font-size: 12pt;
  font-weight: 800;
  color: #1B365D;
}
.kpi-card .k-lbl {
  font-size: 7.8pt;
  color: #64748B;
  margin-top: 2px;
}
.ar {
  direction: rtl;
  unicode-bidi: isolate;
  font-family: "Segoe UI", "Tahoma", sans-serif;
}
"""
