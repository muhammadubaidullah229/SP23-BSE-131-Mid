document.addEventListener('DOMContentLoaded', () => {
  const loginForm = document.getElementById('loginForm');
  const registerForm = document.getElementById('registerForm');

  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = document.getElementById('login-submit-btn');
      btn.disabled = true;

      const payload = {
        username_or_email: document.getElementById('username_or_email').value.trim(),
        password: document.getElementById('password').value
      };

      try {
        const { ok, data } = await EduCore.apiFetch('/api/auth/login', {
          method: 'POST',
          body: JSON.stringify(payload),
          skipAuthRedirect: true
        });

        if (ok && data.success) {
          EduCore.setSession(data.token, data.user);
          sessionStorage.setItem('educore_flash', JSON.stringify({ message: data.message, type: 'success' }));
          window.location.href = 'dashboard.html';
        } else {
          EduCore.showAlert(data.message || 'Invalid credentials.', 'danger');
        }
      } catch {
        EduCore.showAlert('Unable to connect to authentication server.', 'danger');
      } finally {
        btn.disabled = false;
      }
    });
  }

  if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = document.getElementById('register-submit-btn');

      const password = document.getElementById('password').value;
      const confirmPassword = document.getElementById('confirm_password').value;

      if (password !== confirmPassword) {
        EduCore.showAlert('Passwords do not match.', 'danger');
        return;
      }

      btn.disabled = true;
      const payload = {
        full_name: document.getElementById('full_name').value.trim(),
        reg_number: document.getElementById('reg_number').value.trim(),
        username: document.getElementById('username').value.trim(),
        role: document.getElementById('role').value,
        email: document.getElementById('email').value.trim(),
        password,
        confirm_password: confirmPassword
      };

      try {
        const { ok, data } = await EduCore.apiFetch('/api/auth/register', {
          method: 'POST',
          body: JSON.stringify(payload),
          skipAuthRedirect: true
        });

        if (ok && data.success) {
          sessionStorage.setItem('educore_flash', JSON.stringify({ message: data.message, type: 'success' }));
          window.location.href = 'login.html';
        } else {
          EduCore.showAlert(data.message || 'Registration failed.', 'warning');
        }
      } catch {
        EduCore.showAlert('Unable to connect to registration server.', 'danger');
      } finally {
        btn.disabled = false;
      }
    });
  }
});
