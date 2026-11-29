import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

function errorMessage(error) {
  const detail = error.response?.data?.detail;
  if (detail) return detail;
  if (error.response?.status === 401) return "Email or password is incorrect.";
  return "Could not sign in. Check your connection and try again.";
}

export default function LoginPage() {
  const { login, apiError } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await login(form);
      navigate("/dashboard", { replace: true });
    } catch (requestError) {
      setError(errorMessage(requestError));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-story">
        <a className="brand brand-light" href="/">
          <span className="brand-mark">S</span>
          <span>Support Intelligence</span>
        </a>
        <div className="story-copy">
          <p className="eyebrow">CUSTOMER SUPPORT, WITH CONTEXT</p>
          <h1>Every conversation deserves a thoughtful answer.</h1>
          <p>
            Bring customer conversations, team knowledge, and helpful AI
            suggestions into one calm workspace.
          </p>
        </div>
        <div className="story-foot">
          <span className="status-dot" /> Secure workspace · AI stays in review
        </div>
      </section>

      <section className="auth-panel">
        <div className="auth-form-wrap">
          <p className="eyebrow">WELCOME BACK</p>
          <h2>Sign in to your workspace</h2>
          <p className="muted">Use your work email to continue.</p>
          {location.state?.message && (
            <div className="success-alert" role="status">{location.state.message}</div>
          )}
          {(error || apiError) && (
            <div className="alert" role="alert">{error || apiError}</div>
          )}
          <form onSubmit={handleSubmit}>
            <label htmlFor="email">Email address</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              value={form.email}
              onChange={(event) => setForm({ ...form, email: event.target.value })}
            />
            <div className="label-row">
              <label htmlFor="password">Password</label>
            </div>
            <input
              id="password"
              type="password"
              autoComplete="current-password"
              required
              value={form.password}
              onChange={(event) => setForm({ ...form, password: event.target.value })}
            />
            <button className="primary-button" disabled={submitting} type="submit">
              {submitting ? "Signing in…" : "Sign in"}
            </button>
          </form>
          <p className="auth-switch">
            New to the platform? <Link to="/register">Create a customer account</Link>
          </p>
          <p className="auth-hint">
            Agent and admin accounts are provisioned by your platform administrator.
          </p>
        </div>
        <footer className="auth-footer">© Support Intelligence · Secure by design</footer>
      </section>
    </main>
  );
}
