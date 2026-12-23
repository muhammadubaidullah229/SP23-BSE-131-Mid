document.addEventListener('DOMContentLoaded', async () => {
  if (!EduCore.requireAuth()) return;

  const { ok, data } = await EduCore.apiFetch('/api/dashboard');
  if (!ok || !data.success) {
    EduCore.showAlert(data.message || 'Failed to load dashboard data.', 'danger');
    return;
  }

  const user = data.user;
  document.getElementById('dashboard-welcome').textContent = `Welcome back, ${user.full_name}!`;
  document.getElementById('dashboard-subtitle').textContent =
    `Role: ${user.role} • Registration: ${user.reg_number} • EduCore Academic Portal`;

  document.getElementById('stat-total-students').textContent = data.kpis.total_students;
  document.getElementById('stat-active-students').textContent = data.kpis.active_students;
  document.getElementById('stat-total-courses').textContent = data.kpis.total_courses;
  document.getElementById('stat-avg-gpa').textContent = Number(data.kpis.avg_cgpa).toFixed(2);

  // Render Honor Roll table
  const tbody = document.getElementById('honorRollBody');
  if (!data.top_students || data.top_students.length === 0) {
    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--text-muted);padding:1.5rem;">No student records found.</td></tr>';
  } else {
    tbody.innerHTML = data.top_students.map(s => `
      <tr>
        <td>
          <div class="student-cell">
            <span class="table-avatar">${EduCore.escapeHtml((s.full_name || 'S')[0].toUpperCase())}</span>
            <span class="student-name">${EduCore.escapeHtml(s.full_name)}</span>
          </div>
        </td>
        <td><code>${EduCore.escapeHtml(s.reg_number)}</code></td>
        <td>${EduCore.escapeHtml(s.department)}</td>
        <td>${EduCore.escapeHtml(s.semester)}</td>
        <td><span class="cgpa-pill">${Number(s.cgpa).toFixed(2)}</span></td>
      </tr>
    `).join('');
  }

  // Render department distribution bars
  const distContainer = document.getElementById('deptDistributionList');
  distContainer.innerHTML = (data.department_distribution || []).map(item => `
    <div class="dept-dist-item">
      <div class="dept-dist-header">
        <span class="dept-name">${EduCore.escapeHtml(item.department)}</span>
        <span class="dept-count"><strong>${item.count}</strong> students (${item.percentage}%)</span>
      </div>
      <div class="progress-bar-bg">
        <div class="progress-bar-fill" style="width: ${item.percentage}%;"></div>
      </div>
    </div>
  `).join('');
});
