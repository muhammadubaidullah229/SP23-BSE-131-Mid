// Shared API client, Auth session helper, Navbar & Footer renderer
const EduCore = (() => {
  const TOKEN_KEY = 'educore_token';
  const USER_KEY = 'educore_user';

  function getToken() {
    return localStorage.getItem(TOKEN_KEY);
  }

  function getUser() {
    try {
      const raw = localStorage.getItem(USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function setSession(token, user) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }

  function showAlert(message, type = 'info') {
    const container = document.getElementById('flashContainer');
    if (!container) return;
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `<span>${escapeHtml(message)}</span><button class="alert-close" aria-label="Close">&times;</button>`;
    alert.querySelector('.alert-close').addEventListener('click', () => alert.remove());
    container.prepend(alert);
    setTimeout(() => {
      alert.style.opacity = '0';
      setTimeout(() => alert.remove(), 350);
    }, 5500);
  }

  function escapeHtml(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  async function apiFetch(path, options = {}) {
    const headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
    const token = getToken();
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const res = await fetch(path, Object.assign({}, options, { headers }));
    let data = {};
    try {
      data = await res.json();
    } catch {
      data = { success: false, message: `Unexpected server response (${res.status}).` };
    }

    if (res.status === 401 && !options.skipAuthRedirect) {
      clearSession();
      sessionStorage.setItem('educore_flash', JSON.stringify({ message: 'Please sign in to access this page.', type: 'warning' }));
      window.location.href = 'login.html';
    }

    return { ok: res.ok, status: res.status, data };
  }

  function requireAuth() {
    if (!getToken() || !getUser()) {
      sessionStorage.setItem('educore_flash', JSON.stringify({ message: 'Please sign in to access the Student Portal.', type: 'warning' }));
      window.location.href = 'login.html';
      return false;
    }
    return true;
  }

  function renderNavbar() {
    const nav = document.getElementById('navbar');
    if (!nav) return;
    const page = document.body.dataset.page || '';
    const user = getUser();

    const authLinks = user
      ? `
        <a href="dashboard.html" class="nav-link ${page === 'dashboard' ? 'active' : ''}" id="nav-dashboard">Dashboard</a>
        <a href="students.html" class="nav-link ${page === 'students' ? 'active' : ''}" id="nav-students">Student Directory</a>
        <a href="courses.html" class="nav-link ${page === 'courses' ? 'active' : ''}" id="nav-courses">Course Catalog</a>
      `
      : '';

    const userSection = user
      ? `
        <div class="user-tag">
          <span class="user-avatar-circle">${escapeHtml((user.full_name || user.username || 'U')[0].toUpperCase())}</span>
          <div class="user-info-text">
            <span class="user-name" id="nav-username">${escapeHtml(user.full_name || user.username)}</span>
            <span class="user-role">${escapeHtml(user.role || 'Student')}</span>
          </div>
        </div>
        <button class="btn btn-outline btn-sm" id="btn-logout" type="button">Sign Out</button>
      `
      : `
        <a href="login.html" class="btn btn-outline btn-sm" id="nav-login">Sign In</a>
        <a href="register.html" class="btn btn-primary btn-sm" id="nav-register">Enroll / Register</a>
      `;

    nav.innerHTML = `
      <div class="nav-container">
        <a href="index.html" class="brand-logo" id="brand-logo">
          <svg class="brand-icon" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M22 10v6M2 10l10-5 10 5-10 5z"></path>
            <path d="M6 12v5c3 3 9 3 12 0v-5"></path>
          </svg>
          <div class="brand-text">
            <span class="brand-title">EduCore</span>
            <span class="brand-sub">Student Portal</span>
          </div>
          <span class="brand-badge">SP23-BSE-131</span>
        </a>
        <div class="nav-links">
          <a href="index.html" class="nav-link ${page === 'home' ? 'active' : ''}" id="nav-home">Home</a>
          ${authLinks}
        </div>
        <div class="nav-user">${userSection}</div>
      </div>
    `;

    const logoutBtn = document.getElementById('btn-logout');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', async () => {
        try {
          await apiFetch('/api/auth/logout', { method: 'POST', skipAuthRedirect: true });
        } catch {}
        clearSession();
        sessionStorage.setItem('educore_flash', JSON.stringify({ message: 'You have been signed out.', type: 'info' }));
        window.location.href = 'index.html';
      });
    }
  }

  function renderFooter() {
    const footer = document.getElementById('footer');
    if (!footer) return;
    footer.innerHTML = `
      <div class="footer-container">
        <div class="footer-brand">
          <strong>EduCore Student Information System</strong>
          <p>3-Tier Cloud-Native Architecture &bull; Nginx + Flask REST API + PostgreSQL</p>
        </div>
        <div class="footer-meta">
          <span class="footer-pill">Reg No: SP23-BSE-131</span>
          <span class="footer-pill">CSC418 DevOps</span>
          <span class="footer-pill">COMSATS Lahore</span>
        </div>
      </div>
    `;
  }

  function consumePendingFlash() {
    const raw = sessionStorage.getItem('educore_flash');
    if (raw) {
      sessionStorage.removeItem('educore_flash');
      try {
        const { message, type } = JSON.parse(raw);
        showAlert(message, type);
      } catch {}
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    renderNavbar();
    renderFooter();
    consumePendingFlash();
  });

  return { getToken, getUser, setSession, clearSession, showAlert, escapeHtml, apiFetch, requireAuth, renderNavbar };
})();
