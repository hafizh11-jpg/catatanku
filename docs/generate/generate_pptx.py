"""
Generator Presentasi Final (Tahap 3) dalam format PPTX.

Jalankan dari root repo:
  .venv/bin/python docs/generate/generate_pptx.py
"""

import os
from datetime import date

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, "docs", "Presentasi_Final_CatatanKu.pptx")

# --- Palet warna -----------------------------------------------------------
NAVY = RGBColor(0x0F, 0x17, 0x2A)
NAVY_2 = RGBColor(0x1E, 0x29, 0x3B)
BLUE = RGBColor(0x25, 0x63, 0xEB)
CYAN = RGBColor(0x06, 0xB6, 0xD4)
RED = RGBColor(0xDC, 0x26, 0x26)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
GREEN = RGBColor(0x10, 0xB9, 0x81)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
GRAY = RGBColor(0x64, 0x74, 0x8B)
PALE_BLUE = RGBColor(0xDB, 0xEA, 0xFE)
PALE_RED = RGBColor(0xFE, 0xE2, 0xE2)

FONT = "Calibri"
W, H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = W
prs.slide_height = H
BLANK = prs.slide_layouts[6]

slide_no = [0]


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def new_slide(bg=WHITE):
    slide = prs.slides.add_slide(BLANK)
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg
    rect.line.fill.background()
    rect.shadow.inherit = False
    slide_no[0] += 1
    return slide


def box(slide, x, y, w, h, fill, line=None, rounded=True, radius=0.08):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    if rounded:
        try:
            shape.adjustments[0] = radius
        except Exception:
            pass
    return shape


def text(slide, x, y, w, h, value, size=18, bold=False, color=NAVY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, font=FONT, spacing=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    lines = value.split("\n") if isinstance(value, str) else value
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        run.font.name = font
    return tb


def bullets(slide, x, y, w, h, items, size=15, color=NAVY, bullet_color=BLUE, spacing=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        p.line_spacing = 1.05
        marker = p.add_run()
        marker.text = "▸ "
        marker.font.size = Pt(size)
        marker.font.color.rgb = bullet_color
        marker.font.bold = True
        marker.font.name = FONT
        if isinstance(item, tuple):
            lead, rest = item
            run = p.add_run()
            run.text = lead
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = color
            run.font.name = FONT
            run2 = p.add_run()
            run2.text = rest
            run2.font.size = Pt(size)
            run2.font.color.rgb = color
            run2.font.name = FONT
        else:
            run = p.add_run()
            run.text = item
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.name = FONT
    return tb


def header(slide, title, subtitle=None, section=None):
    if section:
        text(slide, 0.7, 0.35, 11, 0.35, section.upper(), size=11, bold=True, color=CYAN)
        text(slide, 0.7, 0.72, 11.9, 0.7, title, size=29, bold=True, color=NAVY)
    else:
        text(slide, 0.7, 0.45, 11.9, 0.7, title, size=30, bold=True, color=NAVY)
    if subtitle:
        text(slide, 0.7, 1.38, 11.9, 0.4, subtitle, size=13, color=GRAY, italic=True)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.22 if not subtitle else 1.82), Inches(0.9), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    bar.shadow.inherit = False


def footer(slide, label="Keamanan Aplikasi dan Cloud  ·  Hafizh Muhammad Hikmatiar  ·  230511096"):
    text(slide, 0.7, 7.05, 9, 0.3, label, size=9, color=GRAY)
    text(slide, 12.0, 7.05, 0.7, 0.3, f"{slide_no[0]:02d}", size=9, bold=True, color=BLUE, align=PP_ALIGN.RIGHT)


def table(slide, x, y, w, headers, rows, col_widths, row_h=0.36, header_h=0.4,
          font_size=11, sev_col=None, highlight_col=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w),
                                  Inches(header_h + row_h * len(rows)))
    tbl = shape.table
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(cw)
    tbl.rows[0].height = Inches(header_h)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(font_size)
        p.runs[0].font.bold = True
        p.runs[0].font.color.rgb = WHITE
        p.runs[0].font.name = FONT
        cell.margin_left = cell.margin_right = Inches(0.08)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, row in enumerate(rows, start=1):
        tbl.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            p = cell.text_frame.paragraphs[0]
            run = p.runs[0]
            run.font.size = Pt(font_size)
            run.font.name = FONT
            run.font.color.rgb = NAVY
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if sev_col is not None and j == sev_col:
                key = str(value).upper()
                color = {"CRITICAL": RED, "HIGH": RED, "MEDIUM": AMBER, "LOW": GREEN,
                         "BLOCKER": RED}.get(key)
                if color:
                    run.font.bold = True
                    run.font.color.rgb = color
            if highlight_col is not None and j == highlight_col:
                run.font.bold = True
                run.font.color.rgb = BLUE
    return shape


def arrow(slide, x, y, w, h, direction="right", color=BLUE):
    shape_type = MSO_SHAPE.RIGHT_ARROW if direction == "right" else (
        MSO_SHAPE.DOWN_ARROW if direction == "down" else MSO_SHAPE.LEFT_ARROW)
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def kpi(slide, x, y, w, h, value, label, color=BLUE, value_size=34, label_size=12):
    box(slide, x, y, w, h, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    text(slide, x, y + 0.18, w, 0.65, value, size=value_size, bold=True, color=color, align=PP_ALIGN.CENTER)
    text(slide, x, y + h - 0.5, w, 0.35, label, size=label_size, color=GRAY, align=PP_ALIGN.CENTER)


# ===========================================================================
# 1. COVER
# ===========================================================================
slide = new_slide(NAVY)
box(slide, 0, 0, 0.22, 7.5, BLUE, rounded=False)
text(slide, 0.9, 1.0, 11.5, 0.4, "TUGAS AKHIR MATA KULIAH  ·  KEAMANAN APLIKASI DAN CLOUD",
     size=13, bold=True, color=CYAN)
text(slide, 0.9, 1.65, 11.8, 1.9,
     "Audit Keamanan & Pengamanan Cloud\nAplikasi CatatanKu",
     size=42, bold=True, color=WHITE)
text(slide, 0.9, 3.55, 11.8, 0.8,
     "Vulnerability Assessment  →  CI/CD Hardening  →  GCP Security Posture",
     size=18, color=RGBColor(0xCB, 0xD5, 0xE1))
line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(4.55), Inches(2.0), Inches(0.06))
line.fill.solid(); line.fill.fore_color.rgb = CYAN; line.line.fill.background(); line.shadow.inherit = False

text(slide, 0.9, 5.0, 7.5, 1.4,
     "Hafizh Muhammad Hikmatiar  ·  230511096\nUniversitas Muhammadiyah Cirebon\n" + date.today().strftime("%d %B %Y"),
     size=15, color=WHITE)
text(slide, 9.4, 5.05, 3.2, 0.5, "OUTPUT", size=11, bold=True, color=CYAN)
text(slide, 9.4, 5.45, 3.4, 1.2, "Laporan Audit (DOCX)\nRepositori GitHub\nPresentasi Final (PPTX)",
     size=12, color=RGBColor(0xCB, 0xD5, 0xE1))

# ===========================================================================
# 2. AGENDA
# ===========================================================================
slide = new_slide()
header(slide, "Agenda", "Tiga tahap, satu aplikasi target, satu tujuan: aman sejak kode hingga cloud.")
items = [
    ("01", "Target & Metodologi", "Aplikasi staging CatatanKu, pendekatan SAST / DAST / SCA / manual."),
    ("02", "Tahap 1 - Vulnerability Assessment", "SonarQube, OWASP ZAP, Bandit, pip-audit, dan bukti eksploitasi."),
    ("03", "Tahap 2 - Pipeline CI/CD Hardening", "GitHub Actions dengan pemindaian keamanan otomatis dan security gate."),
    ("04", "Tahap 3 - Cloud Security Posture", "WAF Cloud Armor, IAM least privilege, dan enkripsi CMEK di GCP."),
    ("05", "Kesimpulan", "Pelajaran utama dan rencana tindak lanjut."),
]
y = 2.15
for num, title, desc in items:
    box(slide, 0.7, y, 11.95, 0.82, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    text(slide, 0.95, y + 0.16, 0.7, 0.5, num, size=20, bold=True, color=BLUE)
    text(slide, 1.7, y + 0.12, 3.8, 0.5, title, size=15, bold=True, color=NAVY)
    text(slide, 5.55, y + 0.15, 6.8, 0.5, desc, size=12, color=GRAY)
    y += 0.95
footer(slide)

# ===========================================================================
# 3. TARGET APLIKASI
# ===========================================================================
slide = new_slide()
header(slide, "Aplikasi Target: CatatanKu", "Aplikasi staging yang sengaja rentan untuk latihan audit menyeluruh.", "Konteks")
bullets(slide, 0.7, 2.15, 5.9, 4.2, [
    ("Stack: ", "Flask 3 + SQLite + Jinja2, dijalankan di Python 3.15."),
    ("Fitur: ", "login, catatan privat, upload/download, panel admin, API JSON, tools internal."),
    ("Lingkungan: ", "staging lokal 127.0.0.1:5000, data dummy."),
    ("Tujuan: ", "setiap celah OWASP Top 10 ditanam secara sadar agar bisa diukur sebelum dan sesudah perbaikan."),
    ("Prinsip: ", "aplikasi hanya untuk edukasi - tidak boleh dideploy publik."),
], size=14)
box(slide, 6.95, 2.15, 5.7, 1.55, NAVY)
text(slide, 7.25, 2.35, 5.1, 0.4, "10+ KERENTANAN DITANAM", size=16, bold=True, color=CYAN)
text(slide, 7.25, 2.8, 5.1, 0.8, "SQLi · RCE · XSS · IDOR · Path Traversal · SSRF · SSTI · CSRF · Deserialization",
     size=12, color=WHITE)
box(slide, 6.95, 3.9, 5.7, 1.55, PALE_BLUE, line=PALE_BLUE)
text(slide, 7.25, 4.1, 5.1, 0.4, "2 LAPIS PENGUJIAN", size=16, bold=True, color=BLUE)
text(slide, 7.25, 4.55, 5.1, 0.8, "Kode sumber (SAST) + aplikasi berjalan (DAST), diverifikasi manual.",
     size=12, color=NAVY)
text(slide, 6.95, 5.75, 5.7, 0.9, "Repo: github.com/hafizh11-jpg/catatanku",
     size=11, color=GRAY)
footer(slide)

# ===========================================================================
# 4. METODOLOGI
# ===========================================================================
slide = new_slide()
header(slide, "Metodologi Audit", "Empat lapis pengujian agar saling menutupi kelemahan masing-masing.", "Pendekatan")
cards = [
    ("SAST", "SonarQube\nBandit", "Menganalisis kode sumber tanpa menjalankan aplikasi.", BLUE),
    ("DAST", "OWASP ZAP", "Menyerang aplikasi berjalan: spider + active scan.", CYAN),
    ("SCA", "pip-audit", "Membandingkan dependensi dengan advisory CVE.", AMBER),
    ("MANUAL", "curl + review", "Memverifikasi dan menggali celah logika bisnis.", RED),
]
x = 0.7
for tag, tool, desc, color in cards:
    box(slide, x, 2.2, 2.95, 3.2, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    box(slide, x, 2.2, 2.95, 0.12, color, rounded=False)
    text(slide, x + 0.25, 2.55, 2.45, 0.35, tag, size=12, bold=True, color=color)
    text(slide, x + 0.25, 2.95, 2.45, 0.8, tool, size=17, bold=True, color=NAVY)
    text(slide, x + 0.25, 3.85, 2.45, 1.2, desc, size=12, color=GRAY)
    x += 3.12
text(slide, 0.7, 5.8, 11.9, 0.6,
     "Hasil dipetakan ke OWASP Top 10:2021, diberi severity, lalu disusun prioritas perbaikannya.",
     size=13, italic=True, color=GRAY)
footer(slide)

# ===========================================================================
# 5. SONARQUBE
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 1 · SonarQube (SAST)", "345 baris kode dianalisis · Security Rating E · 10 vulnerability.", "Vulnerability Assessment")
kpi(slide, 0.7, 2.15, 2.3, 1.35, "10", "Vulnerability", RED)
kpi(slide, 3.15, 2.15, 2.3, 1.35, "E", "Security Rating", RED)
kpi(slide, 5.6, 2.15, 2.3, 1.35, "6", "Critical", AMBER)
kpi(slide, 8.05, 2.15, 2.3, 1.35, "1", "Blocker", RED)
kpi(slide, 10.5, 2.15, 2.15, 1.35, "0%", "Coverage", GRAY)
table(slide, 0.7, 3.85, 12.0,
      ["Severity", "Temuan", "Lokasi"],
      [
          ["BLOCKER", "Bind ke semua network interface", "app.py:408"],
          ["CRITICAL", "Hashing lemah (MD5) untuk password / token", "app.py:73, 372, 379 · seed.py:13"],
          ["CRITICAL", "Tidak ada proteksi CSRF", "app.py:41"],
          ["CRITICAL", "Copy rekursif berpotensi membawa data sensitif", "Containerfile:8"],
          ["MINOR", "Debug mode aktif", "app.py:47, 408"],
          ["MINOR", "Container berjalan sebagai root", "Containerfile:1"],
      ],
      col_widths=[2.2, 7.0, 2.8], row_h=0.38, font_size=11, sev_col=0)
footer(slide)

# ===========================================================================
# 6. ZAP
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 1 · OWASP ZAP (DAST)", "Baseline + full active scan · 24 jenis alert · 4 alert High.", "Vulnerability Assessment")
kpi(slide, 0.7, 2.15, 2.3, 1.35, "4", "High", RED)
kpi(slide, 3.15, 2.15, 2.3, 1.35, "4", "Medium", AMBER)
kpi(slide, 5.6, 2.15, 2.3, 1.35, "8", "Low", GREEN)
kpi(slide, 8.05, 2.15, 2.3, 1.35, "8", "Informational", GRAY)
kpi(slide, 10.5, 2.15, 2.15, 1.35, "8", "Instance High", RED)
table(slide, 0.7, 3.85, 12.0,
      ["Risiko", "Alert", "Instances", "CWE"],
      [
          ["High", "SQL Injection", "3", "CWE-89"],
          ["High", "Cross Site Scripting (Reflected)", "2", "CWE-79"],
          ["High", "Path Traversal", "2", "CWE-22"],
          ["High", "Remote File Inclusion (SSRF)", "1", "CWE-98"],
          ["Medium", "Absence of Anti-CSRF Tokens", "5", "CWE-352"],
          ["Medium", "CSP / anti-clickjacking header tidak ada", "10", "CWE-693"],
      ],
      col_widths=[1.8, 7.2, 1.6, 1.4], row_h=0.38, font_size=11, sev_col=0)
footer(slide)

# ===========================================================================
# 7. BUKTI EKSPLOITASI
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 1 · Bukti Eksploitasi Manual", "10 celah berhasil dieksploitasi terkontrol; bukti tersimpan di docs/audit/evidence.", "Vulnerability Assessment")
table(slide, 0.7, 2.15, 12.0,
      ["#", "Kerentanan", "Severity", "Dampak"],
      [
          ["1", "SQL Injection - login bypass", "Critical", "Masuk sebagai admin tanpa password"],
          ["2", "Insecure Deserialization (pickle)", "Critical", "Remote Code Execution"],
          ["3", "OS Command Injection", "Critical", "Eksekusi perintah shell"],
          ["4", "SSTI {{7*7}}", "Critical", "Evaluasi template -> potensi RCE"],
          ["5", "IDOR catatan privat", "High", "Kredensial staging admin terbaca"],
          ["6", "Reflected XSS", "High", "Eksekusi JavaScript di browser korban"],
          ["7", "Path Traversal", "High", "Membaca file di luar folder upload"],
          ["8", "SSRF", "High", "Akses layanan internal dari server"],
          ["9", "API user tanpa autentikasi", "High", "Hash password semua user bocor"],
          ["10", "Panel admin tanpa login", "Critical", "Kontrol penuh aplikasi"],
      ],
      col_widths=[0.7, 5.3, 1.8, 4.2], row_h=0.36, font_size=10.5, sev_col=2)
footer(slide)

# ===========================================================================
# 8. OWASP TOP 10
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 1 · Pemetaan OWASP Top 10:2021", "Hampir seluruh kategori terpenuhi - indikasi kematangan keamanan yang sangat rendah.", "Vulnerability Assessment")
data = [
    ("A01", "Broken Access Control", "IDOR, admin tanpa auth, path traversal"),
    ("A02", "Cryptographic Failures", "MD5, secret hardcoded, cookie tanpa flags"),
    ("A03", "Injection", "SQLi, XSS, command injection, SSTI"),
    ("A04", "Insecure Design", "Tanpa rate limit, token reset lemah"),
    ("A05", "Security Misconfiguration", "Debug aktif, header tidak ada"),
    ("A06", "Vulnerable Components", "Flask & requests memiliki advisory"),
    ("A07", "Auth Failures", "Enumerasi user, tanpa lockout"),
    ("A08", "Data Integrity Failures", "pickle.loads, yaml.load"),
    ("A09", "Logging & Monitoring", "Tanpa audit log login/admin"),
    ("A10", "SSRF", "/tools/fetch ke URL internal"),
]
x0, y0 = 0.7, 2.15
for i, (code, name, desc) in enumerate(data):
    col, row = i % 2, i // 2
    x = x0 + col * 6.15
    y = y0 + row * 0.88
    box(slide, x, y, 5.9, 0.74, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    box(slide, x, y, 0.1, 0.74, RED, rounded=False)
    text(slide, x + 0.25, y + 0.08, 0.65, 0.3, code, size=12, bold=True, color=RED)
    text(slide, x + 0.95, y + 0.07, 4.8, 0.3, name, size=12, bold=True, color=NAVY)
    text(slide, x + 0.95, y + 0.36, 4.8, 0.3, desc, size=10, color=GRAY)
footer(slide)

# ===========================================================================
# 9. PRIORITAS PERBAIKAN
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 1 · Prioritas Perbaikan", "Fokus ke akar masalah: input dipercaya, otorisasi tidak diperiksa, konfigurasi salah.", "Rekomendasi")
cols = [
    ("P0 · Segera", RED, ["Matikan debug & Werkzeug debugger", "Hapus pickle / yaml.load / shell=True", "Parameterized query untuk SQLi", "Cek otorisasi IDOR & admin", "Validasi upload + path traversal"]),
    ("P1 · Sprint berikut", AMBER, ["Ganti MD5 -> scrypt / Argon2", "Token reset acak & sekali pakai", "Escape output & CSP", "CSRF token + cookie flags", "Upgrade dependensi"]),
    ("P2 · Berkelanjutan", GREEN, ["Rate limiting & lockout", "Audit log + monitoring", "Regression test keamanan", "Pipeline CI/CD (Tahap 2)", "WAF, IAM, KMS (Tahap 3)"]),
]
x = 0.7
for title, color, items in cols:
    box(slide, x, 2.15, 3.95, 4.2, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    box(slide, x, 2.15, 3.95, 0.55, color, rounded=False)
    text(slide, x + 0.2, 2.26, 3.5, 0.35, title, size=14, bold=True, color=WHITE)
    bullets(slide, x + 0.22, 2.95, 3.55, 3.2, items, size=11.5, bullet_color=color, spacing=9)
    x += 4.1
footer(slide)

# ===========================================================================
# 10. PIPELINE CI/CD
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 2 · Pipeline CI/CD", "GitHub Actions: setiap push dipindai otomatis sebelum boleh lanjut deploy.", "CI/CD Hardening")
labels = [("SAST", "SonarQube · Bandit\nCodeQL"), ("DAST", "OWASP ZAP\nbaseline"), ("SCA", "pip-audit\nTrivy"), ("SECRET", "Gitleaks"), ("TEST", "pytest\nsmoke test")]
x = 1.05
for tag, desc in labels:
    box(slide, x, 2.15, 2.0, 1.1, PALE_BLUE, line=RGBColor(0xBF, 0xDB, 0xFE))
    text(slide, x, 2.27, 2.0, 0.3, tag, size=12, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(slide, x, 2.65, 2.0, 0.55, desc, size=10, color=NAVY, align=PP_ALIGN.CENTER)
    if x < 8:
        arrow(slide, x + 2.05, 2.55, 0.25, 0.3)
    x += 2.3
arrow(slide, 6.45, 3.55, 0.35, 0.5, direction="down")
box(slide, 4.85, 4.2, 3.55, 0.9, NAVY)
text(slide, 4.85, 4.36, 3.55, 0.35, "SECURITY GATE", size=15, bold=True, color=CYAN, align=PP_ALIGN.CENTER)
text(slide, 4.85, 4.72, 3.55, 0.3, "blokir High / Critical", size=11, color=WHITE, align=PP_ALIGN.CENTER)
arrow(slide, 6.45, 5.3, 0.35, 0.5, direction="down")
box(slide, 4.15, 5.95, 4.95, 0.75, PALE_BLUE, line=RGBColor(0xBF, 0xDB, 0xFE))
text(slide, 4.15, 6.12, 4.95, 0.35, "Deploy GCP (Workload Identity Federation)", size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
footer(slide)

# ===========================================================================
# 11. HARDENING ACTIONS
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 2 · Hardening GitHub Actions", "Bukan hanya menambah scanner - pipeline-nya sendiri harus aman.", "CI/CD Hardening")
bullets(slide, 0.7, 2.15, 5.8, 4.3, [
    ("Least privilege: ", "default contents: read; izin tambahan hanya per job."),
    ("Tanpa pull_request_target: ", "mencegah kode dari fork mengeksekusi secret."),
    ("OIDC / WIF: ", "deploy GCP tanpa service account key JSON."),
    ("Concurrency + timeout: ", "run lama dibatalkan, job tidak menggantung."),
    ("Dependabot: ", "update otomatis untuk pip, Actions, dan Docker."),
    ("Artifact & SARIF: ", "hasil scan tersimpan untuk investigasi."),
], size=13.5, spacing=10)
box(slide, 6.9, 2.15, 5.75, 1.5, NAVY)
text(slide, 7.15, 2.33, 5.25, 0.35, "SECRETS MANAGEMENT", size=13, bold=True, color=CYAN)
text(slide, 7.15, 2.72, 5.25, 0.7, "SONAR_TOKEN · GCP_WORKLOAD_IDENTITY_PROVIDER · GCP_SERVICE_ACCOUNT disimpan di GitHub Secrets, tidak pernah masuk repo.",
     size=11, color=WHITE)
box(slide, 6.9, 3.85, 5.75, 1.5, PALE_BLUE, line=RGBColor(0xBF, 0xDB, 0xFE))
text(slide, 7.15, 4.03, 5.25, 0.35, "WORKFLOW YANG DIVALIDASI", size=13, bold=True, color=BLUE)
text(slide, 7.15, 4.42, 5.25, 0.7, "security.yml · deploy-gcp.yml · terraform.yml - lolos actionlint dan gitleaks.",
     size=11, color=NAVY)
box(slide, 6.9, 5.55, 5.75, 0.9, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
text(slide, 7.15, 5.72, 5.25, 0.6, "Repo: github.com/hafizh11-jpg/catatanku", size=12, bold=True, color=GRAY)
footer(slide)

# ===========================================================================
# 12. ARSITEKTUR GCP
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 3 · Arsitektur GCP", "Pertahanan berlapis: WAF di depan, IAM minimum di dalam, enkripsi di semua data.", "Cloud Security Posture")
# alur utama
flow = [("Internet", GRAY), ("Cloud Armor\nWAF", RED), ("Global Load\nBalancer + NEG", BLUE), ("Cloud Run\nCatatanKu", NAVY)]
x = 0.9
for i, (label, color) in enumerate(flow):
    box(slide, x, 2.2, 2.55, 1.0, color)
    text(slide, x + 0.1, 2.38 if "\n" in label else 2.5, 2.35, 0.65, label, size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    if i < 3:
        arrow(slide, x + 2.62, 2.55, 0.32, 0.28)
    x += 2.95
# layanan pendukung
support = [("Cloud KMS\n(CMEK, rotasi 90 hari)", AMBER), ("Secret Manager\n(CMEK)", GREEN), ("Cloud Storage\n(uploads, CMEK)", CYAN), ("Artifact Registry\n(image, CMEK)", BLUE)]
x = 0.9
for label, color in support:
    box(slide, x, 4.25, 2.7, 0.9, LIGHT, line=color)
    box(slide, x, 4.25, 0.1, 0.9, color, rounded=False)
    text(slide, x + 0.2, 4.43, 2.4, 0.55, label, size=10.5, bold=True, color=NAVY)
    x += 2.95
text(slide, 0.9, 5.65, 11.9, 0.9,
     "Cloud Run hanya menerima trafik dari load balancer (ingress internal). Semua request publik wajib melewati Cloud Armor, "
     "sedangkan layanan data diakses lewat service account runtime dengan izin minimum.",
     size=12, color=GRAY)
footer(slide)

# ===========================================================================
# 13. WAF
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 3 · WAF dengan Cloud Armor", "Filter serangan umum sebelum menyentuh aplikasi.", "Cloud Security Posture")
bullets(slide, 0.7, 2.15, 6.0, 4.2, [
    ("OWASP CRS: ", "SQLi, XSS, LFI, RFI, RCE, PHP, scanner detection, protocol attack, session fixation."),
    ("Rate limit: ", "100 request/menit per IP; kelebihan dibalas 429 dan IP di-ban 10 menit."),
    ("Adaptive protection: ", "deteksi DDoS layer 7 otomatis."),
    ("Logging: ", "log VERBOSE + JSON body parsing untuk forensik."),
    ("Default deny? ", "default allow setelah aturan berbahaya diblokir."),
], size=13.5, spacing=10)
box(slide, 6.95, 2.15, 5.7, 4.2, NAVY)
text(slide, 7.2, 2.35, 5.2, 0.4, "CONTOH ATURAN", size=13, bold=True, color=CYAN)
rules = [
    "priority 1000  deny  SQL Injection",
    "priority 1010  deny  XSS",
    "priority 1020  deny  LFI",
    "priority 1030  deny  RFI",
    "priority 1040  deny  RCE",
    "priority 2000  rate_based_ban 100/menit",
    "priority 2147483647  allow default",
]
for i, rule in enumerate(rules):
    text(slide, 7.2, 2.85 + i * 0.42, 5.2, 0.3, rule, size=10.5, color=RGBColor(0xCB, 0xD5, 0xE1), font="Consolas")
footer(slide)

# ===========================================================================
# 14. IAM
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 3 · IAM Least Privilege", "Tiga identitas, izin sempit, tanpa kunci statis.", "Cloud Security Posture")
table(slide, 0.7, 2.15, 12.0,
      ["Identitas", "Dipakai oleh", "Izin utama"],
      [
          ["catatanku-runtime", "Cloud Run", "secretAccessor (1 secret), objectAdmin (1 bucket), artifact reader, log writer"],
          ["catatanku-gh-deployer", "GitHub Actions deploy", "run.admin, artifactRegistry.writer, actAs hanya ke SA runtime"],
          ["catatanku-terraform", "Pipeline Terraform", "admin terbatas per layanan (run, KMS, secret, storage, compute, IAM pool)"],
      ],
      col_widths=[3.6, 3.0, 5.4], row_h=0.55, font_size=10.5)
box(slide, 0.7, 4.75, 12.0, 1.35, PALE_BLUE, line=RGBColor(0xBF, 0xDB, 0xFE))
text(slide, 0.95, 4.92, 11.5, 0.4, "Workload Identity Federation - tanpa service account key", size=14, bold=True, color=BLUE)
text(slide, 0.95, 5.3, 11.5, 0.7,
     "GitHub OIDC hanya dipercaya bila assertion.repository == repo pemilik. Tidak ada key JSON yang bisa dicuri dari secret.",
     size=11.5, color=NAVY)
text(slide, 0.7, 6.3, 12.0, 0.5, "Prinsip: satu service account satu tugas, actAs dibatasi, role diberikan per-resource bila memungkinkan.",
     size=11, italic=True, color=GRAY)
footer(slide)

# ===========================================================================
# 15. ENKRIPSI
# ===========================================================================
slide = new_slide()
header(slide, "Tahap 3 · Enkripsi dengan CMEK", "Data at-rest dienkripsi kunci milik sendiri, bukan kunci bawaan Google.", "Cloud Security Posture")
kpi(slide, 0.7, 2.15, 2.9, 1.35, "90 hari", "Rotasi kunci", AMBER, value_size=28)
kpi(slide, 3.85, 2.15, 2.9, 1.35, "3+", "Layanan ber-CMEK", BLUE)
kpi(slide, 7.0, 2.15, 2.9, 1.35, "AES-256", "Algoritma", GREEN, value_size=26)
kpi(slide, 10.15, 2.15, 2.5, 1.35, "A-E", "Rating target", GREEN, value_size=28)
bullets(slide, 0.7, 3.9, 6.2, 2.7, [
    ("Cloud KMS: ", "key ring + crypto key per region, rotasi otomatis, prevent_destroy."),
    ("Artifact Registry: ", "image container dienkripsi CMEK."),
    ("Secret Manager: ", "secret Flask dienkripsi CMEK."),
    ("Cloud Storage: ", "bucket uploads dengan CMEK, versioning, public access prevention."),
], size=13, spacing=9)
box(slide, 7.25, 3.9, 5.35, 2.65, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
text(slide, 7.5, 4.1, 4.9, 0.4, "KONTROL TAMBAHAN", size=13, bold=True, color=BLUE)
bullets(slide, 7.5, 4.55, 4.85, 1.8, [
    "Uniform bucket access",
    "Public access prevention",
    "Versioning + lifecycle 90 hari",
    "KMS IAM hanya untuk service agent",
], size=11.5, spacing=6)
footer(slide)

# ===========================================================================
# 16. DELIVERABLE
# ===========================================================================
slide = new_slide()
header(slide, "Hasil Akhir", "Tiga output sesuai ketentuan tugas.", "Deliverables")
cards = [
    ("TAHAP 1", "Laporan Audit", "Laporan_Audit_Keamanan_CatatanKu.docx\nLengkap: 4 alat, bukti eksploitasi, rekomendasi.", BLUE),
    ("TAHAP 2", "Repositori GitHub", "github.com/hafizh11-jpg/catatanku\nAplikasi, pipeline, Terraform, dokumentasi.", NAVY),
    ("TAHAP 3", "Presentasi Final", "Presentasi_Final_CatatanKu.pptx\n18 slide: audit, CI/CD, dan GCP posture.", CYAN),
]
x = 0.7
for tag, title, desc, color in cards:
    box(slide, x, 2.3, 3.95, 3.6, LIGHT, line=RGBColor(0xE2, 0xE8, 0xF0))
    box(slide, x, 2.3, 3.95, 0.12, color, rounded=False)
    text(slide, x + 0.3, 2.7, 3.3, 0.3, tag, size=11, bold=True, color=color)
    text(slide, x + 0.3, 3.05, 3.3, 0.5, title, size=19, bold=True, color=NAVY)
    text(slide, x + 0.3, 3.75, 3.35, 1.6, desc, size=11.5, color=GRAY)
    x += 4.1
text(slide, 0.7, 6.35, 11.9, 0.4, "Semua deliverable tersedia di repositori GitHub pada folder docs/.", size=12, italic=True, color=GRAY)
footer(slide)

# ===========================================================================
# 17. KESIMPULAN
# ===========================================================================
slide = new_slide()
header(slide, "Kesimpulan & Pelajaran Utama", None, "Penutup")
lessons = [
    ("Keamanan bukan satu alat. ", "SonarQube, ZAP, Bandit, dan pip-audit saling melengkapi - masing-masing punya blind spot."),
    ("Scanner bukan bukti. ", "10 celah hanya terkonfirmasi setelah diuji manual dengan payload terkontrol."),
    ("Perbaiki akar masalah. ", "Parameterized query, otorisasi terpusat, dan validasi input menutup banyak temuan sekaligus."),
    ("Otomasi gerbang keamanan. ", "Pipeline yang memindai setiap push mencegah regresi dan mempercepat respons."),
    ("Pertahanan berlapis di cloud. ", "WAF, IAM minimum, dan enkripsi CMEK melindungi aplikasi bahkan ketika kode belum sempurna."),
]
bullets(slide, 0.7, 2.1, 11.9, 4.2, lessons, size=15, spacing=14)
box(slide, 0.7, 6.0, 12.0, 0.75, NAVY)
text(slide, 0.95, 6.18, 11.5, 0.4, "Dari aplikasi yang sengaja rentan menjadi pipeline yang siap menjaga kualitas keamanan secara berkelanjutan.",
     size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
footer(slide)

# ===========================================================================
# 18. PENUTUP
# ===========================================================================
slide = new_slide(NAVY)
box(slide, 0, 0, 0.22, 7.5, BLUE, rounded=False)
text(slide, 0.9, 1.6, 11.5, 0.4, "TERIMA KASIH", size=14, bold=True, color=CYAN)
text(slide, 0.9, 2.1, 11.5, 1.4, "Ada pertanyaan?", size=54, bold=True, color=WHITE)
text(slide, 0.9, 3.6, 11.5, 0.6,
     "Semua bahan dapat diakses di repositori: github.com/hafizh11-jpg/catatanku",
     size=17, color=RGBColor(0xCB, 0xD5, 0xE1))
line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(4.55), Inches(2.0), Inches(0.06))
line.fill.solid(); line.fill.fore_color.rgb = CYAN; line.line.fill.background(); line.shadow.inherit = False
text(slide, 0.9, 5.0, 11.5, 1.0,
     "Hafizh Muhammad Hikmatiar  ·  230511096\nUniversitas Muhammadiyah Cirebon  ·  Keamanan Aplikasi dan Cloud",
     size=14, color=WHITE)

prs.save(OUT)
print("Presentasi tersimpan:", OUT)
