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
function renderDynamicPreview() {
  // Experience
  const expContainer = document.getElementById('experience-container');
  if (expContainer) {
    const blocks = expContainer.querySelectorAll('.experience-block');
    let expHTML = "";
    blocks.forEach(block => {
      const inputs = block.querySelectorAll('input, textarea');
      const title = inputs[0]?.value || "";
      const company = inputs[1]?.value || "";
      const start = inputs[2]?.value || "";
      const end = inputs[3]?.value || "";
      const desc = inputs[4]?.value || "";
      if (title || company) {
        expHTML += `
          <div class="resume-exp-item">
            <div class="resume-exp-title">${title}</div>
            <div class="resume-exp-company">${company}</div>
            <div class="resume-exp-period">${start} ${end ? '– ' + end : ''}</div>
            <div class="resume-exp-desc">${desc}</div>
          </div>
        `;
      }
    });

    // Find the marker in the template and append after it
    const titleMarkers = document.querySelectorAll('.resume-section-title');
    let expMarker;
    titleMarkers.forEach(t => { if (t.textContent.includes('Experience')) expMarker = t; });

    if (expMarker && expMarker.nextElementSibling) {
      // Remove all elements until we see the next section title
      let curr = expMarker.nextElementSibling;
      while (curr && !curr.classList.contains('resume-section-title')) {
        let nxt = curr.nextElementSibling;
        curr.remove();
        curr = nxt;
      }
      expMarker.insertAdjacentHTML('afterend', expHTML);
    }
  }

  // Projects
  const projContainer = document.getElementById('projects-container');
  if (projContainer) {
    const blocks = projContainer.querySelectorAll('.project-block');
    let projHTML = "";
    blocks.forEach(block => {
      const inputs = block.querySelectorAll('input, textarea');
      const title = inputs[0]?.value || "";
      const tech = inputs[1]?.value || "";
      const desc = inputs[2]?.value || "";
      if (title) {
        projHTML += `
          <div class="resume-exp-item">
            <div class="resume-exp-title">${title}</div>
            ${tech ? `<div class="resume-exp-company" style="font-size:0.8rem;">${tech}</div>` : ''}
            <div class="resume-exp-desc">${desc}</div>
          </div>
        `;
      }
    });

    const titleMarkers = document.querySelectorAll('.resume-section-title');
    let pMarker;
    titleMarkers.forEach(t => { if (t.textContent.includes('Projects')) pMarker = t; });

    if (pMarker && pMarker.nextElementSibling) {
      let curr = pMarker.nextElementSibling;
      while (curr && !curr.classList.contains('resume-section-title')) {
        let nxt = curr.nextElementSibling;
        curr.remove();
        curr = nxt;
      }
      pMarker.insertAdjacentHTML('afterend', projHTML);
    }
  }
}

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

  // Attach generic change/input listener for dynamic components
  document.addEventListener('input', (e) => {
    if (e.target.closest('.experience-block') || e.target.closest('.project-block') || e.target.closest('.education-block')) {
      renderDynamicPreview();
    }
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

    // Pull the latest job description dynamically
    const currentJobDesc = document.getElementById("jobDesc")?.value || globalJobDesc;

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          query: text,
          resume: globalResumeText,
          job: currentJobDesc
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
    zone.addEventListener('dragover', (e) => {
      e.preventDefault();
      zone.style.borderColor = 'var(--color-accent)';
      zone.style.background = 'var(--color-accent-light)';
    });
    zone.addEventListener('dragleave', () => {
      zone.style.borderColor = '';
      zone.style.background = '';
    });
    zone.addEventListener('drop', (e) => {
      e.preventDefault();
      zone.style.borderColor = '';
      zone.style.background = '';
      const file = e.dataTransfer.files[0];
      if (file) handleFileUpload(file, zone);
    });
    zone.addEventListener('click', () => {
      const input = document.createElement('input');
      input.type = 'file';
      input.accept = '.pdf,.doc,.docx';
      input.onchange = (e) => {
        const file = e.target.files[0];
        if (file) handleFileUpload(file, zone);
      };
      input.click();
    });
  });
}

function handleFileUpload(file, zone) {
  globalResumeFile = file;
  zone.querySelector('p').innerHTML = `<strong>${file.name}</strong><br>Ready to analyze`;

  // If we are on the Resume Builder page, trigger the auto-populate
  if (document.getElementById("input-name")) {
    parseResumeForBuilder(file);
  } else if (document.getElementById("chatMessages")) {
    // If we are on the Interview Coach page, extract text silently for AI context
    extractResumeForCoach(file);
  }
}

async function extractResumeForCoach(file) {
  let formData = new FormData();
  formData.append("resume", file);

  try {
    const res = await fetch("/api/extract-text", { method: "POST", body: formData });
    const data = await res.json();
    if (data.text) {
      globalResumeText = data.text;
      // Alert the user via a small UI update or toast ideally, but console works for background
      console.log("Resume context loaded for Interview Coach");
    }
  } catch (err) {
    console.error("Failed to extract resume text for Coach:", err);
  }
}

async function parseResumeForBuilder(file) {
  let formData = new FormData();
  formData.append("resume", file);

  const jobDesc = document.getElementById("jobDesc")?.value || "";
  formData.append("job_desc", jobDesc);

  const btn = document.querySelector(".btn-primary[style*='margin-top']");
  if (btn) btn.innerText = "Building Resume...";

  try {
    const res = await fetch("/api/parse-resume", { method: "POST", body: formData });
    const data = await res.json();
    if (data.parsed) {
      populateBuilder(data.parsed);
      alert("Resume successfully extracted and tailored into the Builder!");
    }
  } catch (err) {
    console.error("Failed to build resume:", err);
  } finally {
    if (btn) btn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg> Build Resume`;
  }
}

function populateBuilder(parsed) {
  // Personal Info
  if (parsed.personal) {
    if (parsed.personal.name) {
      document.getElementById('input-name').value = parsed.personal.name;
      document.querySelector('.resume-name').textContent = parsed.personal.name;
    }
    if (parsed.personal.title) {
      document.getElementById('input-title').value = parsed.personal.title;
      document.querySelector('.resume-title').textContent = parsed.personal.title;
    }
    if (parsed.personal.summary) {
      document.getElementById('input-summary').value = parsed.personal.summary;
      document.querySelector('.resume-summary-text').textContent = parsed.personal.summary;
    }

    // Attempt to set contact strings
    const contactKeys = ["email", "phone", "location", "linkedin"];
    const contactWrap = document.querySelector('.resume-contact');
    let contactHTML = "";
    contactKeys.forEach(k => {
      if (parsed.personal[k]) {
        contactHTML += `<span>${parsed.personal[k]}</span>`;
      }
    });
    if (contactWrap && contactHTML) contactWrap.innerHTML = contactHTML;
  }

  // Skills
  if (parsed.skills && Array.isArray(parsed.skills)) {
    const skillStr = parsed.skills.join(", ");
    document.getElementById('input-skills').value = skillStr;
    const skillHTML = parsed.skills.map((s) => `<span class="resume-chip">${s}</span>`).join('');
    document.querySelector('.resume-skill-chips').innerHTML = skillHTML;
  }

  // Note: Handling array updates for Exp/Proj/Edu requires the complex sync logic
  // we will add next.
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
  // Check if we are in builder view. If so, override this to run the builder logic.
  if (document.getElementById("input-name")) {
    if (!globalResumeFile) {
      alert("Upload a resume first to build!");
      return;
    }
    parseResumeForBuilder(globalResumeFile);
    return;
  }

  // Dashboard logic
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
    console.log("ATS Result:", data);

    if (typeof updateDashboard === "function") {
      updateDashboard(data);
    } else {
      alert("Resume analyzed successfully! Head over to the Dashboard to see your results.");
    }

  } catch (err) {
    console.error(err);
    alert("ATS failed");
  }
}

/* ---- Builder Dynamic Blocks ---- */
/* ---- Builder Dynamic Blocks ---- */
document.addEventListener("click", (e) => {
  const addExp = e.target.closest("#btn-add-experience");
  if (addExp) {
    e.preventDefault();
    const container = document.getElementById("experience-container");
    const html = `
    <div class="experience-block" style="border:1.5px solid var(--color-border); border-radius:var(--radius-md); padding:16px; margin-bottom:12px;">
      <div class="form-row">
        <div class="form-group"><label class="form-label">Job Title</label><input type="text" placeholder="Title" /></div>
        <div class="form-group"><label class="form-label">Company</label><input type="text" placeholder="Company" /></div>
      </div>
      <div class="form-row">
        <div class="form-group"><label class="form-label">Start Date</label><input type="text" placeholder="Mon YYYY" /></div>
        <div class="form-group"><label class="form-label">End Date</label><input type="text" placeholder="Mon YYYY" /></div>
      </div>
      <div class="form-group"><label class="form-label">Description</label><textarea class="exp-desc" rows="3"></textarea></div>
    </div>`;
    container.insertAdjacentHTML("beforeend", html);
    renderDynamicPreview();
  }

  const addProj = e.target.closest("#btn-add-project");
  if (addProj) {
    e.preventDefault();
    const container = document.getElementById("projects-container");
    const html = `
    <div class="project-block" style="border:1.5px solid var(--color-border); border-radius:var(--radius-md); padding:16px; margin-bottom:12px;">
      <div class="form-group"><label class="form-label">Project Name</label><input type="text" placeholder="Project" /></div>
      <div class="form-group"><label class="form-label">Technologies</label><input type="text" placeholder="Tech" /></div>
      <div class="form-group"><label class="form-label">Description</label><textarea class="proj-desc" rows="2"></textarea></div>
    </div>`;
    container.insertAdjacentHTML("beforeend", html);
    renderDynamicPreview();
  }

  const exportPdfBtn = e.target.closest("#btn-export-pdf");
  if (exportPdfBtn) {
    e.preventDefault();
    const element = document.querySelector('.resume-paper');
    const oldText = exportPdfBtn.innerText;
    exportPdfBtn.innerText = "Exporting...";

    // Configure html2pdf options
    const opt = {
      margin: 0,
      filename: 'Tailored_Resume.pdf',
      image: { type: 'jpeg', quality: 0.98 },
      html2canvas: { scale: 2, useCORS: true },
      jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
    };

    html2pdf().set(opt).from(element).outputPdf('datauristring').then(function (pdfAsString) {
      // Create a hidden form to POST the base64 string to the server
      const form = document.createElement('form');
      form.method = 'POST';
      form.action = '/api/download-pdf';

      const input = document.createElement('input');
      input.type = 'hidden';
      input.name = 'pdf_base64';
      input.value = pdfAsString;

      form.appendChild(input);
      document.body.appendChild(form);
      form.submit();
      document.body.removeChild(form);

      exportPdfBtn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" /><polyline points="7 10 12 15 17 10" /><line x1="12" y1="15" x2="12" y2="3" /></svg> Export PDF`;
    }).catch(err => {
      console.error('PDF generation error:', err);
      exportPdfBtn.innerHTML = `Error. Try Again`;
    });
  }

  const saveVersionBtn = e.target.closest("#btn-save-version");
  if (saveVersionBtn) {
    e.preventDefault();
    const resumeHTML = document.querySelector('.resume-paper').innerHTML;
    // We also save the raw values of the input panels to restore them
    const inputs = {
      name: document.getElementById('input-name')?.value || "",
      title: document.getElementById('input-title')?.value || "",
      summary: document.getElementById('input-summary')?.value || "",
      skills: document.getElementById('input-skills')?.value || "",
      expHTML: document.getElementById('experience-container')?.innerHTML || "",
      projHTML: document.getElementById('projects-container')?.innerHTML || "",
    };

    const saveData = {
      preview: resumeHTML,
      inputs: inputs
    };

    localStorage.setItem('saved_resume', JSON.stringify(saveData));

    const oldHtml = saveVersionBtn.innerHTML;
    saveVersionBtn.innerHTML = "Saved!";
    setTimeout(() => { saveVersionBtn.innerHTML = oldHtml; }, 2000);
  }
});

/* ---- Restore Saved Version ---- */
document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("input-name")) {
    const saved = localStorage.getItem('saved_resume');
    if (saved) {
      try {
        const data = JSON.parse(saved);
        if (data.preview) document.querySelector('.resume-paper').innerHTML = data.preview;
        if (data.inputs) {
          if (document.getElementById('input-name')) document.getElementById('input-name').value = data.inputs.name;
          if (document.getElementById('input-title')) document.getElementById('input-title').value = data.inputs.title;
          if (document.getElementById('input-summary')) document.getElementById('input-summary').value = data.inputs.summary;
          if (document.getElementById('input-skills')) document.getElementById('input-skills').value = data.inputs.skills;
          if (document.getElementById('experience-container')) document.getElementById('experience-container').innerHTML = data.inputs.expHTML;
          if (document.getElementById('projects-container')) document.getElementById('projects-container').innerHTML = data.inputs.projHTML;
        }
      } catch (e) { console.error("Could not restore layout", e); }
    }
  }
});
