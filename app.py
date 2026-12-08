"""
CatatanKu - Aplikasi catatan & berbagi file.

PERINGATAN
==========
Aplikasi ini SENGAJA dibuat penuh celah keamanan untuk keperluan
pendidikan (Vulnerability Assessment, SAST, DAST, dan secure CI/CD).
JANGAN pernah dijalankan di lingkungan produksi atau dengan data nyata.

Setiap celah ditandai dengan komentar "# VULN:" agar mudah dipetakan
ke temuan OWASP ZAP / SonarQube pada laporan audit.
"""

import base64
import hashlib
import os
import pickle
import sqlite3
import subprocess

import requests
import yaml
from flask import (
    Flask,
    g,
    jsonify,
    make_response,
    redirect,
    render_template,
    render_template_string,
    request,
    send_from_directory,
    session,
    url_for,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "app.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")

app = Flask(__name__)

# VULN: A02 - secret key lemah & hardcoded di source code.
app.secret_key = "secret123"

# VULN: A05 - debug mode aktif + stack trace dibocorkan ke pengguna.
app.config["DEBUG"] = True
app.config["PROPAGATE_EXCEPTIONS"] = True

os.makedirs(UPLOAD_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def md5_hash(value: str) -> str:
    # VULN: A02 - MD5 tanpa salt untuk menyimpan password.
    return hashlib.md5(value.encode()).hexdigest()


def current_user():
    if "user_id" not in session:
        return None
    row = get_db().execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()
    return row


# ---------------------------------------------------------------------------
# Halaman utama
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    if current_user():
        return redirect(url_for("notes"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        db = get_db()
        # VULN: A04 - tidak ada validasi kekuatan password, tidak ada rate limit.
        db.execute(
            "INSERT INTO users (username, password, is_admin) VALUES (?, ?, 0)",
            (username, md5_hash(password)),
        )
        db.commit()
        return redirect(url_for("login"))
    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # VULN: A03 - SQL Injection lewat penggabungan string.
        query = (
            "SELECT * FROM users WHERE username = '"
            + username
            + "' AND password = '"
            + md5_hash(password)
            + "'"
        )
        try:
            row = get_db().execute(query).fetchone()
        except Exception as exc:  # noqa: BLE001
            # VULN: A05 - pesan error SQL mentah ditampilkan ke pengguna.
            return "<pre>SQL Error: %s</pre><p>Query: %s</p>" % (exc, query), 500

        if row:
            session["user_id"] = row["id"]
            session["username"] = row["username"]
            session["is_admin"] = row["is_admin"]
            # VULN: A01 - open redirect lewat parameter "next".
            next_url = request.args.get("next") or "/notes"
            return redirect(next_url)

        # VULN: A07 - pesan error membedakan username ada / tidak (enumerasi).
        exists = get_db().execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        error = (
            "Password salah untuk user '%s'" % username
            if exists
            else "Username '%s' tidak ditemukan" % username
        )
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Catatan
# ---------------------------------------------------------------------------
@app.route("/notes")
def notes():
    user = current_user()
    if not user:
        return redirect(url_for("login"))

    q = request.args.get("q", "")
    rows = []
    if q:
        # VULN: A03 - SQL Injection pada fitur pencarian.
        query = "SELECT * FROM notes WHERE title LIKE '%" + q + "%' OR content LIKE '%" + q + "%'"
        rows = get_db().execute(query).fetchall()
    else:
        rows = get_db().execute(
            "SELECT * FROM notes WHERE owner_id = ?", (user["id"],)
        ).fetchall()
    # VULN: A03 - parameter "q" dirender kembali tanpa escaping (reflected XSS).
    return render_template("notes.html", notes=rows, q=q, user=user)


@app.route("/note/<int:note_id>")
def note_detail(note_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    # VULN: A01 - IDOR: tidak ada pengecekan kepemilikan catatan.
    note = get_db().execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if not note:
        return "Catatan tidak ditemukan", 404
    return render_template("note.html", note=note, user=user)


@app.route("/note/new", methods=["GET", "POST"])
def note_new():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form.get("title", "")
        content = request.form.get("content", "")
        db = get_db()
        db.execute(
            "INSERT INTO notes (owner_id, title, content, is_private) VALUES (?, ?, ?, ?)",
            (user["id"], title, content, 1 if request.form.get("private") else 0),
        )
        db.commit()
        return redirect(url_for("notes"))
    return render_template("note_form.html", note=None)


@app.route("/note/<int:note_id>/edit", methods=["GET", "POST"])
def note_edit(note_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    note = get_db().execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if not note:
        return "Catatan tidak ditemukan", 404
    if request.method == "POST":
        # VULN: A01 - semua user bisa mengedit catatan milik orang lain (IDOR).
        db = get_db()
        db.execute(
            "UPDATE notes SET title = ?, content = ? WHERE id = ?",
            (request.form.get("title", ""), request.form.get("content", ""), note_id),
        )
        db.commit()
        return redirect(url_for("note_detail", note_id=note_id))
    return render_template("note_form.html", note=note)


@app.route("/note/<int:note_id>/delete")
def note_delete(note_id):
    # VULN: A01 - aksi state-changing lewat GET + tanpa cek otorisasi (CSRF + IDOR).
    db = get_db()
    db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    db.commit()
    return redirect(url_for("notes"))


# ---------------------------------------------------------------------------
# Upload & download file
# ---------------------------------------------------------------------------
@app.route("/upload", methods=["GET", "POST"])
def upload():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    message = None
    if request.method == "POST":
        uploaded = request.files.get("file")
        if uploaded and uploaded.filename:
            # VULN: A01 - path traversal pada nama file (tanpa secure_filename).
            destination = os.path.join(UPLOAD_DIR, uploaded.filename)
            uploaded.save(destination)
            message = "File tersimpan: " + destination
    files = os.listdir(UPLOAD_DIR)
    return render_template("upload.html", files=files, message=message)


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    # File di-serve apa adanya -> HTML/JS yang di-upload ikut dieksekusi (stored XSS).
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/download")
def download():
    # VULN: A01 - path traversal pada parameter "file".
    filename = request.args.get("file", "")
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "rb") as handle:
        data = handle.read()
    response = make_response(data)
    response.headers["Content-Disposition"] = "attachment; filename=" + filename
    return response


# ---------------------------------------------------------------------------
# Panel admin
# ---------------------------------------------------------------------------
@app.route("/admin")
def admin():
    # VULN: A01 - panel admin tidak mengecek autentikasi maupun role.
    users = get_db().execute("SELECT * FROM users").fetchall()
    notes = get_db().execute("SELECT * FROM notes").fetchall()
    output = None
    if request.args.get("dir"):
        # VULN: A03 - command injection lewat parameter "dir".
        cmd = "tar czf /tmp/backup.tgz " + request.args["dir"]
        try:
            output = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT).decode()
        except subprocess.CalledProcessError as exc:
            output = exc.output.decode()
    return render_template("admin.html", users=users, notes=notes, output=output)


# ---------------------------------------------------------------------------
# Tools (ping, fetch URL, import, greeting)
# ---------------------------------------------------------------------------
@app.route("/tools")
def tools():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    return render_template("tools.html", user=user)


@app.route("/tools/ping")
def tools_ping():
    host = request.args.get("host", "127.0.0.1")
    # VULN: A03 - OS command injection.
    output = subprocess.check_output("ping -c 1 " + host, shell=True, stderr=subprocess.STDOUT).decode(errors="replace")
    return "<pre>%s</pre><a href='/tools'>Kembali</a>" % output


@app.route("/tools/fetch")
def tools_fetch():
    url = request.args.get("url", "http://example.com")
    # VULN: A10 - SSRF: server mengambil URL sembarang (termasuk alamat internal).
    response = requests.get(url, timeout=5)
    return "<pre>%s</pre>" % response.text[:5000]


@app.route("/tools/greet")
def tools_greet():
    name = request.args.get("name", "tamu")
    # VULN: A03 - Server Side Template Injection (SSTI).
    return render_template_string("Halo, " + name + "!")


@app.route("/tools/import", methods=["POST"])
def tools_import():
    # VULN: A08 - deserialisasi data tidak tepercaya dengan pickle (RCE).
    payload = request.form.get("payload", "")
    data = pickle.loads(base64.b64decode(payload))
    return "Imported: %r" % (data,)


@app.route("/tools/yaml", methods=["POST"])
def tools_yaml():
    # VULN: A08 - yaml.load dengan Loader penuh dapat mengeksekusi objek Python.
    document = request.form.get("yaml", "")
    data = yaml.load(document, Loader=yaml.Loader)
    return "YAML loaded: %r" % (data,)


# ---------------------------------------------------------------------------
# API & autentikasi lainnya
# ---------------------------------------------------------------------------
@app.route("/api/users")
def api_users():
    # VULN: A01/A02 - data user + hash password terekspos tanpa autentikasi.
    users = get_db().execute("SELECT id, username, password, is_admin FROM users").fetchall()
    return jsonify([dict(row) for row in users])


@app.route("/api/notes/<int:note_id>")
def api_note(note_id):
    # VULN: A01 - IDOR lewat API tanpa autentikasi.
    note = get_db().execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    if not note:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(note))


@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    link = None
    if request.method == "POST":
        username = request.form.get("username", "")
        # VULN: A07 - token reset password dapat diprediksi (MD5 dari username).
        token = hashlib.md5(("reset-" + username).encode()).hexdigest()
        link = "/reset/%s/%s" % (username, token)
    return render_template("forgot.html", link=link)


@app.route("/reset/<username>/<token>", methods=["GET", "POST"])
def reset_password(username, token):
    expected = hashlib.md5(("reset-" + username).encode()).hexdigest()
    if token != expected:
        return "Token tidak valid", 400
    message = None
    if request.method == "POST":
        new_password = request.form.get("password", "")
        db = get_db()
        db.execute(
            "UPDATE users SET password = ? WHERE username = ?",
            (md5_hash(new_password), username),
        )
        db.commit()
        message = "Password berhasil diubah, silakan login."
    return render_template("reset.html", message=message, username=username)


@app.route("/redirect")
def open_redirect():
    # VULN: A01 - open redirect.
    return redirect(request.args.get("next", "/"))


@app.errorhandler(404)
def not_found(error):
    return render_template_string("<h1>404</h1><p>%s tidak ditemukan</p>" % request.path), 404


if __name__ == "__main__":
    # VULN: A05 - bind ke semua interface + debug + tanpa HTTPS.
    app.run(host="0.0.0.0", port=5000, debug=True)
