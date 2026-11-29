import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import api from "../services/api.js";

const roleLabels = {
  customer: "Customer",
  agent: "Support Agent",
  admin: "Admin",
};

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [apiStatus, setApiStatus] = useState("checking");
  const [logoutError, setLogoutError] = useState("");

  useEffect(() => {
    let active = true;
    api.get("/health/")
      .then(() => {
        if (active) setApiStatus("online");
      })
      .catch(() => {
        if (active) setApiStatus("offline");
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleLogout() {
    setLogoutError("");
    try {
      await logout();
      navigate("/login", { replace: true });
    } catch {
      setLogoutError("Could not sign out because the server is unavailable. Try again.");
    }
  }

  const initials = `${user.first_name?.[0] || ""}${user.last_name?.[0] || ""}` || user.email[0];

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/dashboard">
          <span className="brand-mark">S</span>
          <span>Support<span className="brand-secondary">Intelligence</span></span>
        </a>
        <p className="nav-caption">WORKSPACE</p>
        <a className="nav-link active" href="/dashboard">
          <span className="nav-icon">⌂</span> Overview
        </a>
        <a className="nav-link" href="/tickets"><span className="nav-icon">▦</span> Tickets</a>
        <a className="nav-link" href="/knowledge"><span className="nav-icon">◆</span> Knowledge Base</a>
        <a className="nav-link" href="/analytics"><span className="nav-icon">▥</span> Analytics</a>
        <div className="sidebar-note">
          <span className="note-icon">✦</span>
          <strong>Intelligence, with a human in the loop.</strong>
          <p>AI suggestions are reviewed by your team before they reach a customer.</p>
        </div>
        <div className="sidebar-bottom">
          <span className={`api-indicator ${apiStatus}`} />
          API {apiStatus === "checking" ? "connecting" : apiStatus}
        </div>
      </aside>

      <section className="main-area">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> Overview</div>
          <div className="profile-menu">
            <div className="avatar">{initials.toUpperCase()}</div>
            <div className="profile-copy">
              <strong>{user.first_name || user.email}</strong>
              <span>{roleLabels[user.role] || user.role}</span>
            </div>
            <button className="text-button" onClick={handleLogout} type="button">Sign out</button>
          </div>
        </header>

        <div className="dashboard-content">
          {logoutError && <div className="alert" role="alert">{logoutError}</div>}
          <div className="welcome-row">
            <div>
              <p className="eyebrow">YOUR SUPPORT WORKSPACE</p>
              <h1>Good to have you here, {user.first_name || "there"}.</h1>
              <p className="muted">
                {user.role === "customer"
                  ? "Your support requests and updates will appear here."
                  : "Your role-based support workspace is ready."}
              </p>
            </div>
            <span className="role-pill">{roleLabels[user.role] || user.role}</span>
          </div>

          <section className="empty-workspace">
            <div className="empty-art" aria-hidden="true">
              <div className="art-ring"><span>✦</span></div>
              <i className="art-spark spark-one">✦</i>
              <i className="art-spark spark-two">✧</i>
            </div>
            <p className="eyebrow">FOUNDATION PHASE</p>
            <h2>Your workspace is connected.</h2>
            <p>
              Authentication and role-aware access are live. Ticket workflows,
              AI analysis, and activity data will show here as the next phases ship.
            </p>
            <div className="connection-card">
              <span className={`api-indicator ${apiStatus}`} />
              <div>
                <strong>Backend API</strong>
                <span>
                  {apiStatus === "online"
                    ? "Connected and responding"
                    : apiStatus === "offline"
                      ? "Not responding — check the backend server"
                      : "Checking connection…"}
                </span>
              </div>
              <span className={`connection-state ${apiStatus}`}>
                {apiStatus === "online" ? "ONLINE" : apiStatus.toUpperCase()}
              </span>
            </div>
          </section>

          <footer className="dashboard-footer">
            <span>Support Intelligence</span>
            <span>AI assists. Your team decides.</span>
          </footer>
        </div>
      </section>
    </main>
  );
}
