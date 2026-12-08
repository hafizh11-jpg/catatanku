"""Smoke test sederhana: memastikan aplikasi menyala dan halaman utama dapat diakses."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402


def test_login_page():
    client = app.test_client()
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Masuk" in response.data


def test_notes_requires_login():
    client = app.test_client()
    response = client.get("/notes")
    assert response.status_code == 302


def test_sqli_login_bypass():
    """Dokumentasi perilaku rentan: login bisa dilewati dengan SQL injection."""
    client = app.test_client()
    response = client.post(
        "/login", data={"username": "admin' -- ", "password": "apa saja"}
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/notes")
