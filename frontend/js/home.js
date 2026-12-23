document.addEventListener('DOMContentLoaded', async () => {
  const user = EduCore.getUser();
  const ctaGroup = document.getElementById('heroCtaGroup');

  if (user && ctaGroup) {
    ctaGroup.innerHTML = `
      <a href="dashboard.html" class="btn btn-primary" id="hero-dashboard-btn">Go to Academic Dashboard &rarr;</a>
      <a href="students.html" class="btn btn-outline" id="hero-students-btn">Browse Student Directory</a>
    `;
  }

  // Load live statistics from Backend API -> PostgreSQL
  try {
    const { ok, data } = await EduCore.apiFetch('/api/public/stats', { skipAuthRedirect: true });
    if (ok && data.success) {
      document.getElementById('home-total-students').textContent = `${data.total_students}+`;
      document.getElementById('home-active-students').textContent = data.active_students;
      document.getElementById('home-total-courses').textContent = data.total_courses;
    }
  } catch {
    document.getElementById('home-total-students').textContent = '--';
  }

  // Verify live 3-tier connectivity via /api/health
  const pillBackend = document.getElementById('pill-backend');
  const pillDatabase = document.getElementById('pill-database');
  const statusEl = document.getElementById('home-system-status');
  const statusText = document.getElementById('tierStatusText');

  try {
    const { ok, data } = await EduCore.apiFetch('/api/health', { skipAuthRedirect: true });
    if (ok && data.status === 'healthy') {
      pillBackend.textContent = 'Backend API: Healthy';
      pillBackend.classList.add('healthy');
      pillDatabase.textContent = 'Database: Healthy';
      pillDatabase.classList.add('healthy');
      statusEl.textContent = 'Online';
      statusText.textContent = 'All 3 tiers connected: Nginx Frontend -> Flask Backend API -> PostgreSQL Database.';
    } else {
      pillBackend.textContent = 'Backend API: Degraded';
      pillDatabase.textContent = `Database: ${data.database || 'Error'}`;
      statusEl.textContent = 'Degraded';
      statusText.textContent = 'Backend responded but database connection is degraded.';
    }
  } catch {
    pillBackend.textContent = 'Backend API: Offline';
    pillDatabase.textContent = 'Database: Unreachable';
    statusEl.textContent = 'Offline';
    statusText.textContent = 'Could not reach Backend API service.';
  }
});
