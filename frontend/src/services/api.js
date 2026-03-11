/**
 * Centralised Axios instance.
 * All API calls go through here so the base URL and auth headers
 * are configured in a single place.
 */
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1",
  timeout: 15000,
});

// ── Packages ──────────────────────────────────────────────────────────────────
export const getPackages = () => api.get("/packages/").then((r) => r.data);
export const registerPackage = (payload) => api.post("/packages/", payload).then((r) => r.data);
export const deletePackage = (id) => api.delete(`/packages/${id}`);

// ── Alerts ────────────────────────────────────────────────────────────────────
export const getAlerts = (params) => api.get("/alerts/", { params }).then((r) => r.data);
export const acknowledgeAlert = (id) => api.patch(`/alerts/${id}/acknowledge`).then((r) => r.data);

// ── Reports ───────────────────────────────────────────────────────────────────
export const getSummary = () => api.get("/reports/summary").then((r) => r.data);
export const getTimeline = (start, end) =>
  api.get("/reports/timeline", { params: { start, end } }).then((r) => r.data);

export default api;
