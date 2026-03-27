const WEB_SESSION_KEY = 'smart-home-web-session';

export function getWebSession() {
  const raw = localStorage.getItem(WEB_SESSION_KEY);
  if (!raw) return null;

  try {
    return JSON.parse(raw);
  } catch (error) {
    localStorage.removeItem(WEB_SESSION_KEY);
    return null;
  }
}

export function setWebSession(payload) {
  localStorage.setItem(WEB_SESSION_KEY, JSON.stringify(payload));
}

export function clearWebSession() {
  localStorage.removeItem(WEB_SESSION_KEY);
}

export function getWebToken() {
  return getWebSession()?.token || '';
}
