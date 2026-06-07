// ========================== CONFIGURAÇÃO GERAL ==========================

// URL da engine FastAPI
const ENGINE_URL = "http://127.0.0.1:8000";
// Mesma API KEY usada no backend (variável de ambiente API_KEY)
const ENGINE_API_KEY = "julio_lior_cesar_007"; // TROCAR EM PRODUÇÃO

// ========================== HELPERS BÁSICOS ============================

const BRL = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const uid = () => Math.random().toString(36).slice(2, 10);
const el = (id) => document.getElementById(id);

// ========================== TEMA (CLARO / ESCURO) ======================

const THEME_KEY = "GF_THEME";

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  const toggle = el("themeToggle");
  if (toggle) toggle.checked = theme === "dark";
}

function initTheme() {
  const saved = localStorage.getItem(THEME_KEY) || "light";
  applyTheme(saved);
  const toggle = el("themeToggle");
  if (toggle) {
    toggle.addEventListener("change", (e) => {
      const theme = e.target.checked ? "dark" : "light";
      applyTheme(theme);
      localStorage.setItem(THEME_KEY, theme);
    });
  }
}

// ========================== SHARE UTILITIES ============================

function copyToClipboard(text) {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(
      () => alert("Link copiado!"),
      () => alert("Não foi possível copiar o link.")
    );
  } else {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    alert("Link copiado!");
  }
}

function openShare(url) {
  window.open(url, "_blank", "noopener");
}

function buildShareLinks(targetUrl, text) {
  const u = encodeURIComponent(targetUrl);
  const t = encodeURIComponent(text);
  return {
    whats: `https://wa.me/?text=${t}%20${u}`,
    tele: `https://t.me/share/url?url=${u}&text=${t}`,
    fb: `https://www.facebook.com/sharer/sharer.php?u=${u}`,
    twitter: `https://twitter.com/intent/tweet?url=${u}&text=${t}`
  };
}

function shareSmart(title, text, url) {
  if (navigator.share) {
    navigator
      .share({ title, text, url })
      .catch(() => {});
  } else {
    copyToClipboard(url);
  }
}

// ========================== ESTADO (STATE) =============================

const SCHEMA = 1;
const STATE_KEY = "GF_STATE_V1";

function defaultState() {
  const month = new Date().toISOString().slice(0, 7); // YYYY-MM
  return {
    schema: SCHEMA,
    month,
    budget: 0,
    reservePct: 10,
    categories: [
      { id: uid(), name: "Mercado", color: "#10b981" },
      { id: uid(), name: "Transporte", color: "#0ea5a4" },
      { id: uid(), name: "Saúde", color: "#ef4444" }
    ],
    entries: [],
    fixed: [], // gastos fixos
    adIdx: 0
  };
}

function loadState() {
  try {
    const raw = localStorage.getItem(STATE_KEY);
    if (!raw) return defaultState();
    const obj = JSON.parse(raw);
    if (!obj.schema || obj.schema !== SCHEMA) {
      return { ...defaultState(), ...obj, schema: SCHEMA };
    }
    return obj;
  } catch {
    return defaultState();
  }
}

function saveState() {
  localStorage.setItem(STATE_KEY, JSON.stringify(state));
}

let state = loadState();

// ========================== DERIVADOS ==================================

const totalSpent = () =>
  state.entries.reduce((sum, e) => sum + Number(e.amount || 0), 0);

const reservedAmount = () =>
  (state.budget || 0) * ((state.reservePct || 0) / 100);

const availableAmount = () =>
  Math.max(0, (state.budget || 0) - reservedAmount());

function statusInfo() {
  const t = totalSpent();
  const avail = availableAmount();
  if (!state.budget || state.budget <= 0) {
    return { label: "Sem orçamento", color: getCssVar("--muted") };
  }
  if (-t < avail * 0.5) {
    return { label: "Bem controlado", color: getCssVar("--ok") };
  }
  if (-t > avail) {
    return { label: "Estourado", color: getCssVar("--accent") };
  }
  return { label: "Atenção", color: getCssVar("--warn") };
}

function getCssVar(name) {
  return (
    getComputedStyle(document.documentElement).getPropertyValue(name) ||
    "#ef4444"
  );
}

function totalsByCategory() {
  const map = new Map();
  state.entries.forEach((e) => {
    if (!e.categoryId) return;
    const val = Number(e.amount || 0);
    map.set(e.categoryId, (map.get(e.categoryId) || 0) + val);
  });
  return map;
}

// ========================== RENDER: ORÇAMENTO ==========================

function renderBudget() {
  el("month").value = state.month || new Date().toISOString().slice(0, 7);
  el("budget").value = state.budget || "";
  el("reservePct").value = state.reservePct || 0;

  const t = totalSpent(); // deve ser negativo (gastos)
  const r = reservedAmount();
  const avail = availableAmount();
  const totOut = -t;

  el("kBudget").textContent = BRL.format(state.budget || 0);
  el("kTotal").textContent = BRL.format(t);
  el("reserveVal").textContent = BRL.format(r);
  el("kAvail").textContent = BRL.format(avail);

  const st = statusInfo();
  const pct = state.budget ? Math.min(100, Math.max(0, (totOut / state.budget) * 100)) : 0;
  el("pct").textContent = `${pct.toFixed(0)}%`;
  const bar = el("prog");
  bar.style.width = `${pct}%`;
  bar.style.background = st.color;
  const statusEl = el("kStatus");
  statusEl.textContent = st.label;
  statusEl.style.color = st.color;
}

// ========================== RENDER: CATEGORIAS =========================

function renderCategories() {
  const select = el("entryCategory");
  const list = el("catList");
  select.innerHTML = "";
  list.innerHTML = "";

  state.categories.forEach((c) => {
    // select
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = c.name;
    select.appendChild(opt);

    // lista
    const div = document.createElement("div");
    div.className = "row list-item";
    div.innerHTML = `
      <div class="chip" style="background:${c.color}">${c.name}</div>
      <button class="btn" data-act="del" data-id="${c.id}">Excluir</button>
    `;
    list.appendChild(div);
  });
}

// ========================== RENDER: ENTRADAS ===========================

function renderEntries() {
  const list = el("entryList");
  list.innerHTML = "";

  const catMap = new Map(state.categories.map((c) => [c.id, c]));

  state.entries
    .slice()
    .sort((a, b) => (a.date || "").localeCompare(b.date || ""))
    .forEach((e) => {
      const row = document.createElement("div");
      row.className = "row list-item";
      const cat = catMap.get(e.categoryId);
      const chip = cat
        ? `<span class="chip" style="background:${cat.color}">${cat.name}</span>`
        : `<span class="chip">Sem categoria</span>`;
      row.innerHTML = `
        <div class="col">
          <div><b>${e.label || "Sem descrição"}</b></div>
          <div class="small">${e.date || ""}</div>
        </div>
        <div class="col">${chip}</div>
        <div class="col right">
          <b>${BRL.format(Number(e.amount || 0))}</b>
          <button class="btn" data-act="edel" data-id="${e.id}">Excluir</button>
        </div>
      `;
      list.appendChild(row);
    });

  drawPie();
}

// ========================== GRÁFICO DE PIZZA ==========================

function drawPie() {
  const cvs = el("pie");
  if (!cvs) return;
  const ctx = cvs.getContext("2d");
  const w = cvs.width;
  const h = cvs.height;
  ctx.clearRect(0, 0, w, h);

  const map = totalsByCategory();
  const totalVal = Array.from(map.values()).reduce((s, v) => s + Math.abs(v), 0);
  if (!totalVal) return;

  const centerX = w / 2;
  const centerY = h / 2;
  const radius = Math.min(w, h) / 2 - 10;

  let start = -Math.PI / 2;
  const segments = [];

  state.categories.forEach((c) => {
    const val = Math.abs(map.get(c.id) || 0);
    if (!val) return;
    const angle = (val / totalVal) * Math.PI * 2;
    const end = start + angle;
    segments.push({ start, end, color: c.color, label: c.name, value: val });
    start = end;
  });

  ctx.save();
  segments.forEach((seg) => {
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, seg.start, seg.end);
    ctx.closePath();
    ctx.fillStyle = seg.color || "#0ea5a4";
    ctx.fill();
  });
  ctx.restore();
}

// ========================== HERO AD (OPCIONAL SIMPLES) =================

const ADS = [
  {
    title: "Gasta Fácil powered by Chaves IA",
    text: "Organize o mês, gere card e mande pros grupos.",
    url: "https://exemplo.com"
  },
  {
    title: "Dica financeira",
    text: "Reserva de emergência primeiro, resto depois.",
    url: "https://exemplo.com"
  }
];

function renderHeroAd() {
  const card = document.querySelector(".hero-ad");
  if (!card) return;
  const i = (state.adIdx || 0) % ADS.length;
  const ad = ADS[i];
  card.querySelector(".hero-title").textContent = ad.title;
  card.querySelector(".hero-text").textContent = ad.text;
  card.onclick = () => window.open(ad.url, "_blank", "noopener");
  state.adIdx = i + 1;
  saveState();
}

// ========================== ENGINE DE IA ===============================

async function callEnginePredict(text, amount, dateIso) {
  const payload = {
    text,
    amount,
    date_iso: dateIso,
    currency: "BRL",
    lang_hint: "pt"
  };

  const resp = await fetch(`${ENGINE_URL}/ml/predict_category`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-API-Key": ENGINE_API_KEY
    },
    body: JSON.stringify(payload)
  });

  if (!resp.ok) {
    const txt = await resp.text();
    throw new Error(`Erro da engine: ${resp.status} - ${txt}`);
  }

  return resp.json(); // {category, confidence, lang_detected, model_version}
}

function getOrCreateCategoryByName(name) {
  const uname = name.trim().toLowerCase();
  let cat = state.categories.find(
    (c) => c.name.trim().toLowerCase() === uname
  );
  if (!cat) {
    cat = { id: uid(), name, color: "#0ea5a4" };
    state.categories.push(cat);
    saveState();
    renderCategories();
  }
  return cat;
}

// ========================== EVENTOS ====================================

function attachEvents() {
  // Orçamento
  el("saveBudget").onclick = () => {
    state.month = el("month").value || new Date().toISOString().slice(0, 7);
    state.budget = Number(el("budget").value || 0);
    state.reservePct = Math.max(0, Number(el("reservePct").value || 0));
    saveState();
    renderBudget();
  };

  el("resetBtn").onclick = () => {
    if (
      confirm(
        "Isso vai apagar os dados locais do Gasta Fácil. Deseja continuar?"
      )
    ) {
      localStorage.removeItem(STATE_KEY);
      state = defaultState();
      saveState();
      renderAll();
    }
  };

  // Backup JSON
  el("exportJson").onclick = () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], {
      type: "application/json"
    });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `gasta-facil-backup-${state.month || "mes"}.json`;
    a.click();
  };

  el("importJson").onclick = () => {
    el("importFile").click();
  };

  el("importFile").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      try {
        const obj = JSON.parse(ev.target.result);
        state = { ...defaultState(), ...obj, schema: SCHEMA };
        saveState();
        renderAll();
        alert("Backup restaurado com sucesso.");
      } catch {
        alert("Arquivo inválido.");
      }
    };
    reader.readAsText(file, "utf-8");
  });

  // Resumo TXT para Whats
  el("exportTxt").onclick = () => {
    const t = totalSpent();
    const r = reservedAmount();
    const avail = availableAmount();
    const st = statusInfo();

    const catMap = totalsByCategory();
    const catLines = [];
    state.categories.forEach((c) => {
      const v = catMap.get(c.id) || 0;
      if (!v) return;
      catLines.push(`- ${c.name}: ${BRL.format(v)}`);
    });

    const lines = [
      `Gasta Fácil — Resumo ${state.month || ""}`,
      `Orçamento: ${BRL.format(state.budget || 0)}`,
      `Total de gastos: ${BRL.format(t)}`,
      `Reserva (${state.reservePct || 0}%): ${BRL.format(r)}`,
      `Disponível: ${BRL.format(avail)}`,
      `Status: ${st.label}`,
      "",
      "Por categoria:",
      ...catLines
    ];

    const blob = new Blob([lines.join("\n")], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `gasta-facil-resumo-${state.month || "mes"}.txt`;
    a.click();
  };

  // Modal de compartilhamento
  const shareModal = el("shareModal");
  if (shareModal && shareModal.showModal) {
    el("openShare").onclick = () => {
      shareModal.showModal();
    };
    el("closeShare").onclick = () => {
      shareModal.close();
    };

    shareModal.addEventListener("click", (e) => {
      const btn = e.target.closest(".icon-btn");
      if (!btn) return;
      const type = btn.dataset.share;
      const targetUrl = window.location.href;
      const text = "Organizei meu mês com o Gasta Fácil.";

      const links = buildShareLinks(targetUrl, text);

      if (type === "web") {
        shareSmart("Gasta Fácil", text, targetUrl);
      } else if (type === "copy") {
        copyToClipboard(targetUrl);
      } else if (type === "whats") {
        openShare(links.whats);
      } else if (type === "tele") {
        openShare(links.tele);
      } else if (type === "fb") {
        openShare(links.fb);
      } else if (type === "tw") {
        openShare(links.twitter);
      }
    });
  }

  // Categorias
  el("addCategory").onclick = () => {
    const name = (el("catName").value || "").trim();
    const color = el("catColor").value || "#10b981";
    if (!name) {
      alert("Informe um nome para a categoria.");
      return;
    }
    state.categories.push({ id: uid(), name, color });
    el("catName").value = "";
    saveState();
    renderCategories();
    renderEntries();
    renderBudget();
  };

  el("catList").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-act='del']");
    if (!b) return;
    const id = b.dataset.id;
    if (!confirm("Excluir categoria? Os lançamentos manterão o ID antigo.")) {
      return;
    }
    state.categories = state.categories.filter((c) => c.id !== id);
    saveState();
    renderCategories();
    renderEntries();
    renderBudget();
  });

  // Lançamentos
  el("addEntry").onclick = () => {
    const label = (el("entryLabel").value || "").trim();
    const amount = -Math.abs(Number(el("entryAmount").value || 0)); // gasto = negativo
    const date = el("entryDate").value || new Date().toISOString().slice(0, 10);
    const categoryId = el("entryCategory").value || null;
    const fixedMode = el("entryFixed").value || "no";
    const fixedDay = Number(el("fixedDay")?.value || 0);

    if (!label || !amount) {
      alert("Preencha descrição e valor.");
      return;
    }

    const entry = {
      id: uid(),
      label,
      amount,
      date,
      categoryId,
      fixedMode
    };
    state.entries.push(entry);

    if (fixedMode !== "no" && fixedDay > 0 && fixedDay <= 28) {
      state.fixed.push({
        id: uid(),
        label,
        amount,
        day: fixedDay,
        categoryId,
        mode: fixedMode // por enquanto só monthly
      });
    }

    el("entryLabel").value = "";
    el("entryAmount").value = "";
    el("entryFixed").value = "no";
    if (el("fixedDay")) el("fixedDay").value = "";
    saveState();
    renderBudget();
    renderEntries();
  };

  el("entryList").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-act='edel']");
    if (!b) return;
    const id = b.dataset.id;
    state.entries = state.entries.filter((e) => e.id !== id);
    saveState();
    renderBudget();
    renderEntries();
  });

  // Aplicar fixos (versão simples)
  el("applyFixed").onclick = () => {
    const ym = state.month || new Date().toISOString().slice(0, 7); // YYYY-MM
    const year = ym.slice(0, 4);
    const month = ym.slice(5, 7);

    if (!state.fixed.length) {
      alert("Nenhum gasto fixo cadastrado.");
      return;
    }

    const added = [];
    state.fixed.forEach((f) => {
      const day = String(Math.min(Math.max(f.day || 1, 1), 28)).padStart(2, "0");
      const date = `${year}-${month}-${day}`;
      state.entries.push({
        id: uid(),
        label: f.label,
        amount: f.amount,
        date,
        categoryId: f.categoryId,
        fixedMode: f.mode
      });
      added.push(f.label);
    });

    saveState();
    renderBudget();
    renderEntries();

    alert(
      added.length
        ? `Fixos aplicados: ${added.join(", ")}`
        : "Nenhum gasto fixo aplicado."
    );
  };

  // Sugestão da IA
  const aiBtn = el("aiSuggest");
  if (aiBtn) {
    aiBtn.onclick = async () => {
      const label = (el("entryLabel").value || "").trim();
      const amount = Number(el("entryAmount").value || 0);
      let date = el("entryDate").value || new Date().toISOString().slice(0, 10);
      const info = el("aiSuggestLabel");

      if (!label || !amount || amount <= 0) {
        alert("Preencha descrição e valor positivo antes de pedir sugestão da IA.");
        return;
      }

      if (info) info.textContent = "Consultando IA...";

      try {
        const res = await callEnginePredict(label, -Math.abs(amount), date);
        const catName = res.category || "Sem categoria";
        const conf = (res.confidence * 100).toFixed(1);

        const cat = getOrCreateCategoryByName(catName);
        el("entryCategory").value = cat.id;

        if (info)
          info.textContent = `Sugestão: ${catName} (${conf}% de confiança)`;
      } catch (e) {
        console.error(e);
        if (info) info.textContent = "Erro ao falar com a IA.";
        alert(
          "Não consegui falar com o motor de IA. Verifique se ele está rodando e se a API Key está correta."
        );
      }
    };
  }

  // Card Whats (PNG)
  const shareWhatsBtn = el("shareWhats");
  if (shareWhatsBtn) {
    shareWhatsBtn.onclick = async () => {
      const card = document.querySelector("section.card");
      if (!card) {
        alert("Não encontrei o card para capturar.");
        return;
      }
      if (typeof html2canvas === "undefined") {
        alert("html2canvas não está carregado.");
        return;
      }
      try {
        const canvas = await html2canvas(card, {
          backgroundColor: getComputedStyle(document.body).backgroundColor,
          scale: 2
        });
        const dataUrl = canvas.toDataURL("image/png");
        const a = document.createElement("a");
        a.href = dataUrl;
        a.download = `gasta-facil-card-${state.month || "mes"}.png`;
        a.click();
      } catch (e) {
        console.error(e);
        alert("Falha ao gerar o card. Tente novamente.");
      }
    };
  }
}

// ========================== RENDER GERAL ===============================

function renderAll() {
  renderBudget();
  renderCategories();
  renderEntries();
  renderHeroAd();
}

// ========================== BOOTSTRAP =================================

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  renderAll();
  attachEvents();
});
alert("app.js foi carregado!");
console.log("GF: app.js carregado a partir de", window.location.href);
