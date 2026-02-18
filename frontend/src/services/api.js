import axios from 'axios';

const api = axios.create({
    baseURL: '/api',
    headers: { 'Content-Type': 'application/json' },
});

// ── Links ───────────────────────────────────────────
export const generateLink = (url) =>
    api.post('/links/generate', { url }).then((r) => r.data);

export const getLinks = () =>
    api.get('/links').then((r) => r.data);

export const getLink = (id) =>
    api.get(`/links/${id}`).then((r) => r.data);

// ── Commission Rates ────────────────────────────────
export const getRates = () =>
    api.get('/rates').then((r) => r.data);

// ── Transactions ────────────────────────────────────
export const simulateBuy = (linkId, quantity = 1) =>
    api.post('/transactions/simulate', { link_id: linkId, quantity }).then((r) => r.data);

export const getTransactions = () =>
    api.get('/transactions').then((r) => r.data);

// ── Dashboard ───────────────────────────────────────
export const getDashboard = () =>
    api.get('/dashboard').then((r) => r.data);

export const getDashboardSummary = () =>
    api.get('/dashboard/summary').then((r) => r.data);

export default api;
