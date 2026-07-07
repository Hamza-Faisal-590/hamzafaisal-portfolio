from fastapi import FastAPI, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
import re
import os

from database import (
    engine, Base, SessionLocal, get_db, seed_data, run_migrations,
    Contact, Project, BlogPost, Skill, SiteSettings, NewsletterSubscriber
)

# ── App setup ──────────────────────────────────────────────────────────────
app = FastAPI(title="Hamza Faisal Portfolio")
Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ── Auth ───────────────────────────────────────────────────────────────────
SECRET_KEY   = os.environ.get("SECRET_KEY", "change-this-in-production")
ALGORITHM    = "HS256"
ADMIN_USER   = os.environ.get("ADMIN_USER", "hamzafolio")
ADMIN_PASS   = os.environ.get("ADMIN_PASS", "change-this-in-production")
pwd_ctx      = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
HASHED_PASS  = pwd_ctx.hash(ADMIN_PASS)


def create_token(data: dict):
    exp = datetime.utcnow() + timedelta(hours=8)
    return jwt.encode({**data, "exp": exp}, SECRET_KEY, algorithm=ALGORITHM)


def get_current_admin(request: Request):
    token = request.cookies.get("admin_token")
    if not token:
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("sub") != ADMIN_USER:
            raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    except JWTError:
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    return payload


def get_settings(db: Session) -> dict:
    rows = db.query(SiteSettings).all()
    return {r.key: r.value for r in rows}


# ── Seed on startup ────────────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    db = SessionLocal()
    run_migrations()
    seed_data(db)
    db.close()


# ══════════════════════════════════════════════════════════════════════════
#  PUBLIC ROUTES
# ══════════════════════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    s        = get_settings(db)
    skills   = db.query(Skill).order_by(Skill.category, Skill.sort_order).all()
    projects = db.query(Project).filter_by(is_featured=True).all()
    blogs    = db.query(BlogPost).filter_by(is_published=True).order_by(BlogPost.created_at.desc()).limit(3).all()

    # Group skills by category
    skill_cats = {}
    for sk in skills:
        skill_cats.setdefault(sk.category, {"icon": sk.icon, "skills": []})
        skill_cats[sk.category]["skills"].append(sk)

    return templates.TemplateResponse(request, "index.html", {
        "request":    request,
        "s":          s,
        "skill_cats": skill_cats,
        "projects":   projects,
        "blogs":      blogs,
    })


@app.get("/blog", response_class=HTMLResponse)
def blog_list(request: Request, db: Session = Depends(get_db), search: str = "", category: str = ""):
    query = db.query(BlogPost).filter_by(is_published=True)
    if search:
        query = query.filter(
            BlogPost.title.contains(search) | BlogPost.excerpt.contains(search) | BlogPost.content.contains(search)
        )
    if category:
        query = query.filter_by(category=category)
    posts = query.order_by(BlogPost.created_at.desc()).all()
    # Get all categories
    categories = [r[0] for r in db.query(BlogPost.category).filter_by(is_published=True).distinct().all()]
    s     = get_settings(db)
    return templates.TemplateResponse(request, "blog.html", {
        "posts": posts, "s": s,
        "categories": categories, "search": search, "active_cat": category
    })


@app.get("/blog/{slug}", response_class=HTMLResponse)
def blog_detail(slug: str, request: Request, db: Session = Depends(get_db)):
    post = db.query(BlogPost).filter_by(slug=slug, is_published=True).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    # Track view
    post.views = (post.views or 0) + 1
    db.commit()
    s = get_settings(db)
    # Related posts (same category, excluding current)
    related = db.query(BlogPost).filter(
        BlogPost.category == post.category,
        BlogPost.slug != slug,
        BlogPost.is_published == True
    ).limit(2).all()
    return templates.TemplateResponse(request, "blog_detail.html", {"post": post, "s": s, "related": related})


@app.post("/subscribe")
async def newsletter_subscribe(
    request: Request,
    email: str = Form(...),
    name:  str = Form(""),
    db:    Session = Depends(get_db)
):
    existing = db.query(NewsletterSubscriber).filter_by(email=email).first()
    if existing:
        return JSONResponse({"success": False, "message": "Already subscribed!"})
    db.add(NewsletterSubscriber(email=email, name=name))
    db.commit()
    return JSONResponse({"success": True, "message": "Thanks for subscribing!"})


@app.post("/contact")
async def send_contact(
    request:  Request,
    name:     str = Form(...),
    email:    str = Form(...),
    subject:  str = Form(...),
    message:  str = Form(...),
    db:       Session = Depends(get_db)
):
    contact = Contact(name=name, email=email, subject=subject, message=message)
    db.add(contact)
    db.commit()
    return JSONResponse({"success": True, "message": "Message sent successfully!"})



@app.get("/project/{pid}", response_class=HTMLResponse)
def project_detail(pid: int, request: Request, db: Session = Depends(get_db)):
    import json as _json
    p = db.query(Project).get(pid)
    if not p:
        raise HTTPException(status_code=404, detail="Project not found")
    s = get_settings(db)
    # Parse JSON fields safely
    try:
        reqs = _json.loads(p.requirements or "[]")
    except Exception:
        reqs = []
    try:
        feats = _json.loads(p.features or "[]")
    except Exception:
        feats = []
    tags = [t.strip() for t in (p.tags or "").split(",") if t.strip()]
    return templates.TemplateResponse(request, "project_detail.html", {
        "p": p, "s": s, "reqs": reqs, "feats": feats, "tags": tags,
    })


# ══════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTES
# ══════════════════════════════════════════════════════════════════════════

@app.get("/admin/login", response_class=HTMLResponse)
def admin_login(request: Request):
    return templates.TemplateResponse(request, "admin_login.html", {"error": None})


@app.post("/admin/login")
def admin_login_post(
    request:  Request,
    username: str = Form(...),
    password: str = Form(...),
):
    if username != ADMIN_USER or not pwd_ctx.verify(password, HASHED_PASS):
        return templates.TemplateResponse(request, "admin_login.html", {"error": "Invalid credentials"})
    token    = create_token({"sub": username})
    response = RedirectResponse("/admin", status_code=302)
    response.set_cookie("admin_token", token, httponly=True, max_age=28800)
    return response


@app.get("/admin/logout")
def admin_logout():
    response = RedirectResponse("/admin/login", status_code=302)
    response.delete_cookie("admin_token")
    return response


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    contacts_unread  = db.query(Contact).filter_by(is_read=False).count()
    contacts_total   = db.query(Contact).count()
    projects_count   = db.query(Project).count()
    posts_count      = db.query(BlogPost).count()
    subscribers_count = db.query(NewsletterSubscriber).count()
    recent_contacts  = db.query(Contact).order_by(Contact.created_at.desc()).limit(5).all()
    return templates.TemplateResponse(request, "admin_dashboard.html", {
        "request":            request,
        "contacts_unread":    contacts_unread,
        "contacts_total":     contacts_total,
        "projects_count":     projects_count,
        "posts_count":        posts_count,
        "subscribers_count":  subscribers_count,
        "recent_contacts":    recent_contacts,
    })


# ── Contacts ───────────────────────────────────────────────────────────────
@app.get("/admin/contacts", response_class=HTMLResponse)
def admin_contacts(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    contacts = db.query(Contact).order_by(Contact.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin_contacts.html", {"contacts": contacts})


@app.post("/admin/contacts/{contact_id}/read")
def mark_read(contact_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    c = db.query(Contact).get(contact_id)
    if c:
        c.is_read = True
        db.commit()
    return RedirectResponse("/admin/contacts", status_code=302)


@app.post("/admin/contacts/{contact_id}/delete")
def delete_contact(contact_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    c = db.query(Contact).get(contact_id)
    if c:
        db.delete(c)
        db.commit()
    return RedirectResponse("/admin/contacts", status_code=302)


# ── Projects ───────────────────────────────────────────────────────────────
@app.get("/admin/projects", response_class=HTMLResponse)
def admin_projects(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    projects = db.query(Project).order_by(Project.id).all()
    return templates.TemplateResponse(request, "admin_projects.html", {"projects": projects})


@app.get("/admin/projects/new", response_class=HTMLResponse)
def new_project_form(request: Request, _=Depends(get_current_admin)):
    return templates.TemplateResponse(request, "admin_project_form.html", {"project": None})


@app.post("/admin/projects/new")
def create_project(
    request:     Request,
    num:         str = Form(...),
    title:       str = Form(...),
    description: str = Form(...),
    tags:        str = Form(...),
    link:        str = Form("#"),
    github_url:  str = Form("#"),
    image_url:   str = Form(""),
    db:          Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    db.add(Project(num=num, title=title, description=description, tags=tags, link=link, github_url=github_url, image_url=image_url))
    db.commit()
    return RedirectResponse("/admin/projects", status_code=302)


@app.get("/admin/projects/{pid}/edit", response_class=HTMLResponse)
def edit_project_form(pid: int, request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    p = db.query(Project).get(pid)
    return templates.TemplateResponse(request, "admin_project_form.html", {"project": p})


@app.post("/admin/projects/{pid}/edit")
def update_project(
    pid:         int,
    num:         str = Form(...),
    title:       str = Form(...),
    description: str = Form(...),
    tags:        str = Form(...),
    link:        str = Form("#"),
    github_url:  str = Form("#"),
    image_url:   str = Form(""),
    db:          Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    p = db.query(Project).get(pid)
    if p:
        p.num = num; p.title = title; p.description = description
        p.tags = tags; p.link = link; p.github_url = github_url; p.image_url = image_url
        db.commit()
    return RedirectResponse("/admin/projects", status_code=302)


@app.post("/admin/projects/{pid}/toggle-featured")
def toggle_featured(pid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    p = db.query(Project).get(pid)
    if p:
        p.is_featured = not p.is_featured
        db.commit()
    return RedirectResponse("/admin/projects", status_code=302)


@app.post("/admin/projects/{pid}/delete")
def delete_project(pid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    p = db.query(Project).get(pid)
    if p:
        db.delete(p)
        db.commit()
    return RedirectResponse("/admin/projects", status_code=302)


# ── Blog Posts ─────────────────────────────────────────────────────────────
@app.get("/admin/blog", response_class=HTMLResponse)
def admin_blog(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    posts = db.query(BlogPost).order_by(BlogPost.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin_blog.html", {"posts": posts})


@app.get("/admin/blog/new", response_class=HTMLResponse)
def new_blog_form(request: Request, _=Depends(get_current_admin)):
    return templates.TemplateResponse(request, "admin_blog_form.html", {"post": None})


@app.post("/admin/blog/new")
def create_blog(
    title:        str = Form(...),
    category:     str = Form(...),
    excerpt:      str = Form(...),
    content:      str = Form(...),
    read_time:    str = Form("5 min read"),
    tags:         str = Form(""),
    cover_image:  str = Form(""),
    db:           Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    base = slug; i = 1
    while db.query(BlogPost).filter_by(slug=slug).first():
        slug = f"{base}-{i}"; i += 1
    db.add(BlogPost(title=title, slug=slug, category=category,
                    excerpt=excerpt, content=content, read_time=read_time,
                    tags=tags, cover_image=cover_image))
    db.commit()
    return RedirectResponse("/admin/blog", status_code=302)


@app.get("/admin/blog/{pid}/edit", response_class=HTMLResponse)
def edit_blog_form(pid: int, request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    post = db.query(BlogPost).get(pid)
    return templates.TemplateResponse(request, "admin_blog_form.html", {"post": post})


@app.post("/admin/blog/{pid}/edit")
def update_blog(
    pid:          int,
    title:        str = Form(...),
    category:     str = Form(...),
    excerpt:      str = Form(...),
    content:      str = Form(...),
    read_time:    str = Form("5 min read"),
    tags:         str = Form(""),
    cover_image:  str = Form(""),
    db:           Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    post = db.query(BlogPost).get(pid)
    if post:
        post.title = title; post.category = category
        post.excerpt = excerpt; post.content = content
        post.read_time = read_time; post.tags = tags
        post.cover_image = cover_image
        db.commit()
    return RedirectResponse("/admin/blog", status_code=302)


@app.post("/admin/blog/{pid}/toggle-published")
def toggle_published(pid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    post = db.query(BlogPost).get(pid)
    if post:
        post.is_published = not post.is_published
        db.commit()
    return RedirectResponse("/admin/blog", status_code=302)


@app.post("/admin/blog/{pid}/delete")
def delete_blog(pid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    post = db.query(BlogPost).get(pid)
    if post:
        db.delete(post)
        db.commit()
    return RedirectResponse("/admin/blog", status_code=302)


# ── Settings ───────────────────────────────────────────────────────────────
@app.get("/admin/settings", response_class=HTMLResponse)
def admin_settings(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    s = get_settings(db)
    return templates.TemplateResponse(request, "admin_settings.html", {"s": s})


@app.post("/admin/settings")
def save_settings(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    import asyncio
    async def _inner():
        form = await request.form()
        for key, value in form.items():
            row = db.query(SiteSettings).filter_by(key=key).first()
            if row:
                row.value = value
            else:
                db.add(SiteSettings(key=key, value=value))
        db.commit()
    asyncio.get_event_loop().run_until_complete(_inner())
    return RedirectResponse("/admin/settings?saved=1", status_code=302)


@app.post("/admin/settings/save")
async def save_settings_post(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    form = await request.form()
    for key, value in form.items():
        row = db.query(SiteSettings).filter_by(key=key).first()
        if row:
            row.value = value
        else:
            db.add(SiteSettings(key=key, value=value))
    db.commit()
    return RedirectResponse("/admin/settings?saved=1", status_code=302)


# ── Skills Admin ────────────────────────────────────────────────────────────
@app.get("/admin/skills", response_class=HTMLResponse)
def admin_skills(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    skills = db.query(Skill).order_by(Skill.category, Skill.sort_order).all()
    # Group by category
    cats = {}
    for sk in skills:
        cats.setdefault(sk.category, []).append(sk)
    return templates.TemplateResponse(request, "admin_skills.html", {"skills": skills, "cats": cats})


@app.post("/admin/skills/new")
def create_skill(
    category:   str = Form(...),
    icon:       str = Form("⚡"),
    name:       str = Form(...),
    percent:    int = Form(80),
    sort_order: int = Form(0),
    db:         Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    db.add(Skill(category=category, icon=icon, name=name, percent=percent, sort_order=sort_order))
    db.commit()
    return RedirectResponse("/admin/skills", status_code=302)


@app.post("/admin/skills/{sid}/edit")
def update_skill(
    sid:        int,
    category:   str = Form(...),
    icon:       str = Form("⚡"),
    name:       str = Form(...),
    percent:    int = Form(80),
    sort_order: int = Form(0),
    db:         Session = Depends(get_db),
    _=Depends(get_current_admin)
):
    sk = db.query(Skill).get(sid)
    if sk:
        sk.category = category; sk.icon = icon; sk.name = name
        sk.percent = percent; sk.sort_order = sort_order
        db.commit()
    return RedirectResponse("/admin/skills", status_code=302)


@app.post("/admin/skills/{sid}/delete")
def delete_skill(sid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    sk = db.query(Skill).get(sid)
    if sk:
        db.delete(sk)
        db.commit()
    return RedirectResponse("/admin/skills", status_code=302)


# ── Newsletter Admin ─────────────────────────────────────────────────────────
@app.get("/admin/newsletter", response_class=HTMLResponse)
def admin_newsletter(request: Request, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    subs = db.query(NewsletterSubscriber).order_by(NewsletterSubscriber.created_at.desc()).all()
    return templates.TemplateResponse(request, "admin_newsletter.html", {"subs": subs})


@app.post("/admin/newsletter/{sid}/delete")
def delete_subscriber(sid: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    sub = db.query(NewsletterSubscriber).get(sid)
    if sub:
        db.delete(sub)
        db.commit()
    return RedirectResponse("/admin/newsletter", status_code=302)

