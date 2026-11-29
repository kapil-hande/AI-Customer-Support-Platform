import { useQuery } from "@tanstack/react-query";
import apiClient from "../../api/client.js";

export default function PlaceholderPage({ title, description = "This page is ready for Phase 2 implementation." }) {
  const health = useQuery({
    queryKey: ["health"],
    queryFn: async () => (await apiClient.get("/health/")).data,
    retry: false,
  });

  return (
    <div className="page-placeholder">
      <div className="page-heading">
        <div>
          <p className="eyebrow">LMS Platform</p>
          <h1>{title}</h1>
          <p>{description}</p>
        </div>
      </div>
      <div className="status-grid">
        <div className="status-card">
          <span className={`status-dot ${health.isSuccess ? "online" : ""}`} />
          <div>
            <strong>API status</strong>
            <p>{health.isLoading ? "Checking..." : health.isSuccess ? "Connected" : "Backend unavailable"}</p>
          </div>
        </div>
        <div className="status-card">
          <strong>Environment</strong>
          <p>{import.meta.env.MODE}</p>
        </div>
      </div>
    </div>
  );
}
