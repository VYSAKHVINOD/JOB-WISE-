# JobWise - Job Portal & Career Platform

A full-featured web application built with **Django** connecting job seekers and hiring companies. Features comprehensive job search, company recruitment portals, interactive resume builder, user networking, and application tracking.

---

## 🚀 Features

- **Job Seeker Portal**:
  - Profile management, skills, qualifications, and portfolio links.
  - Job search, filtering by job type (full-time, part-time, internship, contract) and work mode (onsite, remote, hybrid).
  - One-click job applications with custom resumes and cover notes.
  - Interactive **Resume Builder** with multiple templates, live customization, and PDF export.
  - Peer networking, connection requests, and direct messaging.
  - Calendar event management for interviews and deadlines.

- **Company Portal**:
  - Company profile and branding management.
  - Post, edit, and manage job openings.
  - Review applicant profiles, download attached resumes, and update application statuses (Applied, Interview, Accepted, Rejected).
  - Community feed to share company updates, images, and videos.

- **Admin Dashboard**:
  - Manage users, monitor postings, and broadcast announcements.

---

## 🛠️ Tech Stack

- **Backend**: Python 3, Django 6
- **Database**: SQLite (Development) / PostgreSQL compatible
- **Document Generation**: WeasyPrint, ReportLab, pyHanko
- **Frontend**: HTML5, CSS3, JavaScript

---

## 📦 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/jobwise.git
cd jobwise
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables
Copy the example environment file:
```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

### 5. Run Migrations
```bash
python manage.py migrate
```

### 6. (Optional) Seed Sample Demo Data
To instantly populate the database with demo accounts (Admin, Company, Jobseeker, and Sample Jobs):
```bash
python manage.py seed_demo_data
```

#### Demo Credentials:
| Role | Username | Password | Notes |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `Admin@123` | Django Admin & Superuser |
| **Company** | `techcorp` | `Demo@123` | TechCorp Solutions (Sample jobs posted) |
| **Job Seeker** | `john_seeker` | `Demo@123` | Complete candidate profile & skills |

Or create your own admin account manually:
```bash
python manage.py createsuperuser
```

### 7. Run the Development Server
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000` in your browser.

---

## 📁 Project Structure

```
jobwise/
├── jobwise/                  # Django project settings & root URLs
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── myapp/                    # Core application
│   ├── management/commands/  # Management scripts (e.g. seed_demo_data)
│   ├── migrations/           # Database migrations
│   ├── static/               # App static assets
│   ├── templates/            # HTML templates
│   ├── models.py             # Database models
│   ├── views.py              # Application views & logic
│   └── urls.py               # App routing
├── media/                    # Local media uploads (Ignored in Git)
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── manage.py                 # Django management runner
├── README.md                 # Project documentation
└── requirements.txt          # Python dependencies
```

---

## 🔒 Security & Privacy Notice

- `db.sqlite3` and `media/` uploads are excluded from this repository via `.gitignore` to protect personal user data.
- Never commit secret keys or production passwords to version control. Use `.env` for configuration.

---

## 📄 License
This project is open source and available under the [MIT License](LICENSE).
