/**
 * dashboard.js - Dashboard logic
 * Handles: auth guard, analyze text, display results, history table,
 * analytics display, admin panel, sidebar navigation, logout.
 */

const API_BASE    = '';
const TOKEN_KEY   = 'cyberguard_token';
const USER_KEY    = 'cyberguard_username';
const ADMIN_KEY   = 'cyberguard_is_admin';

// ── Auth Guard: redirect to login if no token ─────────────────
const token = localStorage.getItem(TOKEN_KEY);
if (!token) {
  window.location.href = '/login';
}

// ── Populate username ─────────────────────────────────────────
const username = localStorage.getItem(USER_KEY) || 'User';
const isAdmin  = localStorage.getItem(ADMIN_KEY) === '1';
document.getElementById('topbar-username').textContent = username;

// Show admin nav if applicable
if (isAdmin) {
  document.getElementById('admin-section-label').style.display = '';
  document.getElementById('admin-nav-btn').style.display = '';
}

// ── Authenticated fetch helper ────────────────────────────────
async function authFetch(url, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${localStorage.getItem(TOKEN_KEY)}`,
    ...(options.headers || {})
  };
  const res = await fetch(API_BASE + url, { ...options, headers });
  if (res.status === 401) {
    // Token expired or invalid → trigger logout
    handleLogout();
    throw new Error('Unauthorized');
  }
  return res;
}

// ── Logout ────────────────────────────────────────────────────
function handleLogout() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
  localStorage.removeItem(ADMIN_KEY);
  localStorage.removeItem('cyberguard_user_id');
  window.location.href = '/login';
}

// ── Sidebar navigation ────────────────────────────────────────
function showSection(name, clickedBtn) {
  // Hide all sections
  document.querySelectorAll('.page-section').forEach(s => s.classList.remove('active'));
  // Deactivate all sidebar buttons
  document.querySelectorAll('.sidebar-item').forEach(b => b.classList.remove('active'));

  document.getElementById(`section-${name}`).classList.add('active');
  if (clickedBtn) clickedBtn.classList.add('active');

  // Load data for section
  if (name === 'history')   loadHistory();
  if (name === 'analytics') loadAnalytics();
  if (name === 'admin')     loadAdminMessages();
}

// ── Char counter ──────────────────────────────────────────────
function updateCharCount(textarea) {
  const count = document.getElementById('char-count');
  const len   = textarea.value.length;
  count.textContent = `${len} / 5000`;
  count.classList.toggle('warn', len > 4500);
}

// ── Mode selector ─────────────────────────────────────────────
let currentMode = 'fast';

function selectMode(mode) {
  currentMode = mode;
  document.getElementById('mode-fast-label').classList.toggle('selected', mode === 'fast');
  document.getElementById('mode-accurate-label').classList.toggle('selected', mode === 'accurate');
}

// ── Clear input ───────────────────────────────────────────────
function clearInput() {
  document.getElementById('message-input').value = '';
  document.getElementById('char-count').textContent = '0 / 5000';
  document.getElementById('result-card').classList.remove('show');
}

// ══ ANALYZE TEXT ══════════════════════════════════════════════
async function analyzeText() {
  const text     = document.getElementById('message-input').value.trim();
  const btn      = document.getElementById('analyze-btn');
  const spinner  = document.getElementById('analyze-spinner');
  const btnText  = document.getElementById('analyze-btn-text');

  if (!text) {
    alert('Please enter a message to analyze.');
    return;
  }

  // Loading state
  btn.disabled   = true;
  spinner.style.display  = 'block';
  btnText.textContent = currentMode === 'accurate'
    ? '🤖 Loading BERT model…'
    : '🔍 Analyzing…';

  try {
    const res = await authFetch('/predict', {
      method: 'POST',
      body: JSON.stringify({ text, mode: currentMode })
    });

    const data = await res.json();

    if (res.ok && data.success) {
      renderResult(data);
      // Refresh quick stats
      loadAnalytics(true); // silent update
    } else {
      alert(data.error || 'Prediction failed. Please try again.');
    }
  } catch (err) {
    if (err.message !== 'Unauthorized') {
      alert('Network error. Please check your connection.');
    }
  } finally {
    btn.disabled  = false;
    spinner.style.display = 'none';
    btnText.textContent = '🔍 Analyze Text';
  }
}

// ── Render prediction result ──────────────────────────────────
function renderResult(data) {
  const card  = document.getElementById('result-card');
  const inner = document.getElementById('result-inner');

  // Label & styling
  const label      = data.label;        // "Safe" | "Offensive" | "Cyberbullying"
  const confidence = data.confidence;   // already as percentage (e.g. 87.5)
  const toxicity   = data.toxicity_score;
  const modelUsed  = data.model_used;
  const abusive    = data.abusive_words || [];

  // Reset classes
  inner.classList.remove('result-safe', 'result-offensive', 'result-cyberbullying');

  let emoji, labelClass, toxClass;
  if (label === 'Safe') {
    emoji = '✅'; labelClass = 'result-safe'; toxClass = 'safe';
  } else if (label === 'Offensive') {
    emoji = '⚠️'; labelClass = 'result-offensive'; toxClass = 'offensive';
  } else {
    emoji = '🚨'; labelClass = 'result-cyberbullying'; toxClass = 'danger';
  }

  inner.classList.add(labelClass);

  document.getElementById('result-emoji').textContent = emoji;
  document.getElementById('result-label').textContent = label;
  document.getElementById('result-model-tag').textContent =
    modelUsed === 'bert' ? 'BERT (accurate)' : 'TF-IDF (fast)';

  // Confidence bar
  document.getElementById('conf-value').textContent = `${confidence}%`;
  setTimeout(() => {
    document.getElementById('conf-bar').style.width = `${confidence}%`;
  }, 50);

  // Toxicity badge
  const toxBadge = document.getElementById('toxicity-badge');
  toxBadge.textContent = `${toxicity}%`;
  toxBadge.className   = `toxicity-badge ${toxClass}`;

  // Abusive words
  const abusiveList = document.getElementById('abusive-words-list');
  const abusiveSection = document.getElementById('abusive-section');
  abusiveList.innerHTML = '';

  if (abusive.length > 0) {
    abusiveSection.style.display = '';
    abusive.forEach(word => {
      const tag = document.createElement('span');
      tag.className   = 'abusive-word-tag';
      tag.textContent = word;
      abusiveList.appendChild(tag);
    });
  } else {
    abusiveSection.style.display = label === 'Safe' ? 'none' : '';
    if (label !== 'Safe') {
      const noWord = document.createElement('span');
      noWord.className   = 'no-abusive';
      noWord.textContent = 'No specific words detected';
      abusiveList.appendChild(noWord);
    }
  }

  card.classList.add('show');
  card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ══ HISTORY ═══════════════════════════════════════════════════
async function loadHistory() {
  const tbody = document.getElementById('history-tbody');
  tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:2rem;color:var(--text-muted)">Loading…</td></tr>';

  try {
    const res  = await authFetch('/history?limit=50');
    const data = await res.json();

    if (!res.ok) { tbody.innerHTML = `<tr><td colspan="7">${data.error || 'Failed to load.'}</td></tr>`; return; }

    if (!data.messages || data.messages.length === 0) {
      tbody.innerHTML = `
        <tr><td colspan="7">
          <div class="empty-state">
            <div class="empty-state-icon">📭</div>
            <p>No messages analyzed yet. Go to <strong>Analyze Text</strong> to get started!</p>
          </div>
        </td></tr>`;
      return;
    }

    tbody.innerHTML = '';
    data.messages.forEach((msg, idx) => {
      const row = document.createElement('tr');
      const badgeClass = msg.prediction.toLowerCase().replace(' ', '');
      row.innerHTML = `
        <td style="color:var(--text-muted)">${idx + 1}</td>
        <td><div class="table-text-cell" title="${escHtml(msg.text)}">${escHtml(msg.text)}</div></td>
        <td><span class="pred-badge ${badgeClass}">${predIcon(msg.prediction)} ${msg.prediction}</span></td>
        <td>${msg.confidence}%</td>
        <td><span class="toxicity-badge ${toxClass(msg.prediction)}">${msg.toxicity_score}%</span></td>
        <td style="color:var(--text-muted);font-size:0.75rem">${msg.model_used}</td>
        <td style="color:var(--text-muted);font-size:0.75rem;white-space:nowrap">${formatDate(msg.timestamp)}</td>
      `;
      tbody.appendChild(row);
    });
  } catch (err) {
    if (err.message !== 'Unauthorized')
      tbody.innerHTML = '<tr><td colspan="7" style="color:var(--danger)">Failed to load history.</td></tr>';
  }
}

// ══ ANALYTICS ══════════════════════════════════════════════════
async function loadAnalytics(silent = false) {
  try {
    const res  = await authFetch('/analytics');
    const data = await res.json();

    if (!res.ok) return;

    const total   = data.total   || 0;
    const safe    = data.safe    || 0;
    const offens  = data.offensive || 0;
    const cyber   = data.cyberbullying || 0;
    const repeat  = data.is_repeat_offender;

    // Quick stats (sidebar card in analyze section)
    document.getElementById('qs-total').textContent    = total;
    document.getElementById('qs-safe').textContent     = safe;
    document.getElementById('qs-offensive').textContent = offens;
    document.getElementById('qs-cyber').textContent    = cyber;

    if (!silent) {
      // Full analytics section
      document.getElementById('an-total').textContent    = total;
      document.getElementById('an-safe').textContent     = safe;
      document.getElementById('an-offensive').textContent = offens;
      document.getElementById('an-cyber').textContent    = cyber;

      // Repeat offender banner
      const banner = document.getElementById('offender-banner');
      banner.classList.toggle('show', repeat);

      // Breakdown text
      if (total > 0) {
        const pctSafe  = Math.round(safe / total * 100);
        const pctOff   = Math.round(offens / total * 100);
        const pctCyber = Math.round(cyber / total * 100);
        document.getElementById('analytics-breakdown-text').innerHTML =
          `✅ <strong>${pctSafe}%</strong> Safe &nbsp;|&nbsp; ⚠️ <strong>${pctOff}%</strong> Offensive &nbsp;|&nbsp; 🚨 <strong>${pctCyber}%</strong> Cyberbullying<br>
          <span style="font-size:0.8rem;margin-top:0.5rem;display:block">Abusive content rate: <strong style="color:var(--danger)">${data.abusive_percentage}%</strong></span>`;
      } else {
        document.getElementById('analytics-breakdown-text').textContent = 'No data yet. Analyze some messages first!';
      }
    }
  } catch (err) { /* silent fail */ }
}

// ══ ADMIN ══════════════════════════════════════════════════════
async function loadAdminMessages() {
  const tbody = document.getElementById('admin-tbody');
  tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:2rem;color:var(--text-muted)">Loading…</td></tr>';

  try {
    const res  = await authFetch('/admin/messages?limit=200');
    const data = await res.json();

    if (!res.ok) {
      tbody.innerHTML = `<tr><td colspan="7" style="color:var(--danger)">${data.error || 'Access denied.'}</td></tr>`;
      return;
    }

    if (!data.messages || data.messages.length === 0) {
      tbody.innerHTML = '<tr><td colspan="7"><div class="empty-state"><div class="empty-state-icon">📭</div><p>No messages found.</p></div></td></tr>';
      return;
    }

    tbody.innerHTML = '';
    data.messages.forEach((msg, idx) => {
      const row = document.createElement('tr');
      const badgeClass = msg.prediction.toLowerCase().replace(' ', '');
      row.innerHTML = `
        <td style="color:var(--text-muted)">${idx + 1}</td>
        <td><span class="username-badge">${escHtml(msg.username)}</span></td>
        <td><div class="table-text-cell" title="${escHtml(msg.text)}">${escHtml(msg.text)}</div></td>
        <td><span class="pred-badge ${badgeClass}">${predIcon(msg.prediction)} ${msg.prediction}</span></td>
        <td>${msg.confidence}%</td>
        <td style="font-size:0.75rem;color:var(--text-muted)">${msg.model_used}</td>
        <td style="font-size:0.75rem;color:var(--text-muted);white-space:nowrap">${formatDate(msg.timestamp)}</td>
      `;
      tbody.appendChild(row);
    });
  } catch (err) {
    if (err.message !== 'Unauthorized')
      tbody.innerHTML = '<tr><td colspan="7" style="color:var(--danger)">Failed to load admin data.</td></tr>';
  }
}

// ── Helpers ────────────────────────────────────────────────────
function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function predIcon(pred) {
  if (pred === 'Safe')           return '✅';
  if (pred === 'Offensive')      return '⚠️';
  if (pred === 'Cyberbullying')  return '🚨';
  return '❓';
}

function toxClass(pred) {
  if (pred === 'Safe')          return 'safe';
  if (pred === 'Offensive')     return 'offensive';
  return 'danger';
}

function formatDate(ts) {
  if (!ts) return '–';
  try {
    const d = new Date(ts.replace(' ', 'T') + 'Z');
    return d.toLocaleDateString() + ' ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  } catch { return ts; }
}

// ── Initial data load ──────────────────────────────────────────
loadAnalytics(true); // populate quick stats silently

// Allow pressing Enter in textarea with Ctrl/Cmd to analyze
document.addEventListener('DOMContentLoaded', () => {
  const textarea = document.getElementById('message-input');
  if (textarea) {
    textarea.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        analyzeText();
      }
    });
  }
});
