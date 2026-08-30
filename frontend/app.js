/**
 * Vyaparmitra AI — Executive Studio Application Logic
 * Integrates: Leaflet Map (OpenStreetMap), Chart.js, and Vyaparmitra FastAPI Backend
 */

// Configuration - Dynamically resolves origin to prevent cross-origin/CORS blocks
const API_BASE = (typeof window !== "undefined" && window.location && window.location.origin && window.location.origin.startsWith("http"))
  ? `${window.location.origin}/api/v1`
  : "http://127.0.0.1:8000/api/v1";

const API_FALLBACK = (typeof window !== "undefined" && window.location && window.location.origin && window.location.origin.startsWith("http"))
  ? `${window.location.origin}/api`
  : "http://127.0.0.1:8000/api";

// Application State
const state = {
  lat: 18.5204,
  lng: 73.8567,
  radius_km: 5.0,
  category: "grocery",
  fixed_cost: 20000.0,
  profit_per_unit: 100.0,
  poiMarkers: [],
  centerMarker: null,
  rangeCircle: null,
  chartInstance: null,
  activeLoanId: null,
};

// DOM References
const elements = {
  citySelect: document.getElementById("citySelect"),
  radiusSelect: document.getElementById("radiusSelect"),
  categorySelect: document.getElementById("categorySelect"),
  btnRunAnalysis: document.getElementById("btnRunAnalysis"),
  backendStatusPill: document.getElementById("backendStatusPill"),
  backendStatusText: document.getElementById("backendStatusText"),

  // Stats
  statShopsCount: document.getElementById("statShopsCount"),
  statPopulation: document.getElementById("statPopulation"),
  statCompetitorsCount: document.getElementById("statCompetitorsCount"),
  statNearestDist: document.getElementById("statNearestDist"),
  legendRadiusLabel: document.getElementById("legendRadiusLabel"),

  // Tabs
  tabBtns: document.querySelectorAll(".tab-btn"),
  tabContents: document.querySelectorAll(".tab-content"),

  // Chat
  chatMessages: document.getElementById("chatMessages"),
  chatForm: document.getElementById("chatForm"),
  chatInput: document.getElementById("chatInput"),
  btnClearChat: document.getElementById("btnClearChat"),
  chips: document.querySelectorAll(".chip"),

  // Opportunity & SWOT
  scoreValue: document.getElementById("scoreValue"),
  scoreGradeBadge: document.getElementById("scoreGradeBadge"),
  scoreTitle: document.getElementById("scoreTitle"),
  scoreSummary: document.getElementById("scoreSummary"),
  metricCurrentPop: document.getElementById("metricCurrentPop"),
  metricIdealPop: document.getElementById("metricIdealPop"),
  metricGapStatus: document.getElementById("metricGapStatus"),
  metricUnmetScore: document.getElementById("metricUnmetScore"),
  factorsList: document.getElementById("factorsList"),
  swotStrengthsList: document.getElementById("swotStrengthsList"),
  swotWeaknessesList: document.getElementById("swotWeaknessesList"),
  swotOpportunitiesList: document.getElementById("swotOpportunitiesList"),
  swotThreatsList: document.getElementById("swotThreatsList"),
  swotAdvice: document.getElementById("swotAdvice"),

  // Break-even
  sliderFixedCost: document.getElementById("sliderFixedCost"),
  sliderProfitUnit: document.getElementById("sliderProfitUnit"),
  valFixedCost: document.getElementById("valFixedCost"),
  valProfitUnit: document.getElementById("valProfitUnit"),
  kpiBreakevenUnits: document.getElementById("kpiBreakevenUnits"),
  kpiDailyTarget: document.getElementById("kpiDailyTarget"),
  kpiRevenueNeeded: document.getElementById("kpiRevenueNeeded"),
  breakevenChartCanvas: document.getElementById("breakevenChart"),

  // Schemes
  schemeBusinessType: document.getElementById("schemeBusinessType"),
  schemeProjectCost: document.getElementById("schemeProjectCost"),
  schemeLocation: document.getElementById("schemeLocation"),
  schemeCategory: document.getElementById("schemeCategory"),
  btnMatchSchemes: document.getElementById("btnMatchSchemes"),
  matchedSchemesContainer: document.getElementById("matchedSchemesContainer"),

  // WhatsApp
  btnSimulateHealthy: document.getElementById("btnSimulateHealthy"),
  btnSimulateDistress: document.getElementById("btnSimulateDistress"),
  mentorAlertBanner: document.getElementById("mentorAlertBanner"),
  mentorAlertText: document.getElementById("mentorAlertText"),
  btnRefreshLogs: document.getElementById("btnRefreshLogs"),
  surveyLogsList: document.getElementById("surveyLogsList"),
};

// ==============================================================================
// Initialization
// ==============================================================================
let map = null;

window.addEventListener("DOMContentLoaded", () => {
  // 1. Bind UI events first so buttons and chat are immediately interactive
  try {
    bindEvents();
  } catch (err) {
    console.error("UI event binding error:", err);
  }

  // 2. Safely initialize Map (independent of Leaflet network latency)
  try {
    if (typeof L !== "undefined") {
      initMap();
    } else {
      console.warn("Leaflet library not ready yet");
    }
  } catch (err) {
    console.warn("Map initialization deferred:", err);
  }

  // 3. Safely initialize Chart.js
  try {
    if (typeof Chart !== "undefined") {
      initChart();
    } else {
      console.warn("Chart.js library not ready yet");
    }
  } catch (err) {
    console.warn("Chart initialization deferred:", err);
  }

  // 4. Backend Health Check
  try {
    checkBackendHealth();
  } catch (err) {}

  // 5. Initial market overview
  try {
    runFullAnalysis();
  } catch (err) {}
});

// ==============================================================================
// OpenStreetMap & Leaflet Map Logic
// ==============================================================================
function initMap() {
  map = L.map("osmMap", {
    center: [state.lat, state.lng],
    zoom: 13,
    zoomControl: false,
  });

  L.control.zoom({ position: "topright" }).addTo(map);

  // Modern CartoDB Voyager tiles (clean, high contrast, free OSM base)
  L.tileLayer("https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/">CARTO</a>',
    subdomains: "abcd",
    maxZoom: 19,
  }).addTo(map);

  // Initial Center Marker & Catchment Range Circle
  updateMapCenter(state.lat, state.lng);

  // Click on map to relocate shop
  map.on("click", (e) => {
    state.lat = parseFloat(e.latlng.lat.toFixed(4));
    state.lng = parseFloat(e.latlng.lng.toFixed(4));
    updateMapCenter(state.lat, state.lng);
    appendBotMessage(`📍 Location updated to coordinates: <strong>${state.lat}, ${state.lng}</strong>. Running fresh spatial analysis...`);
    runFullAnalysis();
  });
}

function updateMapCenter(lat, lng) {
  if (state.centerMarker) {
    map.removeLayer(state.centerMarker);
  }
  if (state.rangeCircle) {
    map.removeLayer(state.rangeCircle);
  }

  // Range Circle
  state.rangeCircle = L.circle([lat, lng], {
    radius: state.radius_km * 1000,
    color: "#6366f1",
    weight: 2,
    dashArray: "6, 6",
    fillColor: "#6366f1",
    fillOpacity: 0.08,
  }).addTo(map);

  // Center Marker
  state.centerMarker = L.circleMarker([lat, lng], {
    radius: 10,
    color: "#ffffff",
    weight: 3,
    fillColor: "#3b82f6",
    fillOpacity: 1,
  })
    .addTo(map)
    .bindPopup(`<strong>Proposed Business Center</strong><br>Lat: ${lat}, Lng: ${lng}<br>Radius: ${state.radius_km} km`)
    .openPopup();

  map.setView([lat, lng], state.radius_km > 5 ? 12 : 13);
  elements.legendRadiusLabel.textContent = `${state.radius_km} km Trade Catchment`;
}

function clearPoiMarkers() {
  state.poiMarkers.forEach((m) => map.removeLayer(m));
  state.poiMarkers = [];
}

function plotPois(pois) {
  clearPoiMarkers();

  pois.forEach((poi) => {
    let color = "#ef4444"; // default red for shops
    if (poi.category === "institution") color = "#10b981"; // green for schools/colleges
    if (poi.category === "settlement") color = "#f59e0b"; // amber for villages

    const marker = L.circleMarker([poi.lat, poi.lng], {
      radius: 5,
      fillColor: color,
      color: "#ffffff",
      weight: 1,
      opacity: 0.9,
      fillOpacity: 0.8,
    }).addTo(map);

    marker.bindPopup(`
      <strong>${poi.name || "Unnamed Point"}</strong><br/>
      Category: <code>${poi.category}</code><br/>
      Type: <em>${poi.shop_type || poi.amenity_type || "N/A"}</em>
    `);

    state.poiMarkers.push(marker);
  });
}

// ==============================================================================
// Backend API Integration
// ==============================================================================
async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`, { method: "GET" });
    if (res.ok) {
      elements.backendStatusPill.className = "status-pill status-online";
      elements.backendStatusText.textContent = "Backend Live (Port 8000)";
      return true;
    }
  } catch (err) {
    elements.backendStatusPill.className = "status-pill status-offline";
    elements.backendStatusText.textContent = "Offline (Check Uvicorn)";
  }
  return false;
}

// Run All Core Analytics
async function runFullAnalysis() {
  elements.btnRunAnalysis.disabled = true;
  elements.btnRunAnalysis.innerHTML = '<span class="pulse-dot"></span> Analyzing...';

  try {
    // 1. Geospatial POIs & Demographics
    const geoPayload = {
      lat: state.lat,
      lng: state.lng,
      radius_km: state.radius_km,
    };

    let geoData = null;
    try {
      const geoRes = await fetch(`${API_BASE}/market-analysis`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(geoPayload),
      });
      if (geoRes.ok) {
        const json = await geoRes.json();
        geoData = json.data;
      }
    } catch (e) {
      console.warn("Direct /api/v1/market-analysis failed, trying /api:", e);
      const fallbackRes = await fetch(`${API_FALLBACK}/market-analysis`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(geoPayload),
      });
      if (fallbackRes.ok) {
        const json = await fallbackRes.json();
        geoData = json.data;
      }
    }

    if (geoData) {
      const totalShops = geoData.metrics?.total_shops ?? 0;
      const pop = geoData.population_snapshot?.estimated_population ?? 0;
      const pois = geoData.pois || [];

      elements.statShopsCount.textContent = totalShops.toLocaleString();
      elements.statPopulation.textContent = `~${pop.toLocaleString()}`;
      plotPois(pois);
    }

    // 2. Competitors
    let competitorCount = 0;
    let nearestDist = "—";
    try {
      const compRes = await fetch(
        `${API_BASE}/competitors?lat=${state.lat}&lng=${state.lng}&category=${encodeURIComponent(state.category)}&radius_km=${state.radius_km}`
      );
      if (compRes.ok) {
        const compJson = await compRes.json();
        competitorCount = compJson.count || 0;
        if (compJson.competitors && compJson.competitors.length > 0) {
          nearestDist = `${compJson.competitors[0].distance_km.toFixed(2)} km`;
        }
      }
    } catch (e) {
      console.warn("Competitor endpoint failed:", e);
    }

    elements.statCompetitorsCount.textContent = competitorCount;
    elements.statNearestDist.textContent = nearestDist;

    // 3. Opportunity Score & Factors
    await loadOpportunityScore();

    // 4. SWOT Analysis
    await loadSwotAnalysis(competitorCount, nearestDist);

    // 5. Update Break-Even Calculations
    recalculateBreakEven();

  } catch (err) {
    console.error("Analysis error:", err);
  } finally {
    elements.btnRunAnalysis.disabled = false;
    elements.btnRunAnalysis.innerHTML = '<span class="btn-icon">⚡</span> Run Live Analysis';
  }
}

async function loadOpportunityScore() {
  try {
    const payload = {
      lat: state.lat,
      lng: state.lng,
      radius_km: state.radius_km,
      category: state.category,
      fixed_cost: state.fixed_cost,
      profit_per_unit: state.profit_per_unit,
    };

    const res = await fetch(`${API_BASE}/analytics/opportunity-score`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      const data = await res.json();
      const score = Math.round(data.overall_opportunity_score || 0);

      elements.scoreValue.textContent = score;
      elements.scoreGradeBadge.textContent = `Grade: ${data.grade || "B"}`;
      elements.scoreTitle.textContent = `${state.category.toUpperCase()} Market Feasibility: ${data.grade}`;
      elements.scoreSummary.textContent = data.summary || "Synthesized from demographic scale, unmet local demand, and breakeven risk.";

      // Color ring
      let ringColor = "#10b981"; // green
      if (score < 60) ringColor = "#f59e0b"; // yellow
      if (score < 40) ringColor = "#ef4444"; // red
      document.getElementById("scoreCircle").style.borderColor = ringColor;

      // Factors List
      if (data.factors && data.factors.length > 0) {
        elements.factorsList.innerHTML = data.factors
          .map(
            (f) => `
          <div class="factor-row" style="display:flex; justify-content:space-between; padding:6px 0; border-bottom:1px solid rgba(255,255,255,0.05); font-size:0.8rem;">
            <span>${f.factor_name} <small style="color:#64748b">(${Math.round(f.weight * 100)}% wt)</small></span>
            <strong style="color:${f.score >= 60 ? "#34d399" : "#fbbf24"}">${f.score}/100</strong>
          </div>
        `
          )
          .join("");
      }

      // Demand Gap
      await loadGapAnalysis();
    }
  } catch (err) {
    console.warn("Opportunity score error:", err);
  }
}

async function loadGapAnalysis() {
  try {
    const pop = parseInt(elements.statPopulation.textContent.replace(/\D/g, "") || "15000", 10);
    const comps = parseInt(elements.statCompetitorsCount.textContent || "2", 10);

    const payload = {
      category: state.category,
      estimated_population: pop,
      competitor_count: comps,
    };

    const res = await fetch(`${API_BASE}/analytics/gap-analysis`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      const data = await res.json();
      elements.metricCurrentPop.textContent = `${Math.round(data.current_pop_per_shop).toLocaleString()}`;
      elements.metricIdealPop.textContent = `Ideal benchmark: ~${data.benchmark_pop_per_shop.toLocaleString()}`;
      elements.metricGapStatus.textContent = data.gap_status;
      elements.metricUnmetScore.textContent = `Unmet demand index: ${data.unmet_demand_score}/100`;
    }
  } catch (err) {
    console.warn("Gap analysis error:", err);
  }
}

async function loadSwotAnalysis(competitorCount, nearestDist) {
  try {
    const pop = parseInt(elements.statPopulation.textContent.replace(/\D/g, "") || "15000", 10);
    const distNum = parseFloat(nearestDist) || 1.5;

    const payload = {
      category: state.category,
      estimated_population: pop,
      competitor_count: competitorCount || 1,
      nearest_competitor_km: distNum,
      fixed_cost: state.fixed_cost,
      profit_per_unit: state.profit_per_unit,
      breakeven_units: state.fixed_cost / state.profit_per_unit,
    };

    const res = await fetch(`${API_BASE}/analytics/swot`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      const data = await res.json();

      const renderList = (el, items) => {
        el.innerHTML = (items || []).map((i) => `<li>${i}</li>`).join("");
      };

      renderList(elements.swotStrengthsList, data.strengths);
      renderList(elements.swotWeaknessesList, data.weaknesses);
      renderList(elements.swotOpportunitiesList, data.opportunities);
      renderList(elements.swotThreatsList, data.threats);

      elements.swotAdvice.innerHTML = `<strong>Strategic Advice:</strong> ${data.strategic_advice || "Focus on building localized supplier relationships."}`;
    }
  } catch (err) {
    console.warn("SWOT load error:", err);
  }
}

// ==============================================================================
// Break-Even Economics & Chart.js
// ==============================================================================
function initChart() {
  const ctx = elements.breakevenChartCanvas.getContext("2d");

  state.chartInstance = new Chart(ctx, {
    type: "line",
    data: {
      labels: ["Month 1", "Month 2", "Month 3", "Month 4", "Month 5", "Month 6"],
      datasets: [
        {
          label: "Projected Net Profit (₹)",
          data: [0, 0, 0, 0, 0, 0],
          borderColor: "#10b981",
          backgroundColor: "rgba(16, 185, 129, 0.15)",
          fill: true,
          tension: 0.35,
          borderWidth: 2.5,
          pointRadius: 4,
          pointBackgroundColor: "#10b981",
        },
        {
          label: "Fixed Overhead Burden (₹)",
          data: [0, 0, 0, 0, 0, 0],
          borderColor: "#ef4444",
          borderDash: [5, 5],
          tension: 0,
          borderWidth: 1.5,
          pointRadius: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: "#94a3b8", font: { family: "Inter", size: 11 } },
        },
      },
      scales: {
        x: {
          ticks: { color: "#64748b" },
          grid: { color: "rgba(255,255,255,0.05)" },
        },
        y: {
          ticks: { color: "#64748b" },
          grid: { color: "rgba(255,255,255,0.05)" },
        },
      },
    },
  });
}

function recalculateBreakEven() {
  const unitsNeeded = Math.ceil(state.fixed_cost / Math.max(state.profit_per_unit, 1));
  const dailyTarget = (unitsNeeded / 30).toFixed(1);
  const revenueNeeded = (unitsNeeded * (state.profit_per_unit * 2)).toLocaleString();

  elements.kpiBreakevenUnits.textContent = unitsNeeded.toLocaleString();
  elements.kpiDailyTarget.textContent = dailyTarget;
  elements.kpiRevenueNeeded.textContent = `₹${revenueNeeded}`;

  // Update Chart 6-Month trajectory
  if (state.chartInstance) {
    const overhead = state.fixed_cost;
    // Ramp-up multipliers: Month 1 at 70%, Month 2 at 90%, Month 3 at 110%, Month 4 at 130%, Month 5 at 150%, Month 6 at 170%
    const multipliers = [0.7, 0.9, 1.15, 1.35, 1.55, 1.75];
    const profits = multipliers.map((m) => Math.round(unitsNeeded * m * state.profit_per_unit - overhead));
    const overheadLine = Array(6).fill(overhead);

    state.chartInstance.data.datasets[0].data = profits;
    state.chartInstance.data.datasets[1].data = overheadLine;
    state.chartInstance.update();
  }
}

// ==============================================================================
// Government Scheme Matcher
// ==============================================================================
async function matchGovernmentSchemes() {
  elements.matchedSchemesContainer.innerHTML = '<div class="placeholder-text">Matching schemes against Ministry parameters...</div>';

  try {
    const payload = {
      business_type: elements.schemeBusinessType.value,
      project_cost: parseFloat(elements.schemeProjectCost.value),
      location: elements.schemeLocation.value,
      category: elements.schemeCategory.value,
    };

    const res = await fetch(`${API_BASE}/schemes/match`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (res.ok) {
      const data = await res.json();
      const results = data.results || [];

      if (results.length === 0) {
        elements.matchedSchemesContainer.innerHTML = '<div class="placeholder-text">No schemes found matching this exact profile.</div>';
        return;
      }

      elements.matchedSchemesContainer.innerHTML = results
        .map((r) => {
          const passBadge = r.passed
            ? '<span class="scheme-badge" style="background:rgba(16,185,129,0.2); color:#34d399;">Eligible Match</span>'
            : '<span class="scheme-badge" style="background:rgba(239,68,68,0.2); color:#f87171;">Partial / Review</span>';

          const passedConds = r.conditions.filter((c) => c.passed).length;

          return `
          <div class="scheme-card">
            <div class="scheme-card-top">
              <h4>${r.scheme_name}</h4>
              ${passBadge}
            </div>
            <p style="font-size:0.75rem; color:#94a3b8; margin-bottom:8px;">Criteria Met: <strong>${passedConds}/${r.conditions.length}</strong> (${r.score}% Match)</p>
            <p style="font-size:0.72rem; color:#64748b; border-left:2px solid #6366f1; padding-left:8px;">${r.disclaimer}</p>
          </div>
        `;
        })
        .join("");
    }
  } catch (err) {
    console.error("Scheme match error:", err);
    elements.matchedSchemesContainer.innerHTML = '<div class="placeholder-text" style="color:#ef4444">Failed to match schemes. Ensure backend is running.</div>';
  }
}

// ==============================================================================
// WhatsApp Health Simulator
// ==============================================================================
async function ensureDemoLoan() {
  if (state.activeLoanId) return state.activeLoanId;

  try {
    const res = await fetch(`${API_FALLBACK}/loans`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: `user-${Math.random().toString(36).substring(2, 7)}`,
        phone_number: "+919876543210",
        business_name: "Sharma General Store",
        loan_amount: 250000.0,
      }),
    });
    if (res.ok) {
      const data = await res.json();
      state.activeLoanId = data.loan_id;
      return state.activeLoanId;
    }
  } catch (e) {
    console.warn("Failed to create demo loan, generating random ID:", e);
    state.activeLoanId = `loan-${Date.now()}`;
  }
  return state.activeLoanId;
}

async function simulateWhatsAppResponse(replyText, isDistress = false) {
  const loanId = await ensureDemoLoan();

  try {
    // 1. Post response to /health-checks/respond
    const res = await fetch(`${API_FALLBACK}/health-checks/respond`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        loan_id: loanId,
        message: replyText,
      }),
    });

    if (res.ok) {
      const data = await res.json();

      if (data.alert_created || isDistress) {
        elements.mentorAlertBanner.className = "alert-banner";
        elements.mentorAlertText.textContent = `CRITICAL: Borrower responded with ${data.concerning_count} concerning indicators (${replyText}). Mentor intervention flagged!`;
        appendBotMessage(`🚨 <strong>MENTOR ALERT TRIGGERED:</strong> Borrower flagged distress with message: <em>"${replyText}"</em>. Credit risk protocol activated!`);
      } else {
        elements.mentorAlertBanner.className = "alert-banner alert-hidden";
        appendBotMessage(`✅ <strong>WhatsApp Check-in Recorded:</strong> Borrower reported healthy sales & on-time EMI (${replyText}).`);
      }

      // Prepend to log
      const logEntry = document.createElement("div");
      logEntry.className = "log-item";
      logEntry.style.marginBottom = "4px";
      logEntry.innerHTML = `<span style="color:#64748b">[${new Date().toLocaleTimeString()}]</span> <strong>${replyText}</strong> — Concerning: ${data.concerning_count}`;
      elements.surveyLogsList.prepend(logEntry);
    }
  } catch (err) {
    console.error("WhatsApp simulation error:", err);
  }
}

// ==============================================================================
// Mitra AI Chatbot Logic
// ==============================================================================
function appendUserMessage(text) {
  const container = elements.chatMessages || document.getElementById("chatMessages");
  if (!container) return;
  const msgEl = document.createElement("div");
  msgEl.className = "chat-msg user-msg";
  msgEl.innerHTML = `
    <div class="msg-avatar">👤</div>
    <div class="msg-bubble"><p>${escapeHtml(text)}</p></div>
  `;
  container.appendChild(msgEl);
  container.scrollTop = container.scrollHeight;
}

function appendBotMessage(html) {
  const container = elements.chatMessages || document.getElementById("chatMessages");
  if (!container) return;
  const msgEl = document.createElement("div");
  msgEl.className = "chat-msg bot-msg";
  msgEl.innerHTML = `
    <div class="msg-avatar">🤖</div>
    <div class="msg-bubble">${html}</div>
  `;
  container.appendChild(msgEl);
  container.scrollTop = container.scrollHeight;
}

function formatMarkdown(text) {
  if (!text) return "";
  let html = escapeHtml(text);
  // Headers
  html = html.replace(/^### (.*$)/gim, '<h4 style="margin:8px 0 4px 0; color:#818cf8;">$1</h4>');
  html = html.replace(/^## (.*$)/gim, '<h3 style="margin:10px 0 6px 0; color:#a5b4fc;">$1</h3>');
  // Bold & Italic
  html = html.replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>');
  html = html.replace(/\*(.*?)\*/gim, '<em>$1</em>');
  // Lists
  html = html.replace(/^\s*[\-\*]\s+(.*$)/gim, '<li style="margin-left:16px;">$1</li>');
  html = html.replace(/^\s*\d+\.\s+(.*$)/gim, '<li style="margin-left:16px;">$1</li>');
  // Paragraphs
  html = html.replace(/\n\n+/g, '</p><p style="margin-top:6px;">');
  html = html.replace(/\n/g, '<br/>');
  return `<p>${html}</p>`;
}

async function handleChatInput(userText) {
  if (!userText || typeof userText !== "string" || !userText.trim()) return;

  const chatInput = elements.chatInput || document.getElementById("chatInput");
  const chatMessages = elements.chatMessages || document.getElementById("chatMessages");

  appendUserMessage(userText);
  if (chatInput) chatInput.value = "";

  // Append Thinking Indicator
  const thinkingId = "thinking-" + Date.now();
  const thinkingEl = document.createElement("div");
  thinkingEl.className = "chat-msg bot-msg";
  thinkingEl.id = thinkingId;
  thinkingEl.innerHTML = `
    <div class="msg-avatar">🤖</div>
    <div class="msg-bubble" style="display:flex; align-items:center; gap:8px;">
      <span class="pulse-dot" style="position:static; display:inline-block;"></span>
      <span style="color:#818cf8; font-size:0.8rem;">Mitra AI is thinking & reasoning through your numbers...</span>
    </div>
  `;
  if (chatMessages) {
    chatMessages.appendChild(thinkingEl);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  // Prepare Live Grounded Business Context with complete null-safety
  const context = {
    category: state.category || "General",
    lat: state.lat || 18.5204,
    lng: state.lng || 73.8567,
    radius_km: state.radius_km || 5.0,
    shops_count: elements.statShopsCount?.textContent || "Unknown",
    population: elements.statPopulation?.textContent || "Unknown",
    competitors_count: elements.statCompetitorsCount?.textContent || "0",
    nearest_dist: elements.statNearestDist?.textContent || "Unknown",
    fixed_cost: state.fixed_cost || 20000,
    profit_per_unit: state.profit_per_unit || 100,
    breakeven_units: elements.kpiBreakevenUnits?.textContent || "Unknown",
    daily_target: elements.kpiDailyTarget?.textContent || "Unknown",
  };

  try {
    let responseText = null;
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 25000);

    try {
      const res = await fetch(`${API_BASE}/analytics/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userText, context: context }),
        signal: controller.signal,
      });
      if (res.ok) {
        const json = await res.json();
        responseText = json.response;
      } else {
        console.warn(`Primary chat status ${res.status}:`, await res.text());
      }
    } catch (e) {
      console.warn("Direct chat endpoint attempt failed, trying fallback:", e);
      try {
        const fallbackRes = await fetch(`${API_FALLBACK}/analytics/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: userText, context: context }),
          signal: controller.signal,
        });
        if (fallbackRes.ok) {
          const json = await fallbackRes.json();
          responseText = json.response;
        }
      } catch (err2) {
        console.warn("Fallback chat endpoint also failed:", err2);
      }
    } finally {
      clearTimeout(timeoutId);
    }

    // Remove thinking indicator
    const thinkingNode = document.getElementById(thinkingId);
    if (thinkingNode) thinkingNode.remove();

    if (responseText) {
      appendBotMessage(formatMarkdown(responseText));

      // If user asks to analyze or change location/break-even, trigger background sync
      const queryLower = userText.toLowerCase();
      if (queryLower.includes("analyze") || queryLower.includes("location") || queryLower.includes("update")) {
        runFullAnalysis();
      }
    } else {
      appendBotMessage(`
        <p>I am analyzing your <strong>${state.category.toUpperCase()}</strong> setup at coordinates <strong>${state.lat}, ${state.lng}</strong>.</p>
        <p>Your current monthly overhead is <strong>₹${state.fixed_cost.toLocaleString()}</strong> requiring <strong>${elements.kpiDailyTarget?.textContent || 'several'} daily sales</strong> to break even.</p>
        <p><em>(Tip: Make sure the FastAPI server is running on port 8000 and try refreshing your browser window.)</em></p>
      `);
    }
  } catch (err) {
    console.error("Chatbot generation error:", err);
    const thinkingNode = document.getElementById(thinkingId);
    if (thinkingNode) thinkingNode.remove();
    appendBotMessage(`<p style="color:#f87171;">⚠️ Network connection error connecting to Gemini AI. Please refresh the page (Ctrl+F5) and ensure backend is running.</p>`);
  }
}

// ==============================================================================
// Event Listeners & Bindings
// ==============================================================================
function bindEvents() {
  // 1. Chat Form, Send Button & Enter Key (Priority Binding)
  const chatForm = elements.chatForm || document.getElementById("chatForm");
  const chatInput = elements.chatInput || document.getElementById("chatInput");
  const btnSend = document.getElementById("btnSendMessage");

  if (chatForm) {
    chatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      if (chatInput && chatInput.value) {
        handleChatInput(chatInput.value);
      }
    });
  }

  if (btnSend) {
    btnSend.addEventListener("click", (e) => {
      e.preventDefault();
      if (chatInput && chatInput.value) {
        handleChatInput(chatInput.value);
      }
    });
  }

  if (chatInput) {
    chatInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        if (chatInput.value) {
          handleChatInput(chatInput.value);
        }
      }
    });
  }

  // Prompt Chips
  const chips = elements.chips || document.querySelectorAll(".chip");
  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      handleChatInput(chip.getAttribute("data-prompt"));
    });
  });

  // Clear Chat
  if (elements.btnClearChat) {
    elements.btnClearChat.addEventListener("click", () => {
      elements.chatMessages.innerHTML = `
        <div class="chat-msg bot-msg">
          <div class="msg-avatar">🤖</div>
          <div class="msg-bubble"><p>Chat history cleared. How can I assist your business today?</p></div>
        </div>
      `;
    });
  }

  // City Select
  if (elements.citySelect) {
    elements.citySelect.addEventListener("change", (e) => {
      const [lat, lng] = e.target.value.split(",").map(Number);
      state.lat = lat;
      state.lng = lng;
      updateMapCenter(lat, lng);
      runFullAnalysis();
    });
  }

  // Radius Select
  if (elements.radiusSelect) {
    elements.radiusSelect.addEventListener("change", (e) => {
      state.radius_km = parseFloat(e.target.value);
      updateMapCenter(state.lat, state.lng);
      runFullAnalysis();
    });
  }

  // Category Select
  if (elements.categorySelect) {
    elements.categorySelect.addEventListener("change", (e) => {
      state.category = e.target.value;
      runFullAnalysis();
    });
  }

  // Run Analysis Button
  if (elements.btnRunAnalysis) {
    elements.btnRunAnalysis.addEventListener("click", () => {
      runFullAnalysis();
    });
  }

  // Tab Switching
  const tabBtns = elements.tabBtns || document.querySelectorAll(".tab-btn");
  tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));

      btn.classList.add("active");
      const targetTab = btn.getAttribute("data-tab");
      const targetEl = document.getElementById(targetTab);
      if (targetEl) targetEl.classList.add("active");
    });
  });

  // Clear Chat
  elements.btnClearChat.addEventListener("click", () => {
    elements.chatMessages.innerHTML = `
      <div class="chat-msg bot-msg">
        <div class="msg-avatar">🤖</div>
        <div class="msg-bubble"><p>Chat history cleared. How can I assist your business today?</p></div>
      </div>
    `;
  });

  // Sliders
  elements.sliderFixedCost.addEventListener("input", (e) => {
    state.fixed_cost = parseFloat(e.target.value);
    elements.valFixedCost.textContent = `₹${state.fixed_cost.toLocaleString()}`;
    recalculateBreakEven();
  });

  elements.sliderProfitUnit.addEventListener("input", (e) => {
    state.profit_per_unit = parseFloat(e.target.value);
    elements.valProfitUnit.textContent = `₹${state.profit_per_unit.toLocaleString()}`;
    recalculateBreakEven();
  });

  // Match Schemes
  elements.btnMatchSchemes.addEventListener("click", () => {
    matchGovernmentSchemes();
  });

  // WhatsApp Simulation
  elements.btnSimulateHealthy.addEventListener("click", () => {
    simulateWhatsAppResponse("GOOD, ON_TIME, NO", false);
  });

  elements.btnSimulateDistress.addEventListener("click", () => {
    simulateWhatsAppResponse("FALLING, MISSED, YES", true);
  });

  elements.btnRefreshLogs.addEventListener("click", async () => {
    try {
      const res = await fetch(`${API_FALLBACK}/alerts`);
      if (res.ok) {
        const json = await res.json();
        const count = json.alerts ? json.alerts.length : 0;
        appendBotMessage(`Checked alerts: <strong>${count}</strong> active mentor alert(s) in database.`);
      }
    } catch (e) {
      console.warn("Could not fetch alerts:", e);
    }
  });

  // Legend Toggle
  const legendBtn = document.getElementById("legendCloseBtn");
  if (legendBtn) {
    legendBtn.addEventListener("click", () => {
      const items = document.querySelector(".legend-items");
      const hint = document.querySelector(".legend-hint");
      if (items.style.display === "none") {
        items.style.display = "flex";
        hint.style.display = "block";
        legendBtn.textContent = "▾";
      } else {
        items.style.display = "none";
        hint.style.display = "none";
        legendBtn.textContent = "▸";
      }
    });
  }
}
