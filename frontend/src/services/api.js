import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export async function fetchHealth() {
  const { data } = await apiClient.get("/api/health");
  return data;
}

export async function predictMri(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await apiClient.post("/api/predict", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function askNeuroScan(question, analysis) {
  const { data } = await apiClient.post("/api/ask", {
    question,
    analysis,
  });
  return data;
}

export function extractErrorMessage(err, fallback = "An unexpected error occurred.") {
  if (err?.response?.data?.error) {
    return err.response.data.error;
  }
  if (err?.code === "ERR_NETWORK" || err?.message === "Network Error") {
    return "Cannot connect to the NeuroScan AI backend server. Ensure Flask is running on port 5000.";
  }
  return err?.message || fallback;
}
