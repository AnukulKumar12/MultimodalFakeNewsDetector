/**
 * Multimodal Fake News Detection System - Frontend Client Logic
 * Handles:
 * - Authentication (Signup / Login Modal on launch, DB user persistence)
 * - Multimodal Image + Text and Text-only Prediction Pipeline
 * - Real-time UI updates matching Report GUI Pages 44 & 45
 * - Live Indian News Feed integration with 1-click verification
 * - Prediction History Management
 */

// Application State
let currentMode = "multimodal"; // 'multimodal' or 'text_only'
let selectedImageFile = null;
let currentUser = null;
let authToken = localStorage.getItem("fakenews_auth_token") || null;

// =================== BUILT-IN RELIABLE IMAGE ASSETS (SVG DATA-URLS) =================== //
const SVG_ISRO = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(`
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b132b"/>
      <stop offset="100%" stop-color="#1c2541"/>
    </linearGradient>
    <linearGradient id="panel" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#0284c7"/>
    </linearGradient>
  </defs>
  <rect width="640" height="440" fill="url(#bg)"/>
  <circle cx="320" cy="520" r="320" fill="#0369a1" opacity="0.4"/>
  <circle cx="320" cy="520" r="310" fill="#0284c7"/>
  <rect x="270" y="140" width="100" height="130" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="3"/>
  <rect x="110" y="170" width="140" height="70" rx="6" fill="url(#panel)" stroke="#0284c7" stroke-width="2"/>
  <line x1="155" y1="170" x2="155" y2="240" stroke="#bae6fd" stroke-width="2"/>
  <line x1="205" y1="170" x2="205" y2="240" stroke="#bae6fd" stroke-width="2"/>
  <rect x="390" y="170" width="140" height="70" rx="6" fill="url(#panel)" stroke="#0284c7" stroke-width="2"/>
  <line x1="435" y1="170" x2="435" y2="240" stroke="#bae6fd" stroke-width="2"/>
  <line x1="485" y1="170" x2="485" y2="240" stroke="#bae6fd" stroke-width="2"/>
  <circle cx="320" cy="180" r="22" fill="#94a3b8"/>
  <circle cx="320" cy="180" r="10" fill="#38bdf8"/>
  <rect x="140" y="30" width="360" height="50" rx="8" fill="rgba(15, 23, 42, 0.75)" stroke="#38bdf8" stroke-width="1.5"/>
  <text x="320" y="62" font-family="system-ui, sans-serif" font-size="20" font-weight="bold" fill="#38bdf8" text-anchor="middle">ISRO EARTH SATELLITE (REAL)</text>
</svg>`);

const SVG_CLOUDS = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(`
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
  <defs>
    <linearGradient id="sky" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#bae6fd"/>
    </linearGradient>
  </defs>
  <rect width="640" height="440" fill="url(#sky)"/>
  <g fill="#ffffff">
    <circle cx="180" cy="220" r="65"/>
    <circle cx="230" cy="180" r="75"/>
    <circle cx="300" cy="210" r="65"/>
    <circle cx="370" cy="190" r="70"/>
    <circle cx="430" cy="220" r="60"/>
    <circle cx="480" cy="240" r="50"/>
    <rect x="180" y="220" width="300" height="60" rx="15"/>
  </g>
  <circle cx="240" cy="190" r="25" fill="#f1f5f9" opacity="0.6"/>
  <circle cx="360" cy="200" r="30" fill="#f1f5f9" opacity="0.6"/>
  <rect x="120" y="30" width="400" height="52" rx="8" fill="rgba(220, 38, 38, 0.9)"/>
  <text x="320" y="63" font-family="system-ui, sans-serif" font-size="20" font-weight="bold" fill="#ffffff" text-anchor="middle">COTTON BALLS IN SKY (HOAX)</text>
  <rect x="180" y="340" width="280" height="40" rx="20" fill="rgba(15, 23, 42, 0.8)"/>
  <text x="320" y="365" font-family="system-ui, sans-serif" font-size="14" font-weight="600" fill="#fca5a5" text-anchor="middle">Fabricated / Satirical News Meme</text>
</svg>`);

const SVG_ALIEN = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(`
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
  <defs>
    <linearGradient id="night" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#312e81"/>
    </linearGradient>
  </defs>
  <rect width="640" height="440" fill="url(#night)"/>
  <polygon points="40,440 220,200 380,440" fill="#1e1b4b"/>
  <polygon points="170,266 220,200 270,266" fill="#ffffff"/>
  <polygon points="260,440 440,160 620,440" fill="#2e1065"/>
  <polygon points="380,240 440,160 500,240" fill="#ffffff"/>
  <ellipse cx="320" cy="130" rx="90" ry="24" fill="#ef4444" opacity="0.85"/>
  <ellipse cx="320" cy="122" rx="45" ry="18" fill="#fca5a5"/>
  <ellipse cx="320" cy="130" rx="100" ry="26" fill="none" stroke="#f87171" stroke-width="4"/>
  <rect x="120" y="30" width="400" height="52" rx="8" fill="rgba(220, 38, 38, 0.9)"/>
  <text x="320" y="63" font-family="system-ui, sans-serif" font-size="20" font-weight="bold" fill="#ffffff" text-anchor="middle">HIMALAYAN ALIEN BASE (FAKE)</text>
</svg>`);

const SVG_RBI = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(`
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" width="640" height="440">
  <rect width="640" height="440" fill="#064e3b"/>
  <rect x="50" y="70" width="540" height="300" rx="12" fill="#047857" stroke="#34d399" stroke-width="4"/>
  <circle cx="160" cy="220" r="60" fill="#065f46" stroke="#6ee7b7" stroke-width="3"/>
  <text x="160" y="232" font-family="system-ui, sans-serif" font-size="34" font-weight="bold" fill="#ecfdf5" text-anchor="middle">₹500</text>
  <text x="370" y="150" font-family="system-ui, sans-serif" font-size="22" font-weight="bold" fill="#ffffff" text-anchor="middle">RESERVE BANK OF INDIA</text>
  <text x="370" y="190" font-family="system-ui, sans-serif" font-size="14" fill="#a7f3d0" text-anchor="middle">GUARANTEED BY CENTRAL GOVT</text>
  <rect x="260" y="240" width="220" height="54" rx="8" fill="#dc2626" transform="rotate(-6 370 267)"/>
  <text x="370" y="275" font-family="system-ui, sans-serif" font-size="18" font-weight="bold" fill="#ffffff" text-anchor="middle" transform="rotate(-6 370 267)">RUMOR DEBUNKED</text>
</svg>`);

// Built-in Quick Test Samples
const SAMPLES = {
  isro: {
    text: "The Indian Space Research Organisation (ISRO) has successfully completed the static ground testing for the Gaganyaan orbital human spaceflight crew escape system at Sriharikota.",
    mode: "multimodal",
    image: SVG_ISRO
  },
  clouds: {
    text: "Scientists Discover That Clouds Are Actually Giant Cotton Balls Floating in the Sky.",
    mode: "multimodal",
    image: SVG_CLOUDS
  },
  alien: {
    text: "SHOCKING DISCOVERY! Mountaineers stumble upon underground alien base in Himalayas! Secret military files leak evidence that government has been hiding extraterrestrial contact since 1962!",
    mode: "multimodal",
    image: "/uploads/himalayan_alien.jpg",
    fallback: SVG_ALIEN
  },
  rbi: {
    text: "URGENT WARNING: Reserve Bank of India to ban and confiscate all 500 Rupee notes starting this Sunday! Forward this viral message to 10 groups right now before ATMs stop dispensing money!",
    mode: "multimodal",
    image: SVG_RBI
  }
};

// Convert image URL or Data URL to File object for FormData upload
async function urlToFile(url, filename) {
  try {
    const res = await fetch(url);
    const blob = await res.blob();
    return new File([blob], filename, { type: blob.type || "image/jpeg" });
  } catch (err) {
    // Canvas fallback if fetch fails
    const canvas = document.createElement("canvas");
    canvas.width = 400;
    canvas.height = 300;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#1e293b";
    ctx.fillRect(0, 0, 400, 300);
    ctx.fillStyle = "#38bdf8";
    ctx.font = "bold 20px sans-serif";
    ctx.fillText("News Image Feature", 30, 150);
    return new Promise(resolve => {
      canvas.toBlob(b => {
        resolve(new File([b], filename, { type: "image/jpeg" }));
      }, "image/jpeg");
    });
  }
}

// ----------------- INITIALIZATION ----------------- //
document.addEventListener("DOMContentLoaded", () => {
  initEventListeners();
  checkAuthSession();
  fetchIndiaNews();
  loadHistory();

  // Prompt authentication modal on first launch if not logged in
  if (!authToken) {
    setTimeout(() => {
      openAuthModal("login");
    }, 600);
  }
});

function initEventListeners() {
  const textarea = document.getElementById("newsTextInput");
  textarea.addEventListener("input", () => {
    document.getElementById("charCount").innerText = `${textarea.value.length} characters`;
  });

  // Dropzone drag & drop handlers
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("imageInput");

  // Clicking anywhere inside dropzone opens file browser
  dropzone.addEventListener("click", (e) => {
    if (e.target !== fileInput && !e.target.closest(".btn-remove-image")) {
      fileInput.click();
    }
  });

  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("dragover");
  });
  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("dragover");
  });
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleImageFile(e.dataTransfer.files[0]);
    }
  });
}

// ----------------- NAVIGATION & TABS ----------------- //
function switchNav(section) {
  document.querySelectorAll(".nav-item").forEach(item => item.classList.remove("active"));
  const clicked = Array.from(document.querySelectorAll(".nav-item")).find(el => el.getAttribute("href") === `#${section}-section`);
  if (clicked) clicked.classList.add("active");
}

// ----------------- MODE SELECTOR ----------------- //
function setMode(mode) {
  currentMode = mode;
  const mmCard = document.getElementById("modeMultimodal");
  const toCard = document.getElementById("modeTextOnly");
  const imgGroup = document.getElementById("imageUploadGroup");

  if (mode === "multimodal") {
    mmCard.classList.add("active");
    toCard.classList.remove("active");
    imgGroup.classList.remove("hidden");
  } else {
    toCard.classList.add("active");
    mmCard.classList.remove("active");
    imgGroup.classList.add("hidden");
  }
}

// ----------------- IMAGE UPLOAD & PREVIEW ----------------- //
function handleImageSelect(event) {
  const file = event.target.files[0];
  if (file) {
    handleImageFile(file);
  }
}

function handleImageFile(file) {
  if (!file.type.startsWith("image/")) {
    showToast("Please upload an image file (PNG, JPG, JPEG)", "error");
    return;
  }
  selectedImageFile = file;

  const reader = new FileReader();
  reader.onload = (e) => {
    document.getElementById("imagePreview").src = e.target.result;
    document.getElementById("previewContainer").classList.remove("hidden");
    document.getElementById("dropzoneDefault").classList.add("hidden");
  };
  reader.readAsDataURL(file);
}

function removeImage(event) {
  if (event) event.stopPropagation();
  selectedImageFile = null;
  document.getElementById("imageInput").value = "";
  document.getElementById("imagePreview").src = "";
  document.getElementById("previewContainer").classList.add("hidden");
  document.getElementById("dropzoneDefault").classList.remove("hidden");
}

// ----------------- QUICK SAMPLE LOADER ----------------- //
async function loadSample(key) {
  const sample = SAMPLES[key];
  if (!sample) return;

  setMode(sample.mode);
  const textarea = document.getElementById("newsTextInput");
  textarea.value = sample.text;
  document.getElementById("charCount").innerText = `${sample.text.length} characters`;

  if (sample.image) {
    const imgPreview = document.getElementById("imagePreview");
    imgPreview.onerror = () => {
      if (sample.fallback) {
        imgPreview.src = sample.fallback;
      }
    };
    imgPreview.src = sample.image;
    document.getElementById("previewContainer").classList.remove("hidden");
    document.getElementById("dropzoneDefault").classList.add("hidden");
    selectedImageFile = await urlToFile(sample.image, `${key}_sample.png`);
    showToast(`Loaded ${key.toUpperCase()} news & image into Detector!`, "success");
  } else {
    removeImage();
    showToast(`Loaded ${key.toUpperCase()} text-only test case`, "success");
  }
}

// ----------------- PREDICTION PIPELINE ----------------- //
async function runPrediction() {
  const textInput = document.getElementById("newsTextInput").value.trim();
  if (!textInput) {
    showToast("Please enter news text to analyze.", "error");
    document.getElementById("newsTextInput").focus();
    return;
  }

  // Set Loading UI State
  const btn = document.getElementById("analyzeBtn");
  const btnIcon = document.getElementById("btnIcon");
  const btnText = document.getElementById("btnText");
  const liveStatus = document.getElementById("liveStatus");

  btn.disabled = true;
  btnIcon.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i>`;
  btnText.innerText = "Extracting Features & Fusing Modalities...";
  liveStatus.innerHTML = `<i class="fa-solid fa-gear fa-spin"></i> Processing RoBERTa + ResNet50...`;

  const formData = new FormData();
  formData.append("news_text", textInput);
  formData.append("detection_mode", currentMode);

  if (currentMode === "multimodal" && selectedImageFile) {
    formData.append("image_file", selectedImageFile);
  }

  try {
    const headers = {};
    if (authToken) {
      headers["Authorization"] = `Bearer ${authToken}`;
    }

    const response = await fetch("/api/predict", {
      method: "POST",
      headers: headers,
      body: formData
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Prediction request failed.");
    }

    // Render result matching Report Page 45 GUI
    displayPredictionResult(data.result, data.image_url);
    showToast("News analysis completed!", "success");
    loadHistory(); // Refresh history table
  } catch (err) {
    showToast(`Error: ${err.message}`, "error");
  } finally {
    btn.disabled = false;
    btnIcon.innerHTML = `<i class="fa-solid fa-wand-magic-sparkles"></i>`;
    btnText.innerText = "Analyze News Authenticity";
    liveStatus.innerHTML = `<i class="fa-solid fa-circle"></i> Ready`;
  }
}

function displayPredictionResult(result, uploadedImageUrl) {
  document.getElementById("resultPlaceholder").classList.add("hidden");
  const resContent = document.getElementById("resultContent");
  resContent.classList.remove("hidden");

  const verdictBanner = document.getElementById("verdictBanner");
  const verdictIcon = document.getElementById("verdictIcon");
  const verdictLabel = document.getElementById("verdictLabel");
  const verdictTagline = document.getElementById("verdictTagline");

  // Status & Verdict styling
  if (result.is_real) {
    verdictBanner.className = "verdict-banner real-news";
    verdictIcon.className = "fa-solid fa-check";
    verdictLabel.innerText = "REAL NEWS";
    verdictTagline.innerText = "The system predicts that this news item is REAL";
  } else {
    verdictBanner.className = "verdict-banner fake-news";
    verdictIcon.className = "fa-solid fa-triangle-exclamation";
    verdictLabel.innerText = "FAKE NEWS";
    verdictTagline.innerText = "The system predicts that this news item is FAKE / MISLEADING";
  }

  // Confidence Score & Bar
  document.getElementById("confidenceValue").innerText = `${result.confidence_score}%`;
  document.getElementById("confidenceBar").style.width = `${result.confidence_score}%`;

  // Architecture Pipeline Details
  document.getElementById("resDetectionMode").innerText = result.detection_mode;
  document.getElementById("resTextModel").innerText = result.text_model;
  document.getElementById("resImageModel").innerText = result.image_model;
  document.getElementById("resClassifier").innerText = result.classifier;

  // Image preview in Result panel
  const imgWrapper = document.getElementById("resImageWrapper");
  const resThumbnail = document.getElementById("resThumbnail");
  if (uploadedImageUrl) {
    resThumbnail.src = uploadedImageUrl;
    imgWrapper.classList.remove("hidden");
  } else if (selectedImageFile && document.getElementById("imagePreview").src) {
    resThumbnail.src = document.getElementById("imagePreview").src;
    imgWrapper.classList.remove("hidden");
  } else {
    imgWrapper.classList.add("hidden");
  }

  // Diagnostic Insights list
  const reasonsList = document.getElementById("reasonsList");
  reasonsList.innerHTML = "";
  if (result.analysis_reasons && result.analysis_reasons.length > 0) {
    result.analysis_reasons.forEach(r => {
      const li = document.createElement("li");
      li.innerText = r;
      reasonsList.appendChild(li);
    });
  } else {
    reasonsList.innerHTML = "<li>Feature extraction verified context successfully.</li>";
  }

  // Smooth scroll to result on mobile
  if (window.innerWidth < 960) {
    document.getElementById("resultCard").scrollIntoView({ behavior: "smooth" });
  }
}

function resetForm() {
  document.getElementById("newsTextInput").value = "";
  document.getElementById("charCount").innerText = "0 characters";
  removeImage();
  document.getElementById("resultContent").classList.add("hidden");
  document.getElementById("resultPlaceholder").classList.remove("hidden");
}

function shareResult() {
  const text = document.getElementById("newsTextInput").value.slice(0, 100);
  const verdict = document.getElementById("verdictLabel").innerText;
  const score = document.getElementById("confidenceValue").innerText;
  const shareText = `[Fake News Verification Report]\nClaim: "${text}..."\nVerdict: ${verdict} (${score} confidence)\nVerified via Multimodal RoBERTa + ResNet-50 System.`;
  navigator.clipboard.writeText(shareText);
  showToast("Verification report copied to clipboard!", "success");
}

// ----------------- INDIA LIVE NEWS FEED ----------------- //
async function fetchIndiaNews() {
  const container = document.getElementById("indiaNewsGrid");
  container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 2rem; color: #64748b;">
    <i class="fa-solid fa-spinner fa-spin fa-2x"></i><br><br>Loading Recent Indian News Feed...
  </div>`;

  try {
    const res = await fetch("/api/news/india");
    const data = await res.json();
    renderIndiaNews(data.articles || []);
  } catch (err) {
    container.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: #ef4444;">Failed to load live Indian news.</div>`;
  }
}

function renderIndiaNews(articles) {
  const container = document.getElementById("indiaNewsGrid");
  container.innerHTML = "";

  articles.forEach(art => {
    const card = document.createElement("div");
    card.className = "news-card";

    card.innerHTML = `
      <div class="news-img-box">
        <img src="${art.image_url}" alt="${art.title}" loading="lazy" />
        <span class="news-cat-pill">${art.category}</span>
      </div>
      <div class="news-content">
        <div class="news-source-row">
          <span><i class="fa-solid fa-tower-broadcast"></i> ${art.source}</span>
          <span>${art.date}</span>
        </div>
        <h3 class="news-heading">${art.title}</h3>
        <p class="news-summary">${art.summary}</p>
        <button class="btn btn-outline news-btn-verify" onclick="verifyIndianArticle('${encodeURIComponent(JSON.stringify(art))}')">
          <i class="fa-solid fa-magnifying-glass-chart"></i> Verify This in Detector
        </button>
      </div>
    `;
    container.appendChild(card);
  });
}

async function verifyIndianArticle(encodedArticle) {
  const article = JSON.parse(decodeURIComponent(encodedArticle));
  
  // Set Text & Mode
  setMode("multimodal");
  const textarea = document.getElementById("newsTextInput");
  textarea.value = article.text;
  document.getElementById("charCount").innerText = `${article.text.length} characters`;

  // Set image preview and convert to File
  if (article.image_url) {
    document.getElementById("imagePreview").src = article.image_url;
    document.getElementById("previewContainer").classList.remove("hidden");
    document.getElementById("dropzoneDefault").classList.add("hidden");
    selectedImageFile = await urlToFile(article.image_url, `${article.id}.jpg`);
  } else {
    removeImage();
  }

  // Scroll to Detector
  document.getElementById("detector-section").scrollIntoView({ behavior: "smooth" });
  showToast(`Loaded "${article.title.slice(0, 30)}..." with image. Running analysis...`, "success");

  // Trigger analysis
  setTimeout(() => {
    runPrediction();
  }, 450);
}

// ----------------- PREDICTION HISTORY ----------------- //
async function loadHistory() {
  const tableBody = document.getElementById("historyTableBody");
  try {
    const headers = {};
    if (authToken) {
      headers["Authorization"] = `Bearer ${authToken}`;
    }
    const res = await fetch("/api/history", { headers });
    const data = await res.json();

    tableBody.innerHTML = "";
    if (!data.history || data.history.length === 0) {
      tableBody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: #94a3b8; padding: 2rem;">No saved predictions in database yet. Submit news above to record analysis history.</td></tr>`;
      return;
    }

    data.history.forEach(item => {
      const isReal = item.predicted_label.includes("REAL");
      const badgeClass = isReal ? "real" : "fake";
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td style="font-family: var(--font-mono); color: #64748b;">#${item.prediction_id}</td>
        <td>
          <div style="font-weight: 600; max-width: 320px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
            ${item.title}
          </div>
          <small style="color: #94a3b8;">${item.text_model} + ${item.image_model}</small>
        </td>
        <td><span style="font-size: 0.78rem; font-weight: 600; color: #475569;">${item.model_type}</span></td>
        <td><span class="badge-tag ${badgeClass}">${item.predicted_label}</span></td>
        <td style="font-weight: 700; font-family: var(--font-mono);">${item.confidence_score}%</td>
        <td style="color: #64748b; font-size: 0.78rem;">${item.date}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="deleteHistory(${item.prediction_id})" title="Delete"><i class="fa-solid fa-trash-can"></i></button>
        </td>
      `;
      tableBody.appendChild(tr);
    });
  } catch (err) {
    console.error("Failed to load history:", err);
  }
}

async function deleteHistory(id) {
  if (!confirm("Are you sure you want to remove this record from the database?")) return;
  try {
    const headers = {};
    if (authToken) headers["Authorization"] = `Bearer ${authToken}`;
    const res = await fetch(`/api/history/${id}`, { method: "DELETE", headers });
    if (res.ok) {
      showToast("Prediction record deleted from database.", "success");
      loadHistory();
    }
  } catch (e) {
    showToast("Failed to delete record.", "error");
  }
}

// ----------------- AUTHENTICATION MODAL & LOGIC ----------------- //
let authMode = "login"; // 'login' or 'register'

function openAuthModal(mode = "login") {
  authMode = mode;
  document.getElementById("authModal").classList.remove("hidden");
  switchAuthTab(mode);
}

function closeAuthModal() {
  document.getElementById("authModal").classList.add("hidden");
  document.getElementById("authErrorAlert").classList.add("hidden");
}

function switchAuthTab(mode) {
  authMode = mode;
  const tabLogin = document.getElementById("tabLogin");
  const tabRegister = document.getElementById("tabRegister");
  const nameGroup = document.getElementById("authNameGroup");
  const title = document.getElementById("authModalTitle");
  const subtitle = document.getElementById("authModalSubtitle");
  const submitBtn = document.getElementById("authSubmitBtn");
  const errAlert = document.getElementById("authErrorAlert");

  errAlert.classList.add("hidden");

  if (mode === "login") {
    tabLogin.classList.add("active");
    tabRegister.classList.remove("active");
    nameGroup.classList.add("hidden");
    title.innerText = "Sign In to Your Account";
    subtitle.innerText = "Connect to database to record predictions and access your verification logs.";
    submitBtn.innerText = "Sign In";
  } else {
    tabRegister.classList.add("active");
    tabLogin.classList.remove("active");
    nameGroup.classList.remove("hidden");
    title.innerText = "Create New Account";
    subtitle.innerText = "Register your profile in the project database to start verifying multimedia news.";
    submitBtn.innerText = "Register Account";
  }
}

async function handleAuthSubmit(event) {
  event.preventDefault();
  const email = document.getElementById("authEmail").value.trim();
  const password = document.getElementById("authPassword").value;
  const name = document.getElementById("authName").value.trim();
  const errAlert = document.getElementById("authErrorAlert");

  errAlert.classList.add("hidden");

  const endpoint = authMode === "login" ? "/api/auth/login" : "/api/auth/register";
  const payload = authMode === "login" ? { email, password } : { email, password, name };

  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || "Authentication error");
    }

    authToken = data.token;
    localStorage.setItem("fakenews_auth_token", authToken);
    currentUser = data.user;
    updateUserNav();
    closeAuthModal();
    showToast(`Welcome back, ${currentUser.name}!`, "success");
    loadHistory();
  } catch (err) {
    errAlert.innerText = err.message;
    errAlert.classList.remove("hidden");
  }
}

function continueAsGuest() {
  closeAuthModal();
  showToast("Continuing in Guest Mode. Predictions will run without saving user profile.", "success");
}

async function checkAuthSession() {
  if (!authToken) {
    updateUserNav();
    return;
  }
  try {
    const res = await fetch("/api/auth/me", {
      headers: { "Authorization": `Bearer ${authToken}` }
    });
    if (res.ok) {
      currentUser = await res.json();
      updateUserNav();
    } else {
      logout();
    }
  } catch (e) {
    updateUserNav();
  }
}

function updateUserNav() {
  const container = document.getElementById("navUserArea");
  if (currentUser) {
    container.innerHTML = `
      <div class="user-badge">
        <i class="fa-solid fa-circle-user"></i>
        <span>${currentUser.name}</span>
      </div>
      <button class="btn btn-outline btn-sm" onclick="logout()"><i class="fa-solid fa-right-from-bracket"></i> Sign Out</button>
    `;
  } else {
    container.innerHTML = `
      <button class="btn btn-outline" onclick="openAuthModal('login')">
        <i class="fa-solid fa-user-lock"></i> Sign In / Register
      </button>
    `;
  }
}

function logout() {
  authToken = null;
  currentUser = null;
  localStorage.removeItem("fakenews_auth_token");
  updateUserNav();
  showToast("Logged out successfully.", "success");
  loadHistory();
}

// ----------------- TOAST UTILITY ----------------- //
function showToast(message, type = "success") {
  const container = document.getElementById("toastContainer");
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  const icon = type === "success" ? "fa-circle-check" : "fa-circle-exclamation";
  toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    setTimeout(() => toast.remove(), 250);
  }, 3500);
}
