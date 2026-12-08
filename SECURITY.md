# Security Policy

## Lingkungan

Repositori ini adalah **laboratorium keamanan**. Aplikasi `CatatanKu` sengaja
mengandung banyak kerentanan (SQL Injection, RCE, XSS, IDOR, dan lainnya) untuk
keperluan pembelajaran. Jangan men-deploy aplikasi ini ke internet publik.

## Melaporkan Masalah

Jika Anda menemukan masalah yang **tidak disengaja** (misalnya kebocoran secret
nyata, kerentanan pada pipeline, atau konfigurasi Terraform yang berbahaya),
silakan buka issue privat atau hubungi pemilik repositori.

Jangan pernah menguji kerentanan terhadap sistem milik orang lain tanpa izin
tertulis. Seluruh pengujian dalam proyek ini dilakukan terhadap instance lokal
milik sendiri.

## Versi yang Didukung

| Versi | Didukung |
|-------|----------|
| main  | ✅ (hanya untuk pembelajaran) |
