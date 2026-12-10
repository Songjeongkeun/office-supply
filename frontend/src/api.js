// 서버 API 호출. 최종 권한 검증은 항상 서버가 수행한다.
export const MSG_ACCESS = '접근 권한을 확인해 주세요.';
export const MSG_VALIDATION = '품목명과 수량을 확인해 주세요.';
export const MSG_STATE = '현재 상태에서는 처리할 수 없습니다.';
export const MSG_NOT_FOUND = '신청을 찾을 수 없습니다.';
export const MSG_STORAGE = '저장하지 못했습니다. 다시 시도해 주세요.';

const TOKEN_KEY = 'access_token';
// TODO(결정 필요): 사내 OIDC 로그인 방식(리디렉션 등)은 기획에 없다.
// 우선 사내 로그인 후 전달된 URL 해시(#access_token=...) 또는 sessionStorage의 토큰을 사용한다.
const ROLE_CLAIM = import.meta.env.VITE_ROLE_CLAIM || 'roles';
const ADMIN_ROLES = (import.meta.env.VITE_ADMIN_ROLES || 'admin').split(',');
const EMPLOYEE_ROLES = (import.meta.env.VITE_EMPLOYEE_ROLES || 'employee').split(',');

export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

export function captureTokenFromHash() {
  const hash = window.location.hash || '';
  const match = hash.match(/access_token=([^&]+)/);
  if (match) {
    sessionStorage.setItem(TOKEN_KEY, decodeURIComponent(match[1]));
    window.history.replaceState(null, '', window.location.pathname + window.location.search + '#/');
  }
}

export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

// 화면 표시용 역할 판별(서버가 다시 검증한다). 'employee' | 'admin' | null
export function getRole() {
  const token = getToken();
  if (!token) return null;
  try {
    const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
    const padded = part + '='.repeat((4 - (part.length % 4)) % 4);
    const payload = JSON.parse(atob(padded));
    const raw = payload[ROLE_CLAIM];
    const values = Array.isArray(raw) ? raw : raw ? [raw] : [];
    if (values.some((v) => ADMIN_ROLES.includes(v))) return 'admin';
    if (values.some((v) => EMPLOYEE_ROLES.includes(v))) return 'employee';
  } catch (e) {
    return null;
  }
  return null;
}

function messageFor(status) {
  if (status === 401 || status === 403) return MSG_ACCESS;
  if (status === 409) return MSG_STATE;
  if (status === 422) return MSG_VALIDATION;
  if (status === 404) return MSG_NOT_FOUND;
  return MSG_STORAGE;
}

async function request(path, options = {}) {
  const token = getToken();
  if (!token) throw new ApiError(401, MSG_ACCESS);
  const headers = { Authorization: `Bearer ${token}` };
  if (options.body !== undefined) headers['Content-Type'] = 'application/json';
  let response;
  try {
    response = await fetch(path, {
      method: options.method || 'GET',
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    });
  } catch (e) {
    throw new ApiError(0, MSG_STORAGE);
  }
  if (!response.ok) throw new ApiError(response.status, messageFor(response.status));
  return response.json();
}

export const listRequests = () => request('/api/requests');
export const getRequest = (id) => request(`/api/requests/${id}`);
export const createRequest = (itemName, quantity) =>
  request('/api/requests', { method: 'POST', body: { item_name: itemName, quantity } });
export const updateRequest = (id, itemName, quantity) =>
  request(`/api/requests/${id}`, { method: 'PATCH', body: { item_name: itemName, quantity } });
export const cancelRequest = (id) => request(`/api/requests/${id}/cancel`, { method: 'POST' });
export const approveRequest = (id) => request(`/api/requests/${id}/approve`, { method: 'POST' });
export const rejectRequest = (id) => request(`/api/requests/${id}/reject`, { method: 'POST' });
export const payRequest = (id) => request(`/api/requests/${id}/pay`, { method: 'POST' });
