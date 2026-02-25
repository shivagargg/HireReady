/* ==============================================
   HIREREADY — Global Script
   Pure Vanilla JavaScript UI Interactions
   ============================================== */

let globalResumeFile = null;
let globalResumeText = "";
let globalJobDesc = "";

/* ---- Theme Management ---- */
(function () {
  const stored = localStorage.getItem('hr-theme') || 'light';
  document.documentElement.setAttribute('data-theme', stored);
})();

function setTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('hr-theme', theme);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  setTheme(current === 'dark' ? 'light' : 'dark');
}

/* ---- Sidebar (Mobile) ---- */
function openSidebar() {
  const sb = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  if (sb) sb.classList.add('open');
  if (overlay) overlay.classList.add('show');
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  const sb = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  if (sb) sb.classList.remove('open');
  if (overlay) overlay.classList.remove('show');
  document.body.style.overflow = '';
}

/* ---- Insight Accordion ---- */
function initInsights() {
  document.querySelectorAll('.insight-item').forEach((item) => {
    item.addEventListener('click', () => {
      const isExpanded = item.classList.contains('expanded');
      document.querySelectorAll('.insight-item').forEach((i) => i.classList.remove('expanded'));
      if (!isExpanded) item.classList.add('expanded');
    });
  });
}

/* ---- ATS Score Ring Animation ---- */
function animateScoreRing(score) {
  const ring = document.getElementById('scoreRingFill');
  if (!ring) return;
  const circumference = 502;
  const offset = circumference - (score / 100) * circumference;
  setTimeout(() => {
    ring.style.strokeDashoffset = offset;
  }, 300);
}

/* ---- Progress Bar Animation ---- */
function animateProgressBars() {
  document.querySelectorAll('.progress-bar[data-width]').forEach((bar) => {
    setTimeout(() => {
      bar.style.width = bar.getAttribute('data-width') + '%';
    }, 200);
  });
}

/* ---- Toggle Switches (Settings) ---- */
function initToggles() {
  document.querySelectorAll('.toggle-switch').forEach((sw) => {
    sw.addEventListener('click', () => {
      sw.classList.toggle('on');
    });
  });
}

/* ---- Template Selector (Resume Builder) ---- */
function initTemplateSelector() {
  document.querySelectorAll('.template-card').forEach((card) => {
    card.addEventListener('click', () => {
      document.querySelectorAll('.template-card').forEach((c) => c.classList.remove('selected'));
      card.classList.add('selected');
      const tpl = card.getAttribute('data-template');
      applyTemplate(tpl);
    });
  });
}

function applyTemplate(name) {
  const paper = document.querySelector('.resume-paper');
  if (!paper) return;
  paper.setAttribute('data-template', name || 'minimal');
}

/* ---- Live Resume Preview ---- */
function initResumeSync() {
  const fields = {
    'input-name': '.resume-name',
    'input-title': '.resume-title',
    'input-summary': '.resume-summary-text',
    'input-skills': '.resume-skill-chips',
  };

  Object.entries(fields).forEach(([inputId, selector]) => {
    const el = document.getElementById(inputId);
    const target = document.querySelector(selector);
    if (!el || !target) return;
    el.addEventListener('input', () => {
      if (inputId === 'input-skills') {
        const skills = el.value.split(',').map((s) => s.trim()).filter(Boolean);
        target.innerHTML = skills
          .map((s) => `<span class="resume-chip">${s}</span>`)
          .join('');
      } else {
        target.textContent = el.value;
      }
    });
  });
}

/* ---- Chat Interface ---- */
function initChat() {
  const input = document.getElementById('chatInput');
  const sendBtn = document.getElementById('sendBtn');
  const messagesWrap = document.getElementById('chatMessages');
  if (!input || !messagesWrap) return;

  async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  appendMessage(text, 'user');
  input.value = '';
  input.style.height = 'auto';

  const typing = showTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        query: text,
        resume: globalResumeText,
        job: globalJobDesc
      })
    });

    const data = await res.json();
    typing.remove();

    appendMessage(data.response || "No response", 'bot');

  } catch (err) {
    typing.remove();
    appendMessage("Error connecting to AI.", 'bot');
  }
}




  function appendMessage(text, sender) {
    const now = new Date();
    const time = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    const msg = document.createElement('div');
    msg.className = `chat-msg ${sender === 'user' ? 'user' : ''}`;

    if (sender === 'bot') {
      msg.innerHTML = `
        <div class="chat-msg-avatar bot-avatar-sm">
          <svg viewBox="0 0 24 24" fill="white" width="14" height="14"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 14.5v-9l6 4.5-6 4.5z"/></svg>
        </div>
        <div>
          <div class="chat-bubble bot-bubble">${text}</div>
          <div class="chat-time">${time}</div>
        </div>`;
    } else {
      msg.innerHTML = `
        <div>
          <div class="chat-bubble user-bubble">${text}</div>
          <div class="chat-time" style="text-align:right;">${time}</div>
        </div>
        <div class="chat-msg-avatar user-avatar-sm">JD</div>`;
    }

    messagesWrap.appendChild(msg);
    msg.style.animation = 'fadeInUp 0.3s ease forwards';
    messagesWrap.scrollTop = messagesWrap.scrollHeight;
  }

  function showTyping() {
    const wrap = document.createElement('div');
    wrap.className = 'chat-msg';
    wrap.innerHTML = `
      <div class="chat-msg-avatar bot-avatar-sm">
        <svg viewBox="0 0 24 24" fill="white" width="14" height="14"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 14.5v-9l6 4.5-6 4.5z"/></svg>
      </div>
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>`;
    messagesWrap.appendChild(wrap);
    messagesWrap.scrollTop = messagesWrap.scrollHeight;
    return wrap;
  }

  if (sendBtn) sendBtn.addEventListener('click', sendMessage);
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
  });

  document.querySelectorAll('.chat-suggestion-pill').forEach((pill) => {
    pill.addEventListener('click', () => {
      input.value = pill.textContent.trim();
      input.focus();
    });
  });
}

/* ---- Settings Nav ---- */
function initSettingsNav() {
  document.querySelectorAll('.settings-nav-item').forEach((item) => {
    item.addEventListener('click', () => {
      document.querySelectorAll('.settings-nav-item').forEach((i) => i.classList.remove('active'));
      item.classList.add('active');
    });
  });
}

/* ---- History table actions ---- */
function initHistoryActions() {
  document.querySelectorAll('.btn-delete-row').forEach((btn) => {
    btn.addEventListener('click', function () {
      const row = this.closest('tr');
      if (row) {
        row.style.opacity = '0';
        row.style.transition = 'opacity 0.3s ease';
        setTimeout(() => row.remove(), 300);
      }
    });
  });
}

/* ---- Upload zone ---- */
function initUploadZone() {
  document.querySelectorAll('.upload-zone').forEach((zone) => {

    // Drag over
    zone.addEventListener('dragover', (e) => {
      e.preventDefault();
      zone.style.borderColor = 'var(--color-accent)';
      zone.style.background = 'var(--color-accent-light)';
    });

    // Drag leave
    zone.addEventListener('dragleave', () => {
      zone.style.borderColor = '';
      zone.style.background = '';
    });

    // Drop
    zone.addEventListener('drop', (e) => {
      e.preventDefault();
      zone.style.borderColor = '';
      zone.style.background = '';

      const file = e.dataTransfer.files[0];
      if (file) {
        globalResumeFile = file;
        zone.querySelector('p').innerHTML =
          `<strong>${file.name}</strong><br>Ready to analyze`;
      }
    });

    // Click upload
    zone.addEventListener('click', () => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = '.pdf,.doc,.docx';

      input.onchange = (e) => {
        const file = e.target.files[0];
        if (file) {
          globalResumeFile = file;
          zone.querySelector('p').innerHTML =
            `<strong>${file.name}</strong><br>Ready to analyze`;
        }
      };

      input.click();
    });

  });
}


/* ---- Hero animations ---- */
function initHeroAnimations() {
  const hero = document.querySelector('.hero-content');
  if (!hero) return;
  hero.querySelectorAll('.stagger-1, .stagger-2, .stagger-3, .stagger-4').forEach((el) => {
    el.classList.add('anim-fade-up');
  });
}

/* ---- Notification dropdown stub ---- */
function initNotifications() {
  const btn = document.getElementById('notifBtn');
  if (!btn) return;
  btn.addEventListener('click', () => {
    btn.querySelector('.notif-dot')?.remove();
  });
}

/* ---- Radar SVG (Dashboard) ---- */
function drawRadar() {
  const svg = document.getElementById('radarSvg');
  if (!svg) return;
  const cx = 130, cy = 130, r = 100;
  const axes = ['Technical', 'Communication', 'Leadership', 'Problem Solving', 'Adaptability'];
  const scores = [0.82, 0.70, 0.60, 0.88, 0.74];
  const n = axes.length;
  const angleStep = (Math.PI * 2) / n;

  function point(idx, scale) {
    const angle = angleStep * idx - Math.PI / 2;
    return {
      x: cx + Math.cos(angle) * r * scale,
      y: cy + Math.sin(angle) * r * scale,
    };
  }

  let bgHTML = '';
  [0.25, 0.5, 0.75, 1].forEach((sc) => {
    const pts = Array.from({ length: n }, (_, i) => point(i, sc));
    const d = pts.map((p, i) => (i === 0 ? `M${p.x},${p.y}` : `L${p.x},${p.y}`)).join(' ') + ' Z';
    bgHTML += `<path d="${d}" fill="none" stroke="var(--color-border)" stroke-width="1"/>`;
  });

  axes.forEach((_, i) => {
    const p = point(i, 1);
    bgHTML += `<line x1="${cx}" y1="${cy}" x2="${p.x}" y2="${p.y}" stroke="var(--color-border)" stroke-width="1"/>`;
  });

  const dataPts = scores.map((s, i) => point(i, s));
  const dataD = dataPts.map((p, i) => (i === 0 ? `M${p.x},${p.y}` : `L${p.x},${p.y}`)).join(' ') + ' Z';
  bgHTML += `<path d="${dataD}" fill="rgba(91,94,244,0.15)" stroke="var(--color-gradient-start)" stroke-width="2" class="radar-polygon"/>`;
  dataPts.forEach((p) => {
    bgHTML += `<circle cx="${p.x}" cy="${p.y}" r="4" fill="var(--color-accent)" stroke="var(--color-surface)" stroke-width="2"/>`;
  });

  axes.forEach((label, i) => {
    const p = point(i, 1.2);
    bgHTML += `<text x="${p.x}" y="${p.y}" text-anchor="middle" dominant-baseline="middle" font-size="10" fill="var(--color-text-muted)" font-family="var(--font-sans)">${label}</text>`;
  });

  svg.innerHTML = bgHTML;
}

/* ---- Init ---- */
document.addEventListener('DOMContentLoaded', () => {
  initInsights();
  animateProgressBars();
  initToggles();
  initTemplateSelector();
  initResumeSync();
  initChat();
  initSettingsNav();
  initHistoryActions();
  initUploadZone();
  initHeroAnimations();
  initNotifications();
  drawRadar();

  const score = parseInt(document.getElementById('scoreRingFill')?.closest('svg')?.getAttribute('data-score') || '0');
  if (score) animateScoreRing(score);

  const allThemeToggles = document.querySelectorAll('.theme-toggle, .theme-toggle-btn');
  allThemeToggles.forEach((btn) => {
    btn.addEventListener('click', toggleTheme);
  });

  const menuBtn = document.getElementById('mobileMenuBtn');
  const overlay = document.getElementById('sidebar-overlay');
  if (menuBtn) menuBtn.addEventListener('click', openSidebar);
  if (overlay) overlay.addEventListener('click', closeSidebar);
});


async function runATS() {
  if (!globalResumeFile) {
    alert("Upload resume first");
    return;
  }

  globalJobDesc = document.getElementById("jobDesc")?.value || "";

  let formData = new FormData();
  formData.append("resume", globalResumeFile);
  formData.append("job_desc", globalJobDesc);

  try {
    const res = await fetch("/api/ats", {
      method: "POST",
      body: formData
    });

    const data = await res.json();
    globalResumeText = data.resume_text || "";
  updateDashboard(data);  
    console.log("ATS Result:", data);

    // Example UI update
    if (data.analysis) {
      const score = data.analysis.total_score || 0;
      animateScoreRing(score);
    }

  } catch (err) {
    console.error(err);
    alert("ATS failed");
  }
}
