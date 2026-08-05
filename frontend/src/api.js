// frontend/src/api.js — API client for Ops Triage Copilot FastAPI backend

let baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
// Normalize: remove trailing slash, ensure it ends with /api
baseUrl = baseUrl.trim().replace(/\/$/, '');
if (!baseUrl.endsWith('/api') && !baseUrl.includes('/api/')) {
  baseUrl += '/api';
}
const API_BASE = baseUrl;

export async function fetchRequests(params = {}) {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/requests${query ? '?' + query : ''}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function fetchRequestDetail(id) {
  const res = await fetch(`${API_BASE}/requests/${id}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function fetchAgentTrace(id) {
  const res = await fetch(`${API_BASE}/requests/${id}/trace`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function fetchTickets(params = {}) {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/tickets${query ? '?' + query : ''}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function ingestRequest(rawInput, source = 'manual') {
  const res = await fetch(`${API_BASE}/requests/ingest`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ raw_input: rawInput, source }),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function fetchHealth() {
  const baseUrl = import.meta.env.VITE_API_BASE_URL ? import.meta.env.VITE_API_BASE_URL.replace('/api', '') : 'http://localhost:8000';
  const res = await fetch(`${baseUrl}/health`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
