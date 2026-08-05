// frontend/src/api.js — API client for Ops Triage Copilot FastAPI backend

const API_BASE = 'http://localhost:8001/api';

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
  const res = await fetch('http://localhost:8001/health');
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
