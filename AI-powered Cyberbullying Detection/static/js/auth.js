/**
 * auth.js - Handles login and registration form submissions
 * Stores JWT token in localStorage and redirects to dashboard on success.
 */

const API_BASE = '';  // Same origin

// ── Utility: toggle password visibility ──────────────────────
function togglePwd(inputId, btn) {
  const input = document.getElementById(inputId);
  if (!input) return;
  if (input.type === 'password') {
    input.type = 'text';
    btn.textContent = '🔒';
  } else {
    input.type = 'password';
    btn.textContent = '👁️';
  }
}

// ── Utility: show an alert element ───────────────────────────
function showAlert(alertId, msgId, message) {
  const box = document.getElementById(alertId);
  const msg = msgId ? document.getElementById(msgId) : null;
  if (box) {
    box.classList.add('show');
    if (msg) msg.textContent = message || '';
  }
}
function hideAlert(alertId) {
  const box = document.getElementById(alertId);
  if (box) box.classList.remove('show');
}

// ── Utility: set button loading state ────────────────────────
function setLoading(btn, loading) {
  if (!btn) return;
  if (loading) {
    btn.classList.add('loading');
    btn.disabled = true;
  } else {
    btn.classList.remove('loading');
    btn.disabled = false;
  }
}

// ══ LOGIN FORM ════════════════════════════════════════════════
const loginForm = document.getElementById('login-form');
if (loginForm) {

  // Redirect if already logged in
  if (localStorage.getItem('cyberguard_token')) {
    window.location.href = '/dashboard';
  }

  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAlert('login-alert');

    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const btn      = document.getElementById('login-btn');

    if (!username || !password) {
      showAlert('login-alert', 'login-alert-msg', 'Please fill in all fields.');
      return;
    }

    setLoading(btn, true);

    try {
      const res = await fetch(`${API_BASE}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await res.json();

      if (res.ok) {
        // Store token and user info
        localStorage.setItem('cyberguard_token',    data.token);
        localStorage.setItem('cyberguard_username', data.username);
        localStorage.setItem('cyberguard_user_id',  data.user_id);
        localStorage.setItem('cyberguard_is_admin', data.is_admin ? '1' : '0');

        document.getElementById('login-success').classList.add('show');
        setTimeout(() => { window.location.href = '/dashboard'; }, 800);
      } else {
        showAlert('login-alert', 'login-alert-msg', data.error || 'Login failed. Please try again.');
        setLoading(btn, false);
      }
    } catch (err) {
      showAlert('login-alert', 'login-alert-msg', 'Network error. Is the server running?');
      setLoading(btn, false);
    }
  });
}

// ══ REGISTER FORM ════════════════════════════════════════════
const registerForm = document.getElementById('register-form');
if (registerForm) {

  // Redirect if already logged in
  if (localStorage.getItem('cyberguard_token')) {
    window.location.href = '/dashboard';
  }

  registerForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    hideAlert('reg-alert');

    const username = document.getElementById('reg-username').value.trim();
    const email    = document.getElementById('reg-email').value.trim();
    const password = document.getElementById('reg-password').value;
    const confirm  = document.getElementById('reg-confirm').value;
    const btn      = document.getElementById('register-btn');

    // ── Client-side validation ──────────────────────────────
    if (!username || !email || !password || !confirm) {
      showAlert('reg-alert', 'reg-alert-msg', 'All fields are required.');
      return;
    }
    if (username.length < 3) {
      showAlert('reg-alert', 'reg-alert-msg', 'Username must be at least 3 characters.');
      return;
    }
    if (!/^[a-zA-Z0-9_]+$/.test(username)) {
      showAlert('reg-alert', 'reg-alert-msg', 'Username can only contain letters, numbers, and underscores.');
      return;
    }
    if (!/^\S+@\S+\.\S+$/.test(email)) {
      showAlert('reg-alert', 'reg-alert-msg', 'Please enter a valid email address.');
      return;
    }
    if (password.length < 6) {
      showAlert('reg-alert', 'reg-alert-msg', 'Password must be at least 6 characters.');
      return;
    }
    if (password !== confirm) {
      showAlert('reg-alert', 'reg-alert-msg', 'Passwords do not match. Please check and try again.');
      return;
    }

    setLoading(btn, true);

    try {
      const res = await fetch(`${API_BASE}/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password })
      });

      const data = await res.json();

      if (res.ok) {
        localStorage.setItem('cyberguard_token',    data.token);
        localStorage.setItem('cyberguard_username', data.username);
        localStorage.setItem('cyberguard_user_id',  data.user_id);
        localStorage.setItem('cyberguard_is_admin', '0');

        document.getElementById('reg-success').classList.add('show');
        setTimeout(() => { window.location.href = '/dashboard'; }, 900);
      } else {
        showAlert('reg-alert', 'reg-alert-msg', data.error || 'Registration failed. Please try again.');
        setLoading(btn, false);
      }
    } catch (err) {
      showAlert('reg-alert', 'reg-alert-msg', 'Network error. Is the server running?');
      setLoading(btn, false);
    }
  });
}
