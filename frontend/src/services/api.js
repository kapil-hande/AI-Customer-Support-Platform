import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

let accessToken = null;
let refreshRequest = null;

export function setAccessToken(token) {
  accessToken = token;
}

api.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const request = error.config;
    const url = request?.url || "";
    const isAuthRequest = [
      "/auth/register/",
      "/auth/token/",
      "/auth/token/refresh/",
      "/auth/session/",
      "/auth/logout/",
    ].some((authPath) => url.startsWith(authPath));
    if (
      error.response?.status !== 401 ||
      !request ||
      request._retry ||
      isAuthRequest
    ) {
      return Promise.reject(error);
    }

    request._retry = true;
    refreshRequest ||= api
      .post("/auth/token/refresh/")
      .then(({ data }) => {
        accessToken = data.access;
        return data.access;
      })
      .finally(() => {
        refreshRequest = null;
      });

    try {
      const token = await refreshRequest;
      request.headers.Authorization = `Bearer ${token}`;
      return api(request);
    } catch (refreshError) {
      accessToken = null;
      return Promise.reject(refreshError);
    }
  },
);

export default api;
