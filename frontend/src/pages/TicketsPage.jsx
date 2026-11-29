import { useEffect, useState } from "react";
import api from "../services/api.js";
import { useAuth } from "../context/AuthContext.jsx";

const empty = { title: "", description: "", category: "", priority: "medium" };

export default function TicketsPage() {
  const { user, logout } = useAuth();
  const [tickets, setTickets] = useState([]);
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState(empty);
  const [editing, setEditing] = useState(null);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const params = {};
      if (search) params.search = search;
      if (status) params.status = status;
      if (priority) params.priority = priority;
      const [ticketResponse, categoryResponse] = await Promise.all([
        api.get("/tickets/", { params }),
        api.get("/ticket-categories/"),
      ]);
      setTickets(ticketResponse.data.results || ticketResponse.data);
      setCategories(categoryResponse.data.results || categoryResponse.data);
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "Could not load tickets.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setMessage("");
    try {
      if (editing) {
        await api.patch(`/tickets/${editing.id}/`, form);
        setMessage("Ticket updated.");
      } else {
        await api.post("/tickets/", form);
        setMessage("Ticket created.");
      }
      setForm(empty);
      setEditing(null);
      await load();
    } catch (requestError) {
      const data = requestError.response?.data;
      setError(data ? Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(" ") : value}`).join(" ") : "Ticket request failed.");
    }
  }

  function edit(ticket) {
    setEditing(ticket);
    setForm({
      title: ticket.title,
      description: ticket.description,
      category: ticket.category,
      priority: ticket.priority,
    });
  }

  async function remove(ticket) {
    if (!window.confirm(`Delete ticket ${ticket.ticket_number}?`)) return;
    try {
      await api.delete(`/tickets/${ticket.id}/`);
      setMessage("Ticket deleted.");
      await load();
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "Could not delete ticket.");
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/dashboard"><span className="brand-mark">S</span><span>Support<span className="brand-secondary">Intelligence</span></span></a>
        <p className="nav-caption">WORKSPACE</p>
        <a className="nav-link" href="/dashboard"><span className="nav-icon">⌂</span> Overview</a>
        <a className="nav-link active" href="/tickets"><span className="nav-icon">▦</span> Tickets</a>
        <a className="nav-link" href="/knowledge"><span className="nav-icon">◆</span> Knowledge Base</a>
        <a className="nav-link" href="/analytics"><span className="nav-icon">▥</span> Analytics</a>
      </aside>
      <section className="main-area">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> Tickets</div>
          <button className="text-button" type="button" onClick={async () => { await logout(); window.location.assign("/login"); }}>Sign out</button>
        </header>
        <div className="dashboard-content">
          <div className="welcome-row"><div><p className="eyebrow">SUPPORT WORKSPACE</p><h1>Tickets</h1></div></div>
          {message && <div className="success-alert" role="status">{message}</div>}
          {error && <div className="alert" role="alert">{error}</div>}
          <section className="panel-grid">
            <form className="content-card ticket-form" onSubmit={submit}>
              <h2>{editing ? "Edit ticket" : "Create ticket"}</h2>
              <label htmlFor="ticket-title">Title</label>
              <input id="ticket-title" required minLength={3} maxLength={200} value={form.title} onChange={e => setForm({...form, title: e.target.value})} />
              <label htmlFor="ticket-description">Description</label>
              <textarea id="ticket-description" required minLength={10} value={form.description} onChange={e => setForm({...form, description: e.target.value})} />
              <label htmlFor="ticket-category">Category</label>
              <select id="ticket-category" required value={form.category} onChange={e => setForm({...form, category: e.target.value})}>
                <option value="">Select category</option>
                {categories.map(category => <option key={category.id} value={category.id}>{category.name}</option>)}
              </select>
              <label htmlFor="ticket-priority">Priority</label>
              <select id="ticket-priority" value={form.priority} onChange={e => setForm({...form, priority: e.target.value})}>
                <option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="urgent">Urgent</option>
              </select>
              <button className="primary-button" type="submit">{editing ? "Update ticket" : "Create ticket"}</button>
              {editing && <button className="text-button" type="button" onClick={() => { setEditing(null); setForm(empty); }}>Cancel</button>}
            </form>
            <section className="content-card ticket-list">
              <h2>Ticket list</h2>
              <div className="filter-row">
                <input aria-label="Search tickets" placeholder="Search tickets" value={search} onChange={e => setSearch(e.target.value)} />
                <select aria-label="Filter status" value={status} onChange={e => setStatus(e.target.value)}>
                  <option value="">All statuses</option><option value="open">Open</option><option value="pending">Pending</option><option value="resolved">Resolved</option><option value="closed">Closed</option>
                </select>
                <select aria-label="Filter priority" value={priority} onChange={e => setPriority(e.target.value)}>
                  <option value="">All priorities</option><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="urgent">Urgent</option>
                </select>
                <button type="button" className="primary-button" onClick={load}>Apply</button>
              </div>
              {loading ? <p>Loading tickets…</p> : tickets.length === 0 ? <p className="muted">No tickets found.</p> : (
                <div className="table-wrap"><table><thead><tr><th>Number</th><th>Title</th><th>Status</th><th>Priority</th><th>Actions</th></tr></thead><tbody>
                  {tickets.map(ticket => <tr key={ticket.id}><td>{ticket.ticket_number}</td><td>{ticket.title}</td><td>{ticket.status}</td><td>{ticket.priority}</td><td><button type="button" onClick={() => edit(ticket)}>Edit</button><button type="button" onClick={() => remove(ticket)}>Delete</button></td></tr>)}
                </tbody></table></div>
              )}
            </section>
          </section>
        </div>
      </section>
    </main>
  );
}
