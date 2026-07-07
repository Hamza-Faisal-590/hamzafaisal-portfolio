# Hamza Faisal — AI Developer Portfolio

A **fully-featured full-stack portfolio website** built with FastAPI + SQLite + Jinja2.

---

## 🚀 Quick Start

### Step 1 — Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the server
```bash
# Linux / Mac
bash start.sh

# Windows
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 3 — Open in browser
- **Portfolio:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin
- **Blog:** http://localhost:8000/blog

---

## 🔐 Admin Login

| Field    | Value     |
|----------|-----------|
| Username | `hamzafolio`   |
| Password | `Fhoxr7720` |

> ⚠️ **Change the password** before deploying! Open `main.py` and update `ADMIN_PASS` and `SECRET_KEY`.

---

## 📁 Project Structure

```
hamza-portfolio/
├── main.py              ← FastAPI app (all routes)
├── database.py          ← SQLAlchemy models + seed data
├── requirements.txt     ← Python dependencies
├── start.sh             ← Easy start script
├── portfolio.db         ← SQLite database (auto-created)
├── static/
│   ├── css/style.css    ← All styles
│   └── js/main.js       ← Typing animation, scroll reveal, form AJAX
└── templates/
    ├── index.html            ← Main portfolio page
    ├── blog.html             ← Blog listing
    ├── blog_detail.html      ← Single blog post
    ├── admin_login.html      ← Admin login
    ├── admin_dashboard.html  ← Admin home
    ├── admin_contacts.html   ← View messages
    ├── admin_projects.html   ← Manage projects
    ├── admin_project_form.html
    ├── admin_blog.html       ← Manage blog posts
    ├── admin_blog_form.html
    └── admin_settings.html   ← Edit site content
```

---

## ✨ Features

### Public Portfolio
- **Hero** — Animated typing effect, futuristic dark theme
- **About** — Bio, stats (editable from admin)
- **Skills** — Animated progress bars, grouped by category
- **Projects** — 6 cards with tags, links
- **Blog** — Article cards → full detail page
- **Contact** — AJAX form (saves to database, no page reload)

### Admin Panel (`/admin`)
| Page | What you can do |
|------|----------------|
| Dashboard | Stats overview + recent messages |
| Messages | Read, mark as read, delete contact form submissions |
| Projects | Add / Edit / Delete projects |
| Blog Posts | Write, edit, publish, delete articles |
| Settings | Edit your name, bio, stats, email, social links |

---

## 🌐 Deployment

### Deploy on Railway / Render / VPS

1. Push to GitHub
2. Set `SECRET_KEY` as an environment variable
3. Use `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Change admin password
Open `main.py`, line 27:
```python
ADMIN_PASS = "your-new-secure-password"
```

### Custom domain
Point your domain DNS to the server IP, then use Nginx as a reverse proxy.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| Database | SQLite via SQLAlchemy |
| Templates | Jinja2 |
| Auth | JWT (python-jose) |
| Frontend | Vanilla HTML/CSS/JS |
| Fonts | Orbitron + Space Mono + Inter |

---

Built with ❤️ by Hamza Faisal — Lahore, Pakistan
