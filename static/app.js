// ===============================================================
// Frontend del Simulador de Complejidad Computacional.
// Maneja editor, drag&drop, llamadas a la API y render de resultados.
// ===============================================================

document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);

  // ---- Estado global ---------------------------------------------------
  let currentFilename = "codigo.py";
  let chart = null;

  // ---- CodeMirror init -------------------------------------------------
  const editor = CodeMirror.fromTextArea($("code-input"), {
    mode: "python",
    theme: "dracula",
    lineNumbers: true,
    indentUnit: 4,
    tabSize: 4,
    smartIndent: true,
    lineWrapping: false,
    viewportMargin: Infinity,
  });
  editor.setSize(null, 380);
  editor.setValue(
`# Pegá o subí un archivo Python para analizarlo.
# Probá los ejemplos de abajo para ver cada tipo de complejidad.

def buscar_par(lista):
    for x in lista:
        for y in lista:
            if x + y == 0:
                return True
    return False
`);

  // ---- Helpers UI ------------------------------------------------------
  function setLoading(loading) {
    const btn = $("analyze-btn");
    btn.disabled = loading;
    $("analyze-spinner").classList.toggle("hidden", !loading);
    $("analyze-arrow").classList.toggle("hidden", loading);
    $("analyze-label").textContent = loading ? "Analizando…" : "Analizar complejidad";
  }

  function showError(msg) {
    const b = $("error-banner");
    b.textContent = msg;
    b.classList.remove("hidden");
  }
  function hideError() {
    $("error-banner").classList.add("hidden");
  }

  function setFilename(name) {
    currentFilename = name;
    $("filename-label").textContent = name;
  }

  // ---- Archivo: file picker -------------------------------------------
  $("file-input").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const text = await file.text();
    editor.setValue(text);
    setFilename(file.name);
    hideError();
  });

  // ---- Drag & drop -----------------------------------------------------
  const dropZone = $("drop-zone");
  const dropOverlay = $("drop-overlay");
  let dragCounter = 0;

  ["dragenter", "dragover"].forEach((ev) =>
    dropZone.addEventListener(ev, (e) => {
      e.preventDefault();
      e.dataTransfer.dropEffect = "copy";
      if (ev === "dragenter") dragCounter++;
      dropOverlay.classList.remove("hidden");
    })
  );
  dropZone.addEventListener("dragleave", (e) => {
    e.preventDefault();
    dragCounter--;
    if (dragCounter <= 0) {
      dragCounter = 0;
      dropOverlay.classList.add("hidden");
    }
  });
  dropZone.addEventListener("drop", async (e) => {
    e.preventDefault();
    dragCounter = 0;
    dropOverlay.classList.add("hidden");
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const text = await file.text();
    editor.setValue(text);
    setFilename(file.name);
    hideError();
  });

  // ---- Clear -----------------------------------------------------------
  $("clear-btn").addEventListener("click", () => {
    editor.setValue("");
    $("results").classList.add("hidden");
    setFilename("codigo.py");
    hideError();
  });

  // ---- Cargar ejemplos -------------------------------------------------
  fetch("/api/examples")
    .then((r) => r.json())
    .then((examples) => {
      const container = $("examples-chips");
      container.innerHTML = "";
      examples.forEach((ex) => {
        const btn = document.createElement("button");
        btn.className =
          "cursor-pointer text-xs font-mono px-3 py-1.5 rounded-lg bg-slate-800 border border-slate-700 hover:border-emerald-500/50 hover:bg-slate-700 transition-colors";
        btn.textContent = ex.name;
        btn.addEventListener("click", () => {
          editor.setValue(ex.code);
          setFilename(ex.name);
          hideError();
        });
        container.appendChild(btn);
      });
    })
    .catch(() => {
      $("examples-chips").innerHTML =
        '<span class="text-xs text-slate-500 font-mono">(sin ejemplos)</span>';
    });

  // ---- Analyze ---------------------------------------------------------
  $("analyze-btn").addEventListener("click", async () => {
    const code = editor.getValue();
    if (!code.trim()) {
      showError("Pegá o subí algo de código antes de analizar.");
      return;
    }
    hideError();
    setLoading(true);
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, filename: currentFilename }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Error al analizar el código.");
      }
      const data = await res.json();
      renderResults(data);
    } catch (e) {
      showError(e.message || String(e));
    } finally {
      setLoading(false);
    }
  });

  // ---- Mapping de complejidades → colores y etiqueta -------------------
  const COMPLEXITY_META = {
    "O(1)":       { color: "#22C55E", label: "constante",    border: "border-emerald-500/30", text: "text-emerald-300", bg: "from-emerald-500/15 to-emerald-500/0" },
    "O(log n)":   { color: "#14B8A6", label: "logarítmica",  border: "border-teal-500/30",    text: "text-teal-300",    bg: "from-teal-500/15 to-teal-500/0" },
    "O(n)":       { color: "#3B82F6", label: "lineal",       border: "border-blue-500/30",    text: "text-blue-300",    bg: "from-blue-500/15 to-blue-500/0" },
    "O(n log n)": { color: "#8B5CF6", label: "linearítmica", border: "border-violet-500/30",  text: "text-violet-300",  bg: "from-violet-500/15 to-violet-500/0" },
    "O(n^2)":     { color: "#F59E0B", label: "cuadrática",   border: "border-amber-500/30",   text: "text-amber-300",   bg: "from-amber-500/15 to-amber-500/0" },
    "O(n^3)":     { color: "#F97316", label: "cúbica",       border: "border-orange-500/30",  text: "text-orange-300",  bg: "from-orange-500/15 to-orange-500/0" },
    "O(2^n)":     { color: "#EF4444", label: "exponencial",  border: "border-rose-500/30",    text: "text-rose-300",    bg: "from-rose-500/15 to-rose-500/0" },
    "O(n!)":      { color: "#DC2626", label: "factorial",    border: "border-red-600/30",     text: "text-red-400",     bg: "from-red-600/15 to-red-600/0" },
  };

  function metaFor(c) {
    return COMPLEXITY_META[c] || COMPLEXITY_META["O(1)"];
  }

  // ---- Renderers -------------------------------------------------------

  function complexityCardHTML(title, value) {
    const m = metaFor(value);
    return `
      <div class="rounded-2xl border ${m.border} bg-gradient-to-br ${m.bg} bg-slate-900/60 backdrop-blur p-6 transition-transform hover:-translate-y-0.5">
        <p class="text-[11px] uppercase tracking-widest text-slate-400 font-semibold mb-3">${title}</p>
        <div class="flex items-baseline gap-3 flex-wrap">
          <span class="font-mono ${m.text} text-5xl sm:text-6xl font-bold tracking-tight">${value}</span>
          <span class="text-sm text-slate-300 capitalize">${m.label}</span>
        </div>
      </div>
    `;
  }

  function metricCardHTML(label, value, mono = true) {
    const v = typeof value === "boolean" ? (value ? "Sí" : "No") : value;
    return `
      <div class="rounded-xl border border-slate-700/50 bg-slate-900/60 backdrop-blur p-4 hover:border-slate-600 hover:bg-slate-900/80 transition-colors">
        <p class="text-[11px] uppercase tracking-wider text-slate-400 mb-1">${label}</p>
        <p class="${mono ? "font-mono" : ""} text-2xl font-semibold text-slate-100">${v}</p>
      </div>
    `;
  }

  function renderResults(data) {
    const m = data.metrics;
    const e = data.estimation;

    setFilename(data.filename || currentFilename);

    // Tarjetas hero
    $("time-card").innerHTML = complexityCardHTML("Complejidad temporal", e.time_complexity);
    $("space-card").innerHTML = complexityCardHTML("Complejidad espacial", e.space_complexity);

    // Evaluación cualitativa (color matchea el tiempo)
    const tMeta = metaFor(e.time_complexity);
    const qual = $("qualitative");
    qual.className = `rounded-2xl border ${tMeta.border} bg-gradient-to-r ${tMeta.bg} bg-slate-900/60 backdrop-blur p-5 flex items-start gap-4`;
    qual.innerHTML = `
      <div class="w-10 h-10 rounded-xl bg-slate-900/70 border ${tMeta.border} flex items-center justify-center flex-shrink-0">
        <svg class="w-5 h-5 ${tMeta.text}" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2">
          <path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
        </svg>
      </div>
      <div class="flex-1">
        <p class="text-[11px] uppercase tracking-widest text-slate-400 font-semibold mb-1">Evaluación cualitativa</p>
        <p class="text-sm text-slate-200 leading-relaxed">${escapeHtml(e.qualitative)}</p>
      </div>
    `;

    // Métricas
    const cards = [
      metricCardHTML("Funciones", m.functions),
      metricCardHTML("Bucles for", m.for_loops),
      metricCardHTML("Bucles while", m.while_loops),
      metricCardHTML("Sentencias if", m.if_statements),
      metricCardHTML("Anidamiento bucles", m.max_loop_depth),
      metricCardHTML("Llamadas", m.function_calls),
      metricCardHTML("Recursividad", m.has_recursion, false),
      metricCardHTML("Patrón log n", m.log_pattern_in_while, false),
    ];
    $("metrics-grid").innerHTML = cards.join("");

    // Justificación
    const justList = [];
    e.time_justification.forEach((j) => justList.push(
      `<li class="flex gap-3"><span class="font-mono text-emerald-400 mt-0.5">→</span><span><span class="text-slate-100 font-semibold">[tiempo]</span> ${escapeHtml(j)}</span></li>`
    ));
    e.space_justification.forEach((j) => justList.push(
      `<li class="flex gap-3"><span class="font-mono text-emerald-400 mt-0.5">→</span><span><span class="text-slate-100 font-semibold">[espacio]</span> ${escapeHtml(j)}</span></li>`
    ));
    $("justification").innerHTML = `<ul class="space-y-3">${justList.join("")}</ul>`;

    // Recomendaciones
    $("recommendations").innerHTML = e.recommendations.map((r) => `
      <li class="flex gap-3">
        <svg class="w-4 h-4 text-emerald-400 flex-shrink-0 mt-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2.5"><path d="M5 13l4 4L19 7"/></svg>
        <span>${escapeHtml(r)}</span>
      </li>
    `).join("");

    // Gráfica
    drawChart(e.time_complexity);
    $("chart-badge").textContent = `Curva destacada: ${e.time_complexity}`;

    // Mostrar
    $("results").classList.remove("hidden");
    $("results").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  // ---- Chart.js --------------------------------------------------------
  function drawChart(highlighted) {
    const ns = Array.from({ length: 20 }, (_, i) => i + 1);
    const log2 = (n) => (n > 1 ? Math.log2(n) : 0);
    // Funciones normalizadas para arrancar todas en (n=1, y=1).
    // En Big-O las constantes multiplicativas se ignoran, así que
    // 2^(n-1) sigue siendo O(2^n) — sólo desplaza el origen visual.
    const fns = {
      "O(1)":       () => 1,
      "O(log n)":   (n) => log2(n) + 1,
      "O(n)":       (n) => n,
      "O(n log n)": (n) => n * (log2(n) + 1),
      "O(n^2)":     (n) => n ** 2,
      "O(2^n)":     (n) => Math.pow(2, n - 1),
    };

    const datasets = Object.entries(fns).map(([label, f]) => {
      const isHL = label === highlighted;
      const meta = COMPLEXITY_META[label] || { color: "#94A3B8" };
      return {
        label,
        data: ns.map((n) => f(n)),
        borderColor: isHL ? meta.color : "rgba(148, 163, 184, 0.35)",
        backgroundColor: isHL ? meta.color + "30" : "transparent",
        borderWidth: isHL ? 3.5 : 1.5,
        borderDash: isHL ? [] : [5, 5],
        pointRadius: isHL ? 4 : 0,
        pointHoverRadius: isHL ? 7 : 4,
        tension: 0.25,
        fill: isHL,
      };
    });

    if (chart) chart.destroy();
    const ctx = $("chart").getContext("2d");
    chart = new Chart(ctx, {
      type: "line",
      data: { labels: ns, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: {
            position: "top",
            labels: {
              color: "#cbd5e1",
              font: { family: "Fira Code", size: 11 },
              boxWidth: 18,
              padding: 14,
            },
          },
          tooltip: {
            backgroundColor: "#0F172A",
            borderColor: "#334155",
            borderWidth: 1,
            titleColor: "#f8fafc",
            bodyColor: "#cbd5e1",
            titleFont: { family: "Fira Code", weight: "600" },
            bodyFont: { family: "Fira Code" },
            padding: 12,
          },
        },
        scales: {
          x: {
            title: { display: true, text: "Tamaño de entrada (n)", color: "#94a3b8", font: { family: "Fira Sans" } },
            ticks: { color: "#64748b", font: { family: "Fira Code", size: 11 } },
            grid: { color: "rgba(148,163,184,0.07)" },
          },
          y: {
            type: "logarithmic",
            title: { display: true, text: "Operaciones (escala log)", color: "#94a3b8", font: { family: "Fira Sans" } },
            ticks: { color: "#64748b", font: { family: "Fira Code", size: 11 } },
            grid: { color: "rgba(148,163,184,0.07)" },
          },
        },
      },
    });
  }

  // ---- Descargas -------------------------------------------------------
  async function downloadFromApi(path, filename) {
    const res = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: editor.getValue(), filename: currentFilename }),
    });
    if (!res.ok) {
      showError("No se pudo generar el archivo.");
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 200);
  }

  $("download-report-btn").addEventListener("click", () =>
    downloadFromApi("/api/report", "reporte_complejidad.txt")
  );
  $("download-graph-btn").addEventListener("click", () =>
    downloadFromApi("/api/graph", "complexity_graph.png")
  );
});
