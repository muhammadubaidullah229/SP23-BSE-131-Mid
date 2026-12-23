document.addEventListener('DOMContentLoaded', () => {
  if (!EduCore.requireAuth()) return;

  const grid = document.getElementById('studentsGrid');
  const searchInput = document.getElementById('studentSearchInput');
  const deptSelect = document.getElementById('deptFilterSelect');
  const modal = document.getElementById('addStudentModal');
  const openBtn = document.getElementById('openAddStudentModalBtn');
  const closeBtn = document.getElementById('closeAddModalBtn');
  const cancelBtn = document.getElementById('cancelAddModalBtn');
  const form = document.getElementById('enrollStudentForm');

  let allStudents = [];

  function openModal() {
    modal.classList.add('active');
    document.getElementById('inputStudentName')?.focus();
  }

  function closeModal() {
    modal.classList.remove('active');
  }

  openBtn?.addEventListener('click', openModal);
  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);
  modal?.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });

  function renderStudents() {
    const query = (searchInput.value || '').toLowerCase().trim();
    const dept = (deptSelect.value || '').toLowerCase();

    const filtered = allStudents.filter(s => {
      const matchesSearch = !query
        || s.full_name.toLowerCase().includes(query)
        || s.reg_number.toLowerCase().includes(query)
        || s.email.toLowerCase().includes(query);
      const matchesDept = !dept || s.department.toLowerCase() === dept;
      return matchesSearch && matchesDept;
    });

    if (filtered.length === 0) {
      grid.innerHTML = '<div class="no-records-card"><p>No matching student records found.</p></div>';
      return;
    }

    grid.innerHTML = filtered.map(s => {
      const statusClass = s.status.toLowerCase().replace(/\s+/g, '-');
      return `
        <div class="student-card" data-department="${EduCore.escapeHtml(s.department)}" data-id="${s.id}">
          <div class="student-card-header">
            <div class="student-identity">
              <div class="student-avatar-lg">${EduCore.escapeHtml((s.full_name || 'S')[0].toUpperCase())}</div>
              <div>
                <h3 class="student-full-name">${EduCore.escapeHtml(s.full_name)}</h3>
                <span class="student-reg-num">${EduCore.escapeHtml(s.reg_number)}</span>
              </div>
            </div>
            <span class="status-badge ${statusClass}">${EduCore.escapeHtml(s.status)}</span>
          </div>

          <div class="student-card-body">
            <div class="info-row">
              <span class="info-label">Department</span>
              <span class="info-val">${EduCore.escapeHtml(s.department)}</span>
            </div>
            <div class="info-row">
              <span class="info-label">Semester</span>
              <span class="info-val">${EduCore.escapeHtml(s.semester)} Semester</span>
            </div>
            <div class="info-row">
              <span class="info-label">Academic Email</span>
              <span class="info-val email-val">${EduCore.escapeHtml(s.email)}</span>
            </div>
          </div>

          <div class="student-card-footer">
            <div class="cgpa-display">
              <span class="cgpa-label">CGPA</span>
              <span class="cgpa-badge">${Number(s.cgpa).toFixed(2)}</span>
            </div>
            <button type="button" class="btn-icon-delete" data-delete-id="${s.id}" data-reg="${EduCore.escapeHtml(s.reg_number)}" title="Remove Record">🗑️</button>
          </div>
        </div>
      `;
    }).join('');

    grid.querySelectorAll('[data-delete-id]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const id = btn.getAttribute('data-delete-id');
        const reg = btn.getAttribute('data-reg');
        if (!confirm(`Remove student record for ${reg}?`)) return;
        const { ok, data } = await EduCore.apiFetch(`/api/students/${id}`, { method: 'DELETE' });
        if (ok && data.success) {
          EduCore.showAlert(data.message, 'info');
          await loadStudents();
        } else {
          EduCore.showAlert(data.message || 'Could not delete student.', 'danger');
        }
      });
    });
  }

  async function loadStudents() {
    const { ok, data } = await EduCore.apiFetch('/api/students');
    if (!ok || !data.success) {
      EduCore.showAlert(data.message || 'Failed to load students.', 'danger');
      return;
    }

    allStudents = data.students || [];
    const currentDept = deptSelect.value;
    deptSelect.innerHTML = '<option value="">All Departments</option>' +
      (data.departments || []).map(d => `<option value="${EduCore.escapeHtml(d)}">${EduCore.escapeHtml(d)}</option>`).join('');
    deptSelect.value = currentDept;

    renderStudents();
  }

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const submitBtn = document.getElementById('btnSubmitStudent');
    submitBtn.disabled = true;

    const payload = {
      full_name: document.getElementById('inputStudentName').value.trim(),
      reg_number: document.getElementById('inputStudentReg').value.trim(),
      email: document.getElementById('inputStudentEmail').value.trim(),
      department: document.getElementById('inputStudentDept').value,
      semester: document.getElementById('inputStudentSemester').value,
      cgpa: parseFloat(document.getElementById('inputStudentCGPA').value || '3.5'),
      status: document.getElementById('inputStudentStatus').value
    };

    try {
      const { ok, data } = await EduCore.apiFetch('/api/students', {
        method: 'POST',
        body: JSON.stringify(payload)
      });

      if (ok && data.success) {
        EduCore.showAlert(data.message, 'success');
        form.reset();
        closeModal();
        await loadStudents();
      } else {
        EduCore.showAlert(data.message || 'Failed to enroll student.', 'warning');
      }
    } finally {
      submitBtn.disabled = false;
    }
  });

  searchInput?.addEventListener('input', renderStudents);
  deptSelect?.addEventListener('change', renderStudents);

  loadStudents();
});
