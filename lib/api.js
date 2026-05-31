const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api";

async function handleResponse(res) {
  const contentType = res.headers.get('content-type') || '';
  if (!res.ok) {
    if (contentType.includes('application/json')) {
      const err = await res.json();
      throw new Error(err.detail || JSON.stringify(err));
    }
    const text = await res.text();
    throw new Error(text || '请求失败');
  }
  if (contentType.includes('application/json')) return res.json();
  return res.text();
}

export const login = async ({ email, phone, login_type = 'email' }) => {
  const body = {
    login_type,
    email: login_type === 'email' ? email : undefined,
    phone: login_type === 'phone' ? phone : undefined,
  };

  const res = await fetch(`${API_URL}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return handleResponse(res);
};

export const uploadFile = async (file, paper = '', report = '', token) => {
  const formData = new FormData();
  if (file) formData.append('file', file);
  if (paper) formData.append('paper', paper);
  if (report) formData.append('report', report);

  const headers = {};
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}/upload`, {
    method: 'POST',
    headers,
    body: formData,
  });

  return handleResponse(res);
};

export const rewriteText = async (payload = {}, token) => {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}/ai/rewrite`, {
    method: 'POST',
    headers,
    body: JSON.stringify(payload),
  });

  return handleResponse(res);
};
