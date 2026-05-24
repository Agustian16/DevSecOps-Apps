
<p align="center">
  <img src="https://img.shields.io/badge/DevSecOps-Dashboard-brightgreen?style=for-the-badge&logo=fastapi" alt="DevSecOps Dashboard"/>
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/FastAPI-0.104-009688?style=for-the-badge&logo=fastapi" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap" alt="Bootstrap"/>
</p>

# DevSecOps Dashboard

Aplikasi monitoring **DevSecOps** berbasis web yang memvisualisasikan seluruh pipeline CI/CD, health check services, integrasi tools keamanan, approval workflow, dan notifikasi alert — semuanya dalam satu dashboard terpusat.

Dibangun dengan **FastAPI** + **SQLAlchemy** + **Bootstrap 5 Dark Theme**, mendukung deployment di **Windows** maupun **Linux**.

---

## Arsitektur

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DevSecOps Dashboard                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │   Pipeline   │  │   Services   │  │ Integrations │              │
│  │   Monitor    │  │   Monitor    │  │  (Token/API)  │              │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │
│         │                 │                 │                       │
│  ┌──────┴───────┐  ┌──────┴───────┐  ┌──────┴───────┐              │
│  │   Approval   │  │    Alert     │  │    Admin     │              │
│  │   Workflow   │  │  Notif       │  │    Panel     │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
│                                                                     │
├────────────────────────── DATABASE (SQLite/PostgreSQL) ────────────┤
│                                                                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│  │   User   │ │ Pipeline │ │  Stage   │ │ Service  │ │  Alert   │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘ │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                             │
│  │Integration│ │ Approval │ │   ...    │                             │
│  └──────────┘ └──────────┘ └──────────┘                             │
└─────────────────────────────────────────────────────────────────────┘
```

### Alur Pipeline DevSecOps

```
[Push Code] → [Checkout] → [Dependency Scan - Trivy] → [SAST - Semgrep]
    → [Secret Scan - TruffleHog] → [Build & Unit Test]
    → [Container Image Scan ⚠️] → [Deploy Staging ⚠️]
    → [Integration Test] → [DAST ⚠️] → [Approval Production ⚠️]
    → [Deploy Production] → [Post-Deploy Monitor]
```

⚠️ = Membutuhkan **Approval** sebelum lanjut ke stage berikutnya.

---

## Fitur

| Fitur | Deskripsi |
|---|---|
| **Dashboard Overview** | Ringkasan pipeline, services, approvals pending, alert count |
| **Pipeline Management** | Buat, jalankan, dan monitor pipeline dengan 12 stage DevSecOps |
| **Flow Visualization** | Visual graph pipeline stage-by-stage dengan status real-time |
| **Stage Simulation** | Simulasi setiap stage (success/failed) untuk testing workflow |
| **Approval Workflow** | Stage kritis (image scan, deploy, DAST) memerlukan approval |
| **Service Monitoring** | Daftar services dengan health check otomatis + alert down |
| **Integrations Panel** | Input token, API key, IP address untuk GitHub, GitLab, SonarQube, Slack, Email, Jira, Jenkins, Kubernetes, dll |
| **Alert System** | Notifikasi realtime: pipeline status, service down, approval request |
| **User Management** | Multi-role: Admin (full access) dan User (terbatas) |
| **Dark Theme UI** | Bootstrap 5 dark theme, responsive, modern UI |

---

## Struktur Proyek

```
devsecops-dashboard/
│
├── app/                          # Root aplikasi
│   ├── __init__.py
│   ├── main.py                   # Entry point FastAPI + startup seed
│   ├── config.py                 # Konfigurasi (SECRET_KEY, DB, dll)
│   ├── database.py               # SQLAlchemy engine & session
│   ├── models.py                 # Semua model database (7 tabel)
│   │
│   ├── routes/                   # Router / endpoint handlers
│   │   ├── __init__.py
│   │   ├── auth.py               # Login, logout, JWT, hash password
│   │   ├── dashboard.py          # Overview dashboard
│   │   ├── pipelines.py          # CRUD pipeline + stage + simulasi
│   │   ├── services.py           # CRUD service + health check
│   │   ├── integrations.py       # CRUD token/API + test connection
│   │   ├── approvals.py          # Approve/reject stage approval
│   │   └── admin.py              # User management + settings
│   │
│   ├── templates/                # Jinja2 templates
│   │   ├── base.html             # Layout utama (navbar, sidebar)
│   │   ├── dashboard.html        # Halaman dashboard
│   │   ├── login.html            # Halaman login
│   │   ├── alerts.html           # Notifikasi alert
│   │   ├── pipelines/            # Template pipeline
│   │   ├── services/             # Template services
│   │   ├── integrations/         # Template integrations
│   │   ├── approvals/            # Template approvals
│   │   └── admin/                # Template admin panel
│   │
│   └── static/                   # File statis
│       ├── css/style.css         # Custom CSS
│       └── js/main.js            # Custom JS
│
├── requirements.txt              # Dependencies Python
├── run.py                        # Script untuk menjalankan aplikasi
└── README.md                     # Dokumentasi ini
```

---

## Instalasi

### Prasyarat

- Python 3.10 atau lebih baru
- pip (Python package manager)
- Git

---

### Instalasi di Windows

#### 1. Clone Repository

```powershell
git clone https://github.com/Agustian16/DevSecOps-Apps.git
cd DevSecOps-Apps
```

#### 2. Buat Virtual Environment (Opsional tapi disarankan)

```powershell
python -m venv venv
venv\Scripts\activate
```

#### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

#### 4. Jalankan Aplikasi

```powershell
python run.py
```

Atau jika ingin menentukan host/port:

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 5. Akses Dashboard

Buka browser: **[http://localhost:8000](http://localhost:8000)**

---

### Instalasi di Linux

#### 1. Clone Repository

```bash
git clone https://github.com/Agustian16/DevSecOps-Apps.git
cd DevSecOps-Apps
```

#### 2. Buat Virtual Environment (Opsional tapi disarankan)

```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 4. Jalankan Aplikasi

```bash
python3 run.py
```

Atau dengan `uvicorn` langsung:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 5. Akses Dashboard

Buka browser: **[http://localhost:8000](http://localhost:8000)**

---

## Login Default

| Role  | Username | Password |
|-------|----------|----------|
| Admin | `admin`  | `admin123` |
| User  | `user`   | `user123` |

> **Peringatan:** Ganti password default segera setelah pertama kali login untuk keamanan.

---

## Environment Variables (Opsional)

Buat file `.env` di root proyek untuk kustomisasi:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./devsecops.db
```

Untuk production, gunakan PostgreSQL:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/devsecops
```

---

## Integrasi Tools DevSecOps

Tools berikut dapat diintegrasikan melalui panel **Integrations**:

| Tool | Fungsi | Tipe Autentikasi |
|---|---|---|
| **GitHub** | Webhook trigger pipeline | Bearer Token |
| **GitLab** | Webhook trigger pipeline | Bearer Token |
| **SonarQube** | Code quality analysis | Bearer Token |
| **Trivy** | Dependency vulnerability scan | API Key |
| **Semgrep** | SAST static analysis | API Key |
| **TruffleHog** | Secret scanning | API Key |
| **Snyk** | Open source security | Bearer Token |
| **OWASP ZAP** | DAST penetration test | API Key |
| **Slack** | Notifikasi pipeline | Webhook URL |
| **Email/SMTP** | Email alert notification | Password |
| **Jira** | Issue tracking | Bearer Token |
| **Jenkins** | CI/CD orchestration | API Token |
| **Docker Registry** | Container image scan | Bearer Token |
| **Kubernetes** | Cluster monitoring | Bearer Token |

---

## Screenshoots

> *(Tambahkan screenshot dashboard di sini)*

---

## Tech Stack

- **Backend:** FastAPI (Python)
- **Database:** SQLAlchemy + SQLite (dev) / PostgreSQL (prod)
- **Auth:** JWT (python-jose)
- **Templating:** Jinja2
- **Frontend:** Bootstrap 5.3 (Dark Theme)
- **Icons:** Bootstrap Icons

---

## Lisensi

Proyek ini menggunakan lisensi MIT.

---

<p align="center">
  Dibuat dengan ❤️ untuk kebutuhan DevSecOps
</p>
