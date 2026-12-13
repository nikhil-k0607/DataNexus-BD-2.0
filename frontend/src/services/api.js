import axios from "axios";

const api = axios.create({
    baseURL:
        import.meta.env.VITE_API_URL ||
        "http://127.0.0.1:8000/api",
    timeout: 30000,
});

export const getHealth = async () =>
    (await api.get("/health")).data;

export const getOverview = async () =>
    (await api.get("/overview")).data;

export const getDataset = async (dataset, params = {}) =>
    (await api.get(`/data/${dataset}`, { params })).data;

export const getModelMetrics = async () =>
    (await api.get("/models/metrics")).data;

export default api;

export const getPipelineStatus = async () =>
    (await api.get("/pipeline/status")).data;
