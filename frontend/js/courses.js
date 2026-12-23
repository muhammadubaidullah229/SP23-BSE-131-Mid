document.addEventListener('DOMContentLoaded', () => {
  if (!EduCore.requireAuth()) return;

  const grid = document.getElementById('coursesGrid');
  const modal = document.getElementById('addCourseModal');
  const openBtn = document.getElementById('openAddCourseModalBtn');
  const closeBtn = document.getElementById('closeCourseModalBtn');
  const cancelBtn = document.getElementById('cancelCourseModalBtn');
  const form = document.getElementById('addCourseForm');

  openBtn?.addEventListener('click', () => modal.classList.add('active'));
  closeBtn?.addEventListener('click', () => modal.classList.remove('active'));
  cancelBtn?.addEventListener('click', () => modal.classList.remove('active'));
  modal?.addEventListener('click', (e) => {
    if (e.target === modal) modal.classList.remove('active');
  });

  async function loadCourses() {
    const { ok, data } = await EduCore.apiFetch('/api/courses');
    if (!ok || !data.success) {
      EduCore.showAlert(data.message || 'Failed to load courses.', 'danger');
      return;
    }

    const courses = data.courses || [];
    if (courses.length === 0) {
      grid.innerHTML = '<div style="grid-column:1/-1;text-align:center;padding:3rem;background:var(--bg-card);border-radius:var(--radius-lg);">No courses listed currently.</div>';
      return;
    }

    grid.innerHTML = courses.map(c => `
      <div class="course-card">
        <div class="course-card-top">
          <span class="course-code-badge">${EduCore.escapeHtml(c.code)}</span>
          <span class="credit-badge">${c.credit_hours} Credit Hours</span>
        </div>
        <h3 class="course-title">${EduCore.escapeHtml(c.title)}</h3>
        <p class="course-instructor">Instructor: <strong>${EduCore.escapeHtml(c.instructor)}</strong></p>
        <div class="course-card-bottom">
          <span class="dept-tag">${EduCore.escapeHtml(c.department)}</span>
          <span class="enrollment-status">Open for Registration</span>
        </div>
      </div>
    `).join('');
  }

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = document.getElementById('btnSubmitCourse');
    btn.disabled = true;

    const payload = {
      code: document.getElementById('inputCourseCode').value.trim(),
      credit_hours: parseInt(document.getElementById('inputCreditHours').value, 10),
      title: document.getElementById('inputCourseTitle').value.trim(),
      instructor: document.getElementById('inputCourseInstructor').value.trim(),
      department: document.getElementById('inputCourseDept').value
    };

    try {
      const { ok, data } = await EduCore.apiFetch('/api/courses', {
        method: 'POST',
        body: JSON.stringify(payload)
      });

      if (ok && data.success) {
        EduCore.showAlert(data.message, 'success');
        form.reset();
        modal.classList.remove('active');
        await loadCourses();
      } else {
        EduCore.showAlert(data.message || 'Could not add course.', 'warning');
      }
    } finally {
      btn.disabled = false;
    }
  });

  loadCourses();
});
