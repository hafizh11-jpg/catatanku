# CatatanKu

> **PERINGATAN:** Aplikasi ini **sengaja dibuat rentan** untuk keperluan pembelajaran
> Keamanan Aplikasi dan Cloud. Jangan pernah men-deploy-nya ke produksi atau memakai data nyata.

Aplikasi web catatan dan berbagi file berbasis **Flask + SQLite**, dilengkapi pipeline
**GitHub Actions** untuk pemindaian keamanan otomatis dan konfigurasi **GCP** (Cloud Run,
Cloud Armor WAF, IAM least privilege, dan enkripsi CMEK) lewat Terraform.

Proyek ini adalah deliverable tugas:

| Tahap | Fokus | Output |
|-------|-------|--------|
| 1 | Vulnerability Assessment (ZAP + SonarQube) | `docs/Laporan_Audit_Keamanan_CatatanKu.docx` |
| 2 | Pipeline CI/CD Hardening | Repositori ini (GitHub Actions) |
| 3 | Cloud Security Posture (WAF, IAM, Enkripsi) | `terraform/gcp/` + `docs/Presentasi_Final_CatatanKu.pptx` |

---

## Daftar Isi

- [Fitur](#fitur)
- [Kerentanan yang Sengaja Ditanam](#kerentanan-yang-sengaja-ditanam)
- [Arsitektur](#arsitektur)
- [Menjalankan Lokal](#menjalankan-lokal)
- [Audit Keamanan Lokal](#audit-keamanan-lokal)
- [Pipeline CI/CD](#pipeline-cicd)
- [Cloud Security Posture di GCP](#cloud-security-posture-di-gcp)
- [Struktur Repositori](#struktur-repositori)
- [Penulis](#penulis)
- [Disclaimer](#disclaimer)

---

## Fitur

- Registrasi & login (session cookie)
- CRUD catatan pribadi, catatan privat, pencarian
- Unggah & unduh berkas
- Panel admin (daftar user, catatan, backup direktori)
- Tools internal: ping host, fetch URL, sapaan, import pickle/YAML
- API JSON (`/api/users`, `/api/notes/<id>`)
- Reset password dengan token

## Kerentanan yang Sengaja Ditanam

Setiap celah ditandai `# VULN:` pada kode dan dipetakan ke OWASP Top 10:2021.
Detail lengkap beserta bukti ada di [laporan audit](docs/Laporan_Audit_Keamanan_CatatanKu.docx).

| # | Kerentanan | Lokasi | OWASP 2021 | Severity |
|---|------------|--------|------------|----------|
| 1 | SQL Injection (login & search) | `app.py` `/login`, `/notes` | A03 | Critical |
| 2 | Insecure Deserialization (pickle) | `/tools/import` | A08 | Critical |
| 3 | OS Command Injection | `/admin`, `/tools/ping` | A03 | Critical |
| 4 | Server-Side Template Injection | `/tools/greet` | A03 | Critical |
| 5 | IDOR catatan privat & admin tanpa otorisasi | `/note/<id>`, `/admin` | A01 | High |
| 6 | Reflected & Stored XSS | `/notes`, `/note/<id>` | A03 | High |
| 7 | Path Traversal (upload & download) | `/upload`, `/download` | A01 | High |
| 8 | SSRF | `/tools/fetch` | A10 | High |
| 9 | Password MD5 tanpa salt | `app.py`, `seed.py` | A02 | High |
| 10 | Secret key hardcoded (`secret123`) | `app.py` | A02 | High |
| 11 | Debug mode + Werkzeug debugger | `app.py` | A05 | High |
| 12 | Open redirect | `/login?next=`, `/redirect` | A01 | Medium |
| 13 | Token reset password dapat diprediksi | `/forgot`, `/reset` | A04/A07 | Medium |
| 14 | Tanpa rate limit / lockout | `/login` | A04 | Medium |
| 15 | Security headers tidak ada, cookie tanpa flags | global | A05 | Medium |
| 16 | Dependensi usang (Flask, requests) | `requirements.txt` | A06 | Medium |
| 17 | Tanpa logging & monitoring keamanan | global | A09 | Medium |

## Arsitektur

```
Pengguna (Internet)
        |
        v
Cloud Armor WAF  --(deny SQLi/XSS/RCE, rate limit)-->  403/429
        |
        v
Global HTTPS Load Balancer + Serverless NEG
        |
        v
Cloud Run (ingress: internal load balancer saja)
        |
        +--> Secret Manager (SECRET_KEY, CMEK)
        +--> Cloud Storage (uploads, CMEK)
        +--> Artifact Registry (image, CMEK)
        +--> Cloud KMS (kunci enkripsi, rotasi 90 hari)
```

- **WAF** : Cloud Armor dengan OWASP CRS (SQLi, XSS, LFI, RFI, RCE, scanner, protocol attack), rate limit 100 req/menit per IP, adaptive protection.
- **IAM** : service account terpisah (runtime, deployer, terraform), Workload Identity Federation (tanpa key JSON), `actAs` dibatasi ke SA runtime saja.
- **Enkripsi** : CMEK Cloud KMS untuk Artifact Registry, Secret Manager, dan GCS; rotasi kunci 90 hari.

## Menjalankan Lokal

Prasyarat: **Python 3.12+**, **Podman** (untuk scan), **Homebrew** (opsional untuk tool CLI).

```bash
# 1. Virtualenv + dependensi
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Inisialisasi database contoh
.venv/bin/python seed.py

# 3. Jalankan aplikasi (staging lokal)
.venv/bin/python app.py
# buka http://127.0.0.1:5000
# akun demo: admin/admin123, budi/password123, siti/qwerty123
```

Atau dengan Podman:

```bash
podman build -f Containerfile -t catatanku .
podman run --rm -p 5000:5000 catatanku
```

## Audit Keamanan Lokal

```bash
# SAST Python
bandit -r app.py seed.py

# SCA
pip-audit -r requirements.txt

# DAST (aplikasi harus berjalan)
./scripts/run_zap.sh

# SonarQube (server + scanner via Podman)
./scripts/run_sonar.sh
```

Hasil scan tersimpan di `docs/audit/` (ZAP JSON, SonarQube issues/measures,
Bandit, pip-audit, dan bukti eksploitasi di `docs/audit/evidence/`).

## Pipeline CI/CD

Workflow: [`.github/workflows/security.yml`](.github/workflows/security.yml)

| Job | Alat | Fungsi |
|-----|------|--------|
| `sast-sonarqube` | SonarQube | Analisis kode + quality gate |
| `sast-bandit` | Bandit | SAST Python, upload SARIF ke Code Scanning |
| `sast-codeql` | CodeQL | Analisis semantik bawaan GitHub |
| `sca-pip-audit` | pip-audit | Audit dependensi terhadap advisory |
| `secrets-gitleaks` | Gitleaks | Deteksi secret yang tidak sengaja di-commit |
| `dast-zap` | OWASP ZAP | Baseline scan terhadap aplikasi yang berjalan |
| `container-trivy` | Trivy | Scan image container (OS + library) |
| `security-gate` | agregator | Gerbang High/Critical sebelum merge |
| `test` | pytest | Smoke test fungsional |

**Prinsip hardening yang diterapkan:**

- `permissions: contents: read` secara default; hak tambahan hanya per job.
- Tidak memakai `pull_request_target` (mencegah eksekusi kode dari fork dengan secret).
- `concurrency` untuk membatalkan run lama.
- Semua action pihak ketiga dipin ke versi rilis; secret tidak pernah di-echo.
- Deploy GCP memakai **OIDC Workload Identity Federation**, bukan service account key.
- Dependabot untuk pip, GitHub Actions, dan Docker.

**Secrets yang perlu diatur** (Settings > Secrets and variables > Actions):

| Nama | Jenis | Keterangan |
|------|-------|------------|
| `SONAR_TOKEN` | secret | Token SonarQube / SonarCloud |
| `SONAR_HOST_URL` | secret | URL server SonarQube |
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | secret | Output Terraform `workload_identity_provider` |
| `GCP_SERVICE_ACCOUNT` | secret | Output Terraform `deployer_service_account` |
| `GCP_PROJECT_ID` | variable | ID project GCP |
| `GCP_REGION` | variable | misal `asia-southeast2` |
| `STAGING_URL` | variable | URL staging di belakang load balancer |
| `TF_STATE_BUCKET` | variable | Bucket GCS untuk state Terraform |
| `SONAR_ENABLED` | variable | `true` untuk menjalankan job SonarQube |
| `CODE_SCANNING_ENABLED` | variable | `true` bila repo publik atau GitHub Advanced Security aktif (CodeQL/SARIF) |
| `GCP_ENABLED` | variable | `true` setelah kredensial GCP dikonfigurasi |

> Repo ini kini **public**, sehingga GitHub Code Scanning (CodeQL dan upload SARIF) tersedia gratis. Bila repo dijadikan private kembali,
> fitur tersebut butuh GitHub Advanced Security, sehingga job
> tersebut dilewati secara default. Set
> `CODE_SCANNING_ENABLED=true` (lalu jalankan ulang pipeline) untuk mengaktifkannya.

## Cloud Security Posture di GCP

Workflow: [`.github/workflows/terraform.yml`](.github/workflows/terraform.yml)
Konfigurasi: [`terraform/gcp/`](terraform/gcp/)

```bash
cd terraform/gcp
cp terraform.tfvars.example terraform.tfvars   # sesuaikan project_id & github_repo
tofu init -backend-config="bucket=<bucket-state>" -backend-config="prefix=catatanku"
tofu plan -out=tfplan
tofu apply tfplan
```

Langkah manual yang tidak bisa dikerjakan dari mesin ini (butuh akun GCP berbayar)
didokumentasikan pada `instruksi.md` di folder induk deliverable.

## Struktur Repositori

```
.
├── app.py                     # aplikasi Flask (sengaja rentan)
├── seed.py, schema.sql        # database contoh
├── requirements.txt
├── Containerfile              # image aplikasi
├── sonar-project.properties
├── tests/test_smoke.py
├── scripts/
│   ├── collect_evidence.sh    # bukti eksploitasi manual
│   ├── run_zap.sh
│   └── run_sonar.sh
├── .github/
│   ├── workflows/security.yml
│   ├── workflows/deploy-gcp.yml
│   ├── workflows/terraform.yml
│   └── dependabot.yml
├── terraform/gcp/             # WAF, IAM, KMS, Cloud Run, LB (Tahap 3)
└── docs/
    ├── Laporan_Audit_Keamanan_CatatanKu.docx
    ├── Presentasi_Final_CatatanKu.pptx
    ├── audit/                 # hasil scan & bukti
    └── generate/              # skrip pembuat laporan & presentasi
```

## Penulis

**Hafizh Muhammad Hikmatiar** - NIM 230511096
Universitas Muhammadiyah Cirebon - Keamanan Aplikasi dan Cloud

## Disclaimer

Proyek ini dibuat untuk tujuan edukasi. Seluruh pengujian dilakukan terhadap
aplikasi milik sendiri dengan data dummy. Penulis tidak bertanggung jawab atas
penyalahgunaan. Jika ingin memakai pola dari repo ini, ganti seluruh bagian rentan
sebelum dipakai.
