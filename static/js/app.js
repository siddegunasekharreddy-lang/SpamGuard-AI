const messageInput = document.getElementById("messageInput");
const analyzeButton = document.getElementById("analyzeButton");
const resultCard = document.getElementById("resultCard");
const errorMessage = document.getElementById("errorMessage");

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.classList.remove("hidden");
}
function hideError() {
  errorMessage.textContent = "";
  errorMessage.classList.add("hidden");
}
function updateCounter() {
  const counter = document.getElementById("charCount");
  if (counter && messageInput) counter.textContent = `${messageInput.value.length.toLocaleString()} / 2,000`;
}
if (messageInput) messageInput.addEventListener("input", updateCounter);

document.querySelectorAll("[data-sample]").forEach(button => {
  button.addEventListener("click", () => {
    messageInput.value = button.dataset.sample;
    updateCounter();
    hideError();
    messageInput.focus();
  });
});

const clearInput = document.getElementById("clearInput");
if (clearInput) clearInput.addEventListener("click", () => {
  messageInput.value = "";
  updateCounter();
  hideError();
  resultCard.classList.add("hidden");
  messageInput.focus();
});

if (analyzeButton) analyzeButton.addEventListener("click", async () => {
  const message = messageInput.value.trim();
  hideError();
  resultCard.classList.add("hidden");
  if (!message) {
    showError("Please enter a message before analyzing.");
    messageInput.focus();
    return;
  }
  analyzeButton.disabled = true;
  analyzeButton.querySelector("span:nth-child(2)").textContent = "Analyzing message…";
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The analysis could not be completed.");
    const spam = data.prediction === "spam";
    resultCard.classList.toggle("spam", spam);
    document.getElementById("resultSymbol").textContent = spam ? "!" : "✓";
    document.getElementById("resultTitle").textContent = spam ? "Spam detected" : "Likely safe (Ham)";
    document.getElementById("resultTag").textContent = spam ? "SPAM" : "HAM";
    document.getElementById("resultDescription").textContent = spam
      ? "The model found patterns commonly associated with spam. Avoid clicking links or sharing personal information unless you independently verify the sender."
      : "The model classified this message as ham. This does not guarantee that the sender, content, or links are safe.";
    document.getElementById("confidenceValue").textContent = `${data.confidence.toFixed(1)}%`;
    document.getElementById("confidenceBar").style.width = `${Math.min(100, Math.max(0, data.confidence))}%`;
    resultCard.classList.remove("hidden");
    await refreshDashboard();
  } catch (error) {
    showError(error.message);
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.querySelector("span:nth-child(2)").textContent = "Analyze message";
  }
});

async function refreshDashboard() {
  try {
    const [statusResponse, historyResponse] = await Promise.all([fetch("/api/status"), fetch("/api/history")]);
    const stats = await statusResponse.json();
    const rows = await historyResponse.json();
    document.getElementById("totalScans").textContent = stats.total;
    document.getElementById("spamCount").textContent = stats.spam;
    document.getElementById("hamCount").textContent = stats.ham;
    document.getElementById("spamBar").style.width = `${stats.total ? (stats.spam / stats.total * 100) : 0}%`;
    const body = document.getElementById("historyBody");
    body.innerHTML = "";
    if (!rows.length) {
      body.innerHTML = '<tr class="empty-row"><td colspan="4"><span class="empty-icon">⌁</span><strong>No scans yet</strong><small>Your analyzed messages will appear here.</small></td></tr>';
      return;
    }
    rows.slice(0, 8).forEach(row => {
      const tr = document.createElement("tr");
      const message = document.createElement("td");
      message.className = "message-cell";
      message.textContent = row.message;
      message.title = row.message;
      const classification = document.createElement("td");
      const tag = document.createElement("span");
      tag.className = `classification ${row.prediction}`;
      tag.textContent = row.prediction.toUpperCase();
      classification.appendChild(tag);
      const confidence = document.createElement("td");
      confidence.textContent = `${Number(row.confidence).toFixed(1)}%`;
      const time = document.createElement("td");
      time.className = "time-cell";
      time.textContent = row.created_at;
      [message, classification, confidence, time].forEach(cell => tr.appendChild(cell));
      body.appendChild(tr);
    });
  } catch (error) {
    console.error("Could not refresh dashboard:", error);
  }
}

const clearHistory = document.getElementById("clearHistory");
if (clearHistory) clearHistory.addEventListener("click", async () => {
  if (!confirm("Clear all saved scan history? This cannot be undone.")) return;
  try {
    const response = await fetch("/api/history/clear", {method: "POST"});
    if (!response.ok) throw new Error("Could not clear scan history.");
    await refreshDashboard();
  } catch (error) {
    alert(error.message);
  }
});
