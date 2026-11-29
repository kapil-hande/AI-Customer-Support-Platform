import axios from "axios";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1",
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const response = error.response;
    if (response?.data) {
      return Promise.reject({
        message: response.data.message || "Something went wrong",
        errors: response.data.errors || {},
        status: response.status,
      });
    }
    return Promise.reject({ message: "Unable to reach the server", errors: {}, status: 0 });
  },
);

export default apiClient;
