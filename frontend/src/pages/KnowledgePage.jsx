import { useEffect, useState } from "react";
import api from "../services/api.js";
import { useAuth } from "../context/AuthContext.jsx";

const empty = { title: "", summary: "", content: "", category: "", tags: "", status: "draft" };

export default function KnowledgePage() {
  const { user, logout } = useAuth();
  const [articles, setArticles] = useState([]);
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState(empty);
  const [editing, setEditing] = useState(null);
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const canManage = user.role === "agent" || user.role === "admin";

  async function load() {
    setError("");
    try {
      const [articleResponse, categoryResponse] = await Promise.all([
        api.get("/knowledge-base/", { params: search ? { search } : {} }),
        api.get("/ticket-categories/"),
      ]);
      setArticles(articleResponse.data.results || articleResponse.data);
      setCategories(categoryResponse.data.results || categoryResponse.data);
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "Could not load knowledge articles.");
    }
  }

  useEffect(() => { load(); }, []);

  async function submit(event) {
    event.preventDefault();
    setError("");
    setMessage("");
    try {
      const payload = {
        ...form,
        tags: form.tags ? form.tags.split(",").map(tag => tag.trim()).filter(Boolean) : [],
      };
      if (editing) await api.patch(`/knowledge-base/${editing.id}/`, payload);
      else await api.post("/knowledge-base/", payload);
      setMessage(editing ? "Article updated." : "Article created.");
      setEditing(null);
      setForm(empty);
      await load();
    } catch (requestError) {
      const data = requestError.response?.data;
      setError(data ? Object.entries(data).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(" ") : value}`).join(" ") : "Article request failed.");
    }
  }

  function edit(article) {
    setEditing(article);
    setForm({
      title: article.title,
      summary: article.summary,
      content: article.content,
      category: article.category,
      tags: (article.tags || []).join(", "),
      status: article.status,
    });
  }

  async function remove(article) {
    if (!window.confirm(`Delete article "${article.title}"?`)) return;
    try {
      await api.delete(`/knowledge-base/${article.id}/`);
      setMessage("Article deleted.");
      await load();
    } catch (requestError) {
      setError(requestError.response?.data?.detail || "Could not delete article.");
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/dashboard"><span className="brand-mark">S</span><span>Support<span className="brand-secondary">Intelligence</span></span></a>
        <p className="nav-caption">WORKSPACE</p>
        <a className="nav-link" href="/dashboard"><span className="nav-icon">⌂</span> Overview</a>
        <a className="nav-link" href="/tickets"><span className="nav-icon">▦</span> Tickets</a>
        <a className="nav-link active" href="/knowledge"><span className="nav-icon">◆</span> Knowledge Base</a>
        <a className="nav-link" href="/analytics"><span className="nav-icon">▥</span> Analytics</a>
      </aside>
      <section className="main-area">
        <header className="topbar"><div className="breadcrumb">Workspace <span>/</span> Knowledge Base</div><button className="text-button" type="button" onClick={async () => { await logout(); window.location.assign("/login"); }}>Sign out</button></header>
        <div className="dashboard-content">
          <div className="welcome-row"><div><p className="eyebrow">KNOWLEDGE</p><h1>Knowledge Base</h1></div></div>
          {message && <div className="success-alert" role="status">{message}</div>}
          {error && <div className="alert" role="alert">{error}</div>}
          <section className="panel-grid">
            {canManage && <form className="content-card ticket-form" onSubmit={submit}>
              <h2>{editing ? "Edit article" : "Create article"}</h2>
              <label>Title</label><input required minLength={3} maxLength={200} value={form.title} onChange={e => setForm({...form, title: e.target.value})} />
              <label>Summary</label><input maxLength={500} value={form.summary} onChange={e => setForm({...form, summary: e.target.value})} />
              <label>Content</label><textarea required minLength={20} value={form.content} onChange={e => setForm({...form, content: e.target.value})} />
              <label>Category</label><select required value={form.category} onChange={e => setForm({...form, category: e.target.value})}><option value="">Select category</option>{categories.map(category => <option key={category.id} value={category.id}>{category.name}</option>)}</select>
              <label>Tags (comma separated)</label><input value={form.tags} onChange={e => setForm({...form, tags: e.target.value})} />
              <label>Status</label><select value={form.status} onChange={e => setForm({...form, status: e.target.value})}><option value="draft">Draft</option><option value="published">Published</option></select>
              <button className="primary-button" type="submit">{editing ? "Update article" : "Create article"}</button>
            </form>}
            <section className="content-card ticket-list">
              <h2>Articles</h2>
              <div className="filter-row"><input aria-label="Search articles" placeholder="Search articles" value={search} onChange={e => setSearch(e.target.value)} /><button type="button" className="primary-button" onClick={load}>Search</button></div>
              {articles.length === 0 ? <p className="muted">No articles found.</p> : articles.map(article => (
                <article className="article-row" key={article.id}><h3>{article.title}</h3><p>{article.summary || article.content.slice(0, 160)}</p><span className="role-pill">{article.status}</span>{canManage && <div><button type="button" onClick={() => edit(article)}>Edit</button><button type="button" onClick={() => remove(article)}>Delete</button></div>}</article>
              ))}
            </section>
          </section>
        </div>
      </section>
    </main>
  );
}
