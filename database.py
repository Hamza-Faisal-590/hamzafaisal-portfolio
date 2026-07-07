from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

SQLALCHEMY_DATABASE_URL = "sqlite:///./portfolio.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Contact(Base):
    __tablename__ = "contacts"
    id        = Column(Integer, primary_key=True, index=True)
    name      = Column(String(100))
    email     = Column(String(150))
    subject   = Column(String(200))
    message   = Column(Text)
    is_read   = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Project(Base):
    __tablename__ = "projects"
    id           = Column(Integer, primary_key=True, index=True)
    num          = Column(String(10))
    title        = Column(String(200))
    description  = Column(Text)
    tags         = Column(String(500))
    link         = Column(String(300), default="#")
    github_url   = Column(String(300), default="#")
    image_url    = Column(String(300), default="")
    is_featured  = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.utcnow)
    overview     = Column(Text, default="")
    requirements = Column(Text, default="")
    features     = Column(Text, default="")
    challenge    = Column(Text, default="")
    outcome      = Column(Text, default="")


class BlogPost(Base):
    __tablename__ = "blog_posts"
    id          = Column(Integer, primary_key=True, index=True)
    title       = Column(String(300))
    slug        = Column(String(300), unique=True, index=True)
    category    = Column(String(100))
    tags        = Column(String(500), default="")
    excerpt     = Column(Text)
    content     = Column(Text)
    cover_image = Column(String(300), default="")
    read_time   = Column(String(20), default="5 min read")
    views       = Column(Integer, default=0)
    is_published = Column(Boolean, default=True)
    created_at  = Column(DateTime, default=datetime.utcnow)


class Skill(Base):
    __tablename__ = "skills"
    id       = Column(Integer, primary_key=True, index=True)
    category = Column(String(100))
    icon     = Column(String(10))
    name     = Column(String(100))
    percent  = Column(Integer)
    sort_order = Column(Integer, default=0)


class SiteSettings(Base):
    __tablename__ = "site_settings"
    id          = Column(Integer, primary_key=True, index=True)
    key         = Column(String(100), unique=True)
    value       = Column(Text)


class NewsletterSubscriber(Base):
    __tablename__ = "newsletter_subscribers"
    id         = Column(Integer, primary_key=True, index=True)
    email      = Column(String(200), unique=True)
    name       = Column(String(100), default="")
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def run_migrations():
    """Add new columns to existing tables without dropping them."""
    from sqlalchemy import text
    migrations = [
        "ALTER TABLE projects ADD COLUMN github_url VARCHAR(300) DEFAULT '#'",
        "ALTER TABLE projects ADD COLUMN image_url VARCHAR(300) DEFAULT ''",
        "ALTER TABLE blog_posts ADD COLUMN views INTEGER DEFAULT 0",
        "ALTER TABLE blog_posts ADD COLUMN tags VARCHAR(500) DEFAULT ''",
        "ALTER TABLE blog_posts ADD COLUMN cover_image VARCHAR(300) DEFAULT ''",
    ]
    with engine.connect() as conn:
        for sql in migrations:
            try:
                conn.execute(text(sql))
                conn.commit()
            except Exception:
                pass  # Column already exists — skip silently

def seed_data(db):
    # Settings
    settings = [
        ("hero_name",       "Hamza Faisal"),
        ("hero_tagline",    "Building intelligent systems"),
        ("about_text",      "Hello! I'm Hamza Faisal, an AI Developer based in Lahore, Pakistan. I specialize in building cutting-edge machine learning systems, large language model applications, and autonomous AI agents."),
        ("about_text2",     "My work sits at the intersection of research and engineering. From fine-tuning models to deploying scalable AI pipelines, I love solving hard problems with intelligent solutions."),
        ("stat_projects",   "15+"),
        ("stat_years",      "3+"),
        ("stat_clients",    "8+"),
        ("email",           "hamza@example.com"),
        ("github",          "https://github.com/hamzafaisal"),
        ("linkedin",        "https://linkedin.com/in/hamzafaisal"),
        ("twitter",         "https://twitter.com/hamzafaisal"),
        ("resume_url",      ""),
        ("availability",    "Available for Work"),
        ("location",        "Lahore, Pakistan"),
        ("tagline_sub",     "AI Developer · ML Engineer"),
    ]
    for key, val in settings:
        if not db.query(SiteSettings).filter_by(key=key).first():
            db.add(SiteSettings(key=key, value=val))

    # Skills
    skills_data = [
        ("AI & Machine Learning", "🤖", "LLM Development",          95, 1),
        ("AI & Machine Learning", "🤖", "RAG Systems",              90, 2),
        ("AI & Machine Learning", "🤖", "Model Fine-tuning",        85, 3),
        ("AI & Machine Learning", "🤖", "AI Agents",               88, 4),
        ("Development",           "⚙️", "Python",                   95, 1),
        ("Development",           "⚙️", "LangChain / LlamaIndex",   90, 2),
        ("Development",           "⚙️", "FastAPI / Django",         80, 3),
        ("Development",           "⚙️", "React / Next.js",          75, 4),
        ("Platforms & Tools",     "☁️", "OpenAI / Anthropic APIs",  95, 1),
        ("Platforms & Tools",     "☁️", "HuggingFace",              88, 2),
        ("Platforms & Tools",     "☁️", "Docker / AWS",             78, 3),
        ("Platforms & Tools",     "☁️", "Vector Databases",         85, 4),
    ]
    if db.query(Skill).count() == 0:
        for cat, icon, name, pct, order in skills_data:
            db.add(Skill(category=cat, icon=icon, name=name, percent=pct, sort_order=order))

    # Projects
    projects_data = [
        ("// 01", "AutoAgent Pro",       "A multi-agent orchestration system built on LangGraph that autonomously handles complex research, data analysis, and report generation tasks with tool use and memory.",                                           "LangGraph,GPT-4o,Python,FastAPI"),
        ("// 02", "DocuMind RAG",        "Enterprise-grade document intelligence platform with hybrid vector search, multi-document QA, citation tracking, and a sleek chat interface for corporate knowledge bases.",                                    "RAG,Pinecone,Claude API,Next.js"),
        ("// 03", "SentimentScope",      "Real-time social media sentiment analysis engine using fine-tuned transformer models, tracking brand reputation across platforms with live dashboards and alerts.",                                              "HuggingFace,BERT,Kafka,React"),
        ("// 04", "CodeAssist AI",       "An AI pair-programmer VS Code extension with context-aware code completion, bug detection, and smart refactoring powered by local and cloud LLMs.",                                                             "VS Code API,Ollama,TypeScript"),
        ("// 05", "VoiceBot CRM",        "Intelligent voice assistant for CRM automation — handles customer calls, extracts intent, updates records, and escalates complex issues, reducing manual workload by 60%.",                                    "Whisper,ElevenLabs,GPT-4,Twilio"),
        ("// 06", "NeuralStyle Transfer","Real-time artistic style transfer web app using diffusion models, allowing users to blend photographic content with any artistic style in seconds via browser.",                                                 "Stable Diffusion,ONNX,WebGPU"),
    ]
    if db.query(Project).count() == 0:
        for num, title, desc, tags in projects_data:
            db.add(Project(num=num, title=title, description=desc, tags=tags))

    # Blog posts
    blogs_data = [
        ("Why RAG is Not Enough: Building Agentic Memory Systems",
         "why-rag-is-not-enough",
         "LLMs",
         "Retrieval-augmented generation solves document QA, but production AI agents need episodic, semantic, and procedural memory. Here's how I built one...",
         "Full article content about agentic memory systems goes here. This would contain the complete blog post with code examples, diagrams, and detailed explanations.",
         "8 min read"),
        ("LoRA vs QLoRA: A Practical Guide for 2024",
         "lora-vs-qlora-practical-guide",
         "Fine-tuning",
         "Breaking down the differences between LoRA and QLoRA for fine-tuning LLMs on a budget, with benchmarks on Llama 3 and Mistral on consumer GPUs...",
         "Full article content about LoRA vs QLoRA comparison with benchmarks and practical code examples.",
         "6 min read"),
        ("Building Production Multi-Agent Systems with LangGraph",
         "production-multi-agent-langgraph",
         "Agents",
         "A deep dive into designing reliable, observable, and fault-tolerant multi-agent workflows that actually work beyond demos and toy examples...",
         "Full article content about production multi-agent systems, including error handling, observability, and deployment strategies.",
         "10 min read"),
    ]
    if db.query(BlogPost).count() == 0:
        for title, slug, cat, excerpt, content, rt in blogs_data:
            db.add(BlogPost(title=title, slug=slug, category=cat, excerpt=excerpt, content=content, read_time=rt))

    db.commit()
