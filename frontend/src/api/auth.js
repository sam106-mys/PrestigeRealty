export function getToken() {
  return localStorage.getItem('token');
}

export function getUser() {
  const saved = localStorage.getItem('user');
  if (saved) {
    try {
      return JSON.parse(saved);
    } catch {
      localStorage.removeItem('user');
    }
  }
  const token = getToken();
  if (!token) return null;
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return { email: payload.sub, role: payload.role };
  } catch {
    return null;
  }
}

export function isAdmin() {
  return getUser()?.role === 'ADMIN';
}

export function saveSession(authResponse) {
  localStorage.setItem('token', authResponse.token);
  localStorage.setItem('user', JSON.stringify({
    id: authResponse.userId,
    name: authResponse.name,
    email: authResponse.email,
    role: authResponse.role
  }));
  window.dispatchEvent(new Event('auth-change'));
}

export function clearSession() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.dispatchEvent(new Event('auth-change'));
}
