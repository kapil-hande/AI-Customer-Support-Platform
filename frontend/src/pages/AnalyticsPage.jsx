import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import api from "../services/api.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function AnalyticsPage() {
  const { logout } = useAuth();
  const [overview, setOverview] = useState(null);
  const [statusData, setStatusData] = useState([]);
  const [priorityData, setPriorityData] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      api.get("/analytics/overview/"),
      api.get("/analytics/status/"),
      api.get("/analytics/priority/"),
    ]).then(([overviewResponse, statusResponse, priorityResponse]) => {
      setOverview(overviewResponse.data);
      setStatusData(statusResponse.data.data.map(row => ({ name: row.status || "Unknown", count: row.count })));
      setPriorityData(priorityResponse.data.data.map(row => ({ name: row.priority || "Unknown", count: row.count })));
    }).catch(requestError => setError(requestError.response?.data?.detail || "Could not load analytics."));
  }, []);

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/dashboard"><span className="brand-mark">S</span><span>Support<span className="brand-secondary">Intelligence</span></span></a>
        <p className="nav-caption">WORKSPACE</p>
        <a className="nav-link" href="/dashboard"><span className="nav-icon">⌂</span> Overview</a>
        <a className="nav-link" href="/tickets"><span className="nav-icon">▦</span> Tickets</a>
        <a className="nav-link" href="/knowledge"><span className="nav-icon">◆</span> Knowledge Base</a>
        <a className="nav-link active" href="/analytics"><span className="nav-icon">▥</span> Analytics</a>
      </aside>
      <section className="main-area">
        <header className="topbar"><div className="breadcrumb">Workspace <span>/</span> Analytics</div><button className="text-button" type="button" onClick={async () => { await logout(); window.location.assign("/login"); }}>Sign out</button></header>
        <div className="dashboard-content">
          <div className="welcome-row"><div><p className="eyebrow">LIVE DATA</p><h1>Analytics</h1></div></div>
          {error && <div className="alert" role="alert">{error}</div>}
          {overview && <div className="metric-grid">
            {[["Total", overview.total], ["Open", overview.open], ["Pending", overview.pending], ["Resolved", overview.resolved], ["Closed", overview.closed]].map(([label, value]) =>
              <div className="metric-card" key={label}><span>{label}</span><strong>{value}</strong></div>
            )}
          </div>}
          <section className="panel-grid">
            <div className="content-card chart-card"><h2>Tickets by status</h2><ResponsiveContainer width="100%" height={280}><PieChart><Pie data={statusData} dataKey="count" nameKey="name" fill="#6758d8" label /><Tooltip /><Legend /></PieChart></ResponsiveContainer></div>
            <div className="content-card chart-card"><h2>Tickets by priority</h2><ResponsiveContainer width="100%" height={280}><BarChart data={priorityData}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" /><YAxis allowDecimals={false} /><Tooltip /><Bar dataKey="count" fill="#6758d8" /></BarChart></ResponsiveContainer></div>
          </section>
        </div>
      </section>
    </main>
  );
}
