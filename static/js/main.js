// ── Neural-network animated background ────────────────────────────────────
(function () {
  const canvas = document.getElementById('bg-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  const DARK_BG   = '#050508';
  const LIGHT_BG  = '#f0f3fa';
  const NODE_CNT  = 72;
  const MAX_DIST  = 150;
  const MOUSE_R   = 190;

  let W, H, nodes = [], mouseX = -9999, mouseY = -9999;

  function isDark() {
    return document.documentElement.getAttribute('data-theme') !== 'light';
  }

  function resize() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
  }

  function rand(a, b) { return a + Math.random() * (b - a); }

  function initNodes() {
    nodes = [];
    for (let i = 0; i < NODE_CNT; i++) {
      nodes.push({
        x:  rand(0, W),
        y:  rand(0, H),
        vx: rand(-0.22, 0.22),
        vy: rand(-0.22, 0.22),
        r:  rand(1.2, 2.6),
        // hue palette: cyan 185, green 145, purple 270
        hue: [185, 185, 185, 145, 145, 270][Math.floor(Math.random() * 6)],
      });
    }
  }

  function tick() {
    const dark = isDark();
    // fill background
    ctx.fillStyle = dark ? DARK_BG : LIGHT_BG;
    ctx.fillRect(0, 0, W, H);

    // move
    nodes.forEach(n => {
      n.x += n.vx; n.y += n.vy;
      if (n.x < 0) n.x = W; if (n.x > W) n.x = 0;
      if (n.y < 0) n.y = H; if (n.y > H) n.y = 0;
    });

    const baseAlpha = dark ? 1 : 0.45;

    // edges between nodes
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const a = nodes[i], b = nodes[j];
        const dx = a.x - b.x, dy = a.y - b.y;
        const d  = Math.sqrt(dx*dx + dy*dy);
        if (d < MAX_DIST) {
          const alpha = (1 - d / MAX_DIST) * 0.32 * baseAlpha;
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(b.x, b.y);
          ctx.strokeStyle = `hsla(${(a.hue + b.hue) / 2},100%,${dark?62:38}%,${alpha})`;
          ctx.lineWidth   = 0.7;
          ctx.stroke();
        }
      }

      // mouse attraction line
      const n = nodes[i];
      const mdx = n.x - mouseX, mdy = n.y - mouseY;
      const md  = Math.sqrt(mdx*mdx + mdy*mdy);
      if (md < MOUSE_R) {
        const alpha = (1 - md / MOUSE_R) * 0.65 * baseAlpha;
        ctx.beginPath();
        ctx.moveTo(n.x, n.y);
        ctx.lineTo(mouseX, mouseY);
        ctx.strokeStyle = `hsla(${n.hue},100%,${dark?70:42}%,${alpha})`;
        ctx.lineWidth   = 0.9;
        ctx.stroke();
      }
    }

    // node dots + glow
    nodes.forEach(n => {
      const sat = dark ? '100%' : '80%';
      const lum = dark ? '65%' : '40%';
      // soft glow
      const g = ctx.createRadialGradient(n.x, n.y, 0, n.x, n.y, n.r * 6);
      g.addColorStop(0, `hsla(${n.hue},${sat},${lum},${dark?0.22:0.14})`);
      g.addColorStop(1, `hsla(${n.hue},${sat},${lum},0)`);
      ctx.beginPath(); ctx.arc(n.x, n.y, n.r * 6, 0, Math.PI * 2);
      ctx.fillStyle = g; ctx.fill();
      // core dot
      ctx.beginPath(); ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
      ctx.fillStyle = `hsla(${n.hue},${sat},${dark?78:45}%,0.88)`;
      ctx.fill();
    });

    requestAnimationFrame(tick);
  }

  window.addEventListener('mousemove', e => { mouseX = e.clientX; mouseY = e.clientY; }, { passive: true });
  window.addEventListener('resize',    () => { resize(); initNodes(); });

  resize();
  initNodes();
  tick();
})();

// ── Typing animation ──────────────────────────────────────────────────────
const phrases = [
  'Building intelligent systems',
  'Engineering AI agents',
  'Fine-tuning language models',
  'Deploying ML pipelines',
  'Solving real-world problems',
  'Designing RAG architectures',
];

let phraseIdx = 0, charIdx = 0, isDeleting = false;
const typedEl = document.getElementById('typed-text');

function type() {
  if (!typedEl) return;
  const phrase = phrases[phraseIdx];
  const cursor = '<span class="typing-cursor"></span>';
  if (!isDeleting) {
    charIdx++;
    typedEl.innerHTML = phrase.slice(0, charIdx) + cursor;
    if (charIdx === phrase.length) { isDeleting = true; setTimeout(type, 2200); return; }
  } else {
    charIdx--;
    typedEl.innerHTML = phrase.slice(0, charIdx) + cursor;
    if (charIdx === 0) { isDeleting = false; phraseIdx = (phraseIdx + 1) % phrases.length; setTimeout(type, 400); return; }
  }
  setTimeout(type, isDeleting ? 40 : 72);
}
type();

// ── Scroll reveal ─────────────────────────────────────────────────────────
const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('visible');
      e.target.querySelectorAll('.skill-fill').forEach(bar => {
        bar.style.width = bar.dataset.pct + '%';
      });
    }
  });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach(r => observer.observe(r));

// ── Skill bars ────────────────────────────────────────────────────────────
const skillsSection = document.getElementById('skills');
if (skillsSection) {
  new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) {
      document.querySelectorAll('.skill-fill').forEach(bar => {
        bar.style.width = bar.dataset.pct + '%';
      });
    }
  }, { threshold: 0.15 }).observe(skillsSection);
}

// ── Contact form — save to DB + open Gmail compose ─────────────────────────
const contactForm = document.getElementById('contact-form');

function buildGmailUrl(name, email, subject, message) {
  const to      = document.querySelector('.contact-link[href*="mail.google"]')
                    ?.href.match(/to=([^&]+)/)?.[1] || '';
  const body    = `Hi Hamza,%0A%0AName: ${encodeURIComponent(name)}%0AEmail: ${encodeURIComponent(email)}%0A%0A${encodeURIComponent(message)}`;
  const subj    = encodeURIComponent(subject);
  return `https://mail.google.com/mail/?view=cm&to=${to}&su=${subj}&body=${body}`;
}

if (contactForm) {
  // Main submit — saves to DB then opens Gmail
  contactForm.addEventListener('submit', async e => {
    e.preventDefault();
    const btn     = document.getElementById('send-btn');
    const name    = contactForm.querySelector('[name="name"]').value;
    const email   = contactForm.querySelector('[name="email"]').value;
    const subject = contactForm.querySelector('[name="subject"]').value;
    const message = contactForm.querySelector('[name="message"]').value;

    btn.textContent = 'Sending...';
    btn.disabled = true;

    try {
      const res  = await fetch('/contact', { method: 'POST', body: new FormData(contactForm) });
      const data = await res.json();
      if (data.success) {
        btn.textContent = 'Sent ✓ — Opening Gmail...';
        btn.style.background    = 'var(--green)';
        btn.style.borderColor   = 'var(--green)';
        btn.style.color         = '#000';
        contactForm.reset();
        // Open Gmail compose with pre-filled content
        window.open(buildGmailUrl(name, email, subject, message), '_blank');
        setTimeout(() => {
          btn.textContent         = 'SEND MESSAGE';
          btn.style.background    = '';
          btn.style.borderColor   = '';
          btn.style.color         = '';
          btn.disabled            = false;
        }, 4000);
      }
    } catch {
      btn.textContent = 'Error — Try Again';
      btn.disabled    = false;
    }
  });

  // "Open in Gmail Instead" button — just opens Gmail without saving to DB
  const gmailBtn = document.getElementById('gmail-btn');
  if (gmailBtn) {
    gmailBtn.addEventListener('click', () => {
      const name    = contactForm.querySelector('[name="name"]').value;
      const email   = contactForm.querySelector('[name="email"]').value;
      const subject = contactForm.querySelector('[name="subject"]').value;
      const message = contactForm.querySelector('[name="message"]').value;
      window.open(buildGmailUrl(name, email, subject, message), '_blank');
    });
  }
}

// ── Active nav on scroll ───────────────────────────────────────────────────
const sections = document.querySelectorAll('section[id]');
const navLinks  = document.querySelectorAll('.nav-links a');
window.addEventListener('scroll', () => {
  let current = '';
  sections.forEach(sec => { if (window.scrollY >= sec.offsetTop - 200) current = sec.id; });
  navLinks.forEach(a => {
    a.style.color = a.getAttribute('href') === '#' + current ? 'var(--cyan)' : '';
  });
}, { passive: true });

// ── Back to top ────────────────────────────────────────────────────────────
const bttBtn = document.getElementById('back-to-top');
if (bttBtn) {
  window.addEventListener('scroll', () => {
    bttBtn.classList.toggle('visible', window.scrollY > 400);
  }, { passive: true });
  bttBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ── Reading progress bar ───────────────────────────────────────────────────
const progressBar = document.getElementById('reading-progress');
if (progressBar) {
  window.addEventListener('scroll', () => {
    const total = document.body.scrollHeight - window.innerHeight;
    progressBar.style.width = ((window.scrollY / total) * 100) + '%';
  }, { passive: true });
}

// ── Mobile hamburger menu ──────────────────────────────────────────────────
const burger  = document.getElementById('nav-burger');
const navMenu = document.getElementById('nav-menu');
if (burger && navMenu) {
  burger.addEventListener('click', () => {
    burger.classList.toggle('open');
    navMenu.classList.toggle('open');
    document.body.style.overflow = navMenu.classList.contains('open') ? 'hidden' : '';
  });
  // Close on link click
  navMenu.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', () => {
      burger.classList.remove('open');
      navMenu.classList.remove('open');
      document.body.style.overflow = '';
    });
  });
}

// ── Dark / Light mode toggle ───────────────────────────────────────────────
const themeToggle = document.getElementById('theme-toggle');
const root = document.documentElement;
// Load saved preference
const savedTheme = localStorage.getItem('hf-theme') || 'dark';
root.setAttribute('data-theme', savedTheme);
if (themeToggle) {
  themeToggle.textContent = savedTheme === 'dark' ? '◑' : '◐';
  themeToggle.addEventListener('click', () => {
    const current = root.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('hf-theme', next);
    themeToggle.textContent = next === 'dark' ? '◑' : '◐';
  });
}

// ── Newsletter form AJAX ───────────────────────────────────────────────────
const newsletterForm = document.getElementById('newsletter-form');
if (newsletterForm) {
  newsletterForm.addEventListener('submit', async e => {
    e.preventDefault();
    const btn = newsletterForm.querySelector('.newsletter-btn');
    const msgEl = document.getElementById('newsletter-msg');
    btn.textContent = 'Subscribing...'; btn.disabled = true;
    try {
      const res  = await fetch('/subscribe', { method: 'POST', body: new FormData(newsletterForm) });
      const data = await res.json();
      msgEl.textContent = data.message;
      msgEl.style.color = data.success ? 'var(--green)' : 'var(--cyan)';
      msgEl.style.display = 'block';
      if (data.success) { newsletterForm.reset(); }
    } catch {
      msgEl.textContent = 'Something went wrong. Try again.';
      msgEl.style.display = 'block';
    }
    btn.disabled = false;
    btn.textContent = 'Subscribe →';
  });
}
