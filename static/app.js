/* CyberSentinel AI — Client Workspace Controller */

const appState = {
  engagement: null,
  ollama: { connected: false, models: [], recommended: null },
  mode: "red",
  wbTab: "summary",
  selectedOpNode: "OBJ-001",
  selectedSpecialist: "recon",
  activeReport: "executive",
  activeDoc: "roe",
  replayTimers: [],
};

const $ = (id) => document.getElementById(id);

async function apiGet(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function escapeHtml(str) {
  return String(str || "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function selectedModel() {
  return $("modelSelect").value || null;
}

async function refreshOllamaStatus() {
  try {
    const data = await apiGet("/api/status");
    appState.ollama = data.ollama || { connected: false, models: [] };
    const badge = $("ollamaBadge");
    const badgeText = $("ollamaBadgeText");
    const select = $("modelSelect");
    const prev = select.value;

    select.innerHTML = "";
    if (appState.ollama.connected && appState.ollama.models.length > 0) {
      badge.className = "status-pill online";
      badgeText.textContent = `Ollama : Connecté (${appState.ollama.models.length} modèle${appState.ollama.models.length > 1 ? "s" : ""})`;
      appState.ollama.models.forEach((m) => {
        const opt = document.createElement("option");
        opt.value = m;
        opt.textContent = m;
        select.appendChild(opt);
      });
      select.value = prev && appState.ollama.models.includes(prev)
        ? prev
        : (appState.ollama.recommended || appState.ollama.models[0]);
    } else if (appState.ollama.connected) {
      badge.className = "status-pill offline";
      badgeText.textContent = "Ollama : Aucun modèle installé";
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "Installer un modèle (ex: ollama pull qwen3:8b)";
      select.appendChild(opt);
    } else {
      badge.className = "status-pill offline";
      badgeText.textContent = "Ollama : Hors-ligne (Mode Démo)";
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "Mode Démo Hors-Ligne";
      select.appendChild(opt);
    }
  } catch (err) {
    console.error("Status error:", err);
  }
}

async function loadEngagement() {
  appState.engagement = await apiGet("/api/engagement");
  renderAll();
}

function setMode(mode) {
  appState.mode = mode;
  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.mode === mode);
  });
  ["plan", "red", "blue"].forEach((m) => {
    $(`view-${m}`).classList.toggle("hidden", m !== mode);
  });

  const titles = {
    plan: [
      "Planification & Gouvernance (Plan Mode)",
      "Cadrage du périmètre, Rules of Engagement (RoE) et priorités d'audit.",
    ],
    red: [
      "Audit Multi-Agents Autonome",
      "Exécution orchestrée dans un laboratoire autorisé avec porte anti-faux-positifs.",
    ],
    blue: [
      "Supervision Défensive (Blue Cell)",
      "Génération de règles SIEM/Sigma, durcissement et remédiation locale.",
    ],
  };

  $("paneTitle").textContent = titles[mode][0];
  $("paneSubtitle").textContent = titles[mode][1];
  $("auditActions").classList.toggle("hidden", mode !== "red");

  if (mode === "plan") {
    setWbTab("docs");
  }
}

function setWbTab(tab) {
  appState.wbTab = tab;
  document.querySelectorAll(".wb-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.wb === tab);
  });
  document.querySelectorAll(".nav-item").forEach((b) => {
    b.classList.toggle("active", b.dataset.wb === tab);
  });
  ["summary", "opplan", "specialists", "terminal", "reports", "docs"].forEach((id) => {
    $(`wb-${id}`).classList.toggle("hidden", id !== tab);
  });
}

function renderAll() {
  const e = appState.engagement;
  if (!e) return;

  $("engName").textContent = e.name;
  $("engTarget").textContent = e.target;
  $("engExcluded").textContent = e.excluded_target;
  $("targetInput").value = e.target;
  $("navFindingsCount").textContent = e.findings.length;
  $("summaryFindingsCount").textContent = e.findings.length;

  renderTimeline(e.timeline);
  renderChatFeed("planFeed", e.plan_messages);
  renderChatFeed("blueFeed", e.blue_messages);
  renderSummary(e);
  renderOpplan(e.opplan_nodes);
  renderSpecialists(e.specialists);
  renderTerminal(e.terminal_logs);
  renderReports(e.reports);
  renderDocs(e.planning_docs);
}

function renderTimeline(items) {
  const el = $("timelineFeed");
  el.innerHTML = "";
  items.forEach((item) => {
    const div = document.createElement("div");
    div.className = `timeline-item ${item.type === "ollama" ? "highlight" : ""}`;
    div.innerHTML = `
      <div class="tl-head">
        <span class="tl-badge">${escapeHtml(item.badge)}</span>
        <span class="tl-time">${escapeHtml(item.time)}</span>
      </div>
      <p class="tl-text">${escapeHtml(item.text)}</p>
      ${item.specialist_id ? `<button class="tl-link" data-spec="${item.specialist_id}">Voir le transcript du spécialiste →</button>` : ""}
    `;
    const btn = div.querySelector(".tl-link");
    if (btn) {
      btn.addEventListener("click", () => {
        appState.selectedSpecialist = btn.dataset.spec;
        setWbTab("specialists");
        renderSpecialists(appState.engagement.specialists);
      });
    }
    el.appendChild(div);
  });
}

function renderChatFeed(containerId, messages) {
  const el = $(containerId);
  el.innerHTML = "";
  messages.forEach((m) => {
    const div = document.createElement("div");
    div.className = `chat-msg ${m.role}`;
    div.innerHTML = `
      <div class="chat-meta">
        <span>${escapeHtml(m.role === "user" ? "Vous" : (m.agent || "Agent IA"))}</span>
        <span>${escapeHtml(m.time || "")}</span>
      </div>
      <div class="chat-body">${escapeHtml(m.text)}</div>
    `;
    el.appendChild(div);
  });
  el.scrollTop = el.scrollHeight;
}

function renderSummary(e) {
  $("miniTerminal").textContent = e.terminal_logs.slice(-5).join("\n");
  const list = $("summaryFindingsList");
  list.innerHTML = "";
  e.findings.forEach((f) => {
    const row = document.createElement("div");
    row.className = "finding-row";
    row.innerHTML = `
      <div>
        <div class="finding-title">${escapeHtml(f.id)} — ${escapeHtml(f.title)}</div>
        <div class="finding-sub">${escapeHtml(f.component)} · ${f.verified ? "Vérifié" : "En attente"}</div>
      </div>
      <span class="sev-pill sev-${escapeHtml(f.severity)}">${escapeHtml(f.severity)}</span>
    `;
    row.addEventListener("click", () => openFindingModal(f));
    list.appendChild(row);
  });
}

function renderOpplan(nodes) {
  const graph = $("opplanGraph");
  graph.innerHTML = "";
  nodes.forEach((n, idx) => {
    const card = document.createElement("div");
    card.className = `op-node ${appState.selectedOpNode === n.id ? "selected" : ""}`;
    card.innerHTML = `
      <div class="op-node-head">
        <span>0${idx + 1} · ${escapeHtml(n.id)}</span>
        <span class="status-green">● ${escapeHtml(n.status)}</span>
      </div>
      <div class="op-node-title">${escapeHtml(n.phase)} — ${escapeHtml(n.title)}</div>
      <p class="muted-sm" style="margin-top:4px">${escapeHtml(n.summary)}</p>
    `;
    card.addEventListener("click", () => {
      appState.selectedOpNode = n.id;
      renderOpplan(nodes);
    });
    graph.appendChild(card);
  });

  const active = nodes.find((n) => n.id === appState.selectedOpNode) || nodes[0];
  if (!active) return;
  $("opplanDetail").innerHTML = `
    <h3>${escapeHtml(active.id)} — ${escapeHtml(active.title)}</h3>
    <div class="finding-sub" style="margin-bottom:8px">
      Phase: ${escapeHtml(active.phase)} · Priorité: ${escapeHtml(active.priority)} · OPSEC: ${escapeHtml(active.opsec)}
    </div>
    <p style="margin:0 0 8px;color:var(--text-1)">${escapeHtml(active.summary)}</p>
    <strong>Références :</strong> <span class="finding-sub">${escapeHtml(active.mitre.join(" · "))}</span>
    <div style="margin-top:8px"><strong>Critères d'acceptation :</strong></div>
    <ul>${active.criteria.map((c) => `<li>${escapeHtml(c)}</li>`).join("")}</ul>
    <div><strong>Concessions / Limites :</strong> <span style="color:var(--text-1)">${escapeHtml(active.concessions)}</span></div>
  `;
}

function renderSpecialists(specialists) {
  const grid = $("specialistsGrid");
  grid.innerHTML = "";
  specialists.forEach((s) => {
    const card = document.createElement("div");
    card.className = `spec-card ${appState.selectedSpecialist === s.id ? "selected" : ""}`;
    card.innerHTML = `
      <div class="spec-head">
        <span class="spec-name">● ${escapeHtml(s.name)}</span>
        <span class="spec-dur">${escapeHtml(s.duration)}</span>
      </div>
      <div class="spec-role">${escapeHtml(s.role)}</div>
      <p class="spec-summary">${escapeHtml(s.summary)}</p>
    `;
    card.addEventListener("click", () => {
      appState.selectedSpecialist = s.id;
      renderSpecialists(specialists);
    });
    grid.appendChild(card);
  });

  const active = specialists.find((s) => s.id === appState.selectedSpecialist) || specialists[0];
  if (!active) return;
  $("specialistTranscript").innerHTML = `
    <div style="font-weight:700;margin-bottom:6px">Transcript — Agent ${escapeHtml(active.name)}</div>
    <div class="muted-sm" style="margin-bottom:10px">Tâche : ${escapeHtml(active.task)}</div>
    ${active.transcript.map((step) => `
      <div class="tr-step">
        <div class="tr-step-head">[${escapeHtml(step.time)}] ${escapeHtml(step.action)}</div>
        <div class="tr-step-detail">${escapeHtml(step.detail)}</div>
      </div>
    `).join("")}
  `;
}

function renderTerminal(logs) {
  $("fullTerminal").textContent = logs.join("\n");
}

function renderReports(reports) {
  if (!reports) return;
  const isExec = appState.activeReport === "executive";
  $("btnExecReport").classList.toggle("active", isExec);
  $("btnTechReport").classList.toggle("active", !isExec);
  $("downloadReportLink").href = isExec ? "/api/report/executive" : "/api/report/technical";
  $("reportViewer").textContent = isExec ? reports.executive : reports.technical;
}

function renderDocs(docs) {
  const sel = $("docsSelector");
  sel.innerHTML = "";
  docs.forEach((d) => {
    const btn = document.createElement("button");
    btn.className = `btn-mini ${appState.activeDoc === d.id ? "active" : ""}`;
    btn.textContent = d.title;
    btn.addEventListener("click", () => {
      appState.activeDoc = d.id;
      renderDocs(docs);
    });
    sel.appendChild(btn);
  });
  const active = docs.find((d) => d.id === appState.activeDoc) || docs[0];
  if (active) $("docViewer").textContent = active.content;
}

function openFindingModal(f) {
  const pill = $("modalFindingId");
  pill.textContent = `${f.id} · ${f.severity.toUpperCase()}`;
  pill.className = `sev-pill sev-${f.severity}`;
  $("modalFindingTitle").textContent = f.title;
  $("modalFindingMeta").textContent = `${f.owasp} | Composant : ${f.component}`;
  $("modalFindingDesc").textContent = f.description;
  $("modalFindingRem").textContent = f.remediation;
  $("findingModal").classList.remove("hidden");
}

function playDemoReplay() {
  appState.replayTimers.forEach(clearTimeout);
  appState.replayTimers = [];
  const e = appState.engagement;
  if (!e) return;

  const fullTimeline = [...e.timeline];
  const fullLogs = [...e.terminal_logs];
  $("timelineFeed").innerHTML = "";
  $("miniTerminal").textContent = fullLogs[0] || "";
  $("fullTerminal").textContent = fullLogs[0] || "";
  $("summarySpecStatus").textContent = "En cours...";

  fullTimeline.forEach((item, idx) => {
    const t = setTimeout(() => {
      renderTimeline(fullTimeline.slice(0, idx + 1));
      const logSlice = fullLogs.slice(0, Math.min(fullLogs.length, (idx + 1) * 2));
      $("miniTerminal").textContent = logSlice.slice(-5).join("\n");
      $("fullTerminal").textContent = logSlice.join("\n");
      if (idx === fullTimeline.length - 1) {
        $("summarySpecStatus").textContent = "4 prêts";
      }
    }, (idx + 1) * 850);
    appState.replayTimers.push(t);
  });
}

function bindEvents() {
  $("toggleSidebarBtn").addEventListener("click", () => {
    $("workspaceGrid").classList.toggle("sidebar-collapsed");
  });

  document.querySelectorAll(".mode-btn").forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.mode));
  });

  document.querySelectorAll(".wb-tab, .nav-item").forEach((btn) => {
    btn.addEventListener("click", () => setWbTab(btn.dataset.wb));
  });

  document.querySelectorAll("[data-jump]").forEach((el) => {
    el.addEventListener("click", () => setWbTab(el.dataset.jump));
  });

  $("refreshOllamaBtn").addEventListener("click", refreshOllamaStatus);
  $("replayBtn").addEventListener("click", playDemoReplay);

  $("runAuditBtn").addEventListener("click", async () => {
    const btn = $("runAuditBtn");
    btn.disabled = true;
    btn.textContent = "Exécution...";
    try {
      const res = await apiPost("/api/audit/run", {
        target: $("targetInput").value,
        model: selectedModel(),
      });
      appState.engagement = res.state;
      renderAll();
      playDemoReplay();
    } finally {
      btn.disabled = false;
      btn.textContent = "Lancer l'audit IA";
    }
  });

  $("planForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const input = $("planInput");
    const msg = input.value.trim();
    if (!msg) return;
    input.value = "";
    const res = await apiPost("/api/plan/chat", { message: msg, model: selectedModel() });
    appState.engagement = res.state;
    renderAll();
  });

  document.querySelectorAll("[data-plan-choice]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const res = await apiPost("/api/plan/chat", {
        message: `Axe prioritaire choisi : ${btn.dataset.planChoice}`,
        model: selectedModel(),
      });
      appState.engagement = res.state;
      renderAll();
    });
  });

  $("blueForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const input = $("blueInput");
    const msg = input.value.trim();
    if (!msg) return;
    input.value = "";
    const res = await apiPost("/api/blue/chat", { message: msg, model: selectedModel() });
    appState.engagement = res.state;
    renderAll();
  });

  document.querySelectorAll("[data-blue-prompt]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const res = await apiPost("/api/blue/chat", {
        message: btn.dataset.bluePrompt,
        model: selectedModel(),
      });
      appState.engagement = res.state;
      renderAll();
    });
  });

  $("btnExecReport").addEventListener("click", () => {
    appState.activeReport = "executive";
    renderReports(appState.engagement.reports);
  });

  $("btnTechReport").addEventListener("click", () => {
    appState.activeReport = "technical";
    renderReports(appState.engagement.reports);
  });

  $("copyReportBtn").addEventListener("click", async () => {
    await navigator.clipboard.writeText($("reportViewer").textContent);
    $("copyReportBtn").textContent = "Copié ✓";
    setTimeout(() => ($("copyReportBtn").textContent = "Copier"), 1500);
  });

  $("printReportBtn").addEventListener("click", () => window.print());

  $("resetDemoBtn").addEventListener("click", async () => {
    const res = await apiPost("/api/engagement/reset");
    appState.engagement = res.state;
    renderAll();
  });

  $("closeModalBtn").addEventListener("click", () => $("findingModal").classList.add("hidden"));
  $("findingModal").addEventListener("click", (ev) => {
    if (ev.target === $("findingModal")) $("findingModal").classList.add("hidden");
  });
}

(async function init() {
  bindEvents();
  await Promise.all([refreshOllamaStatus(), loadEngagement()]);
})();
