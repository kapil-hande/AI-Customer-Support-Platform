import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function RegisterPage() {
  const { register, apiError } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
    password_confirm: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await register(form);
      navigate("/login", {
        replace: true,
        state: { message: "Account created. Sign in to continue." },
      });
    } catch (requestError) {
      const data = requestError.response?.data;
      setError(
        data
          ? Object.values(data).flat().join(" ")
          : "Could not create your account. Check your connection and try again.",
      );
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
          <p className="eyebrow">GET THE HELP YOU NEED</p>
          <h1>A better support experience starts here.</h1>
          <p>Create a customer account to open and follow your support requests.</p>
        </div>
        <div className="story-foot">
          <span className="status-dot" /> Private by default · Your tickets are yours
        </div>
      </section>

      <section className="auth-panel">
        <div className="auth-form-wrap">
          <p className="eyebrow">CUSTOMER ACCOUNT</p>
          <h2>Create your account</h2>
          <p className="muted">A secure place to manage your support requests.</p>
          {(error || apiError) && <div className="alert" role="alert">{error || apiError}</div>}
          <form onSubmit={handleSubmit}>
            <div className="field-pair">
              <div>
                <label htmlFor="first-name">First name</label>
                <input
                  id="first-name"
                  autoComplete="given-name"
                  required
                  value={form.first_name}
                  onChange={(event) => setForm({ ...form, first_name: event.target.value })}
                />
              </div>
              <div>
                <label htmlFor="last-name">Last name</label>
                <input
                  id="last-name"
                  autoComplete="family-name"
                  required
                  value={form.last_name}
                  onChange={(event) => setForm({ ...form, last_name: event.target.value })}
                />
              </div>
            </div>
            <label htmlFor="email">Email address</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              value={form.email}
              onChange={(event) => setForm({ ...form, email: event.target.value })}
            />
            <label htmlFor="password">Password <span className="label-hint">12+ characters</span></label>
            <input
              id="password"
              type="password"
              autoComplete="new-password"
              minLength={12}
              required
              value={form.password}
              onChange={(event) => setForm({ ...form, password: event.target.value })}
            />
            <label htmlFor="password-confirm">Confirm password</label>
            <input
              id="password-confirm"
              type="password"
              autoComplete="new-password"
              minLength={12}
              required
              value={form.password_confirm}
              onChange={(event) =>
                setForm({ ...form, password_confirm: event.target.value })
              }
            />
            <button className="primary-button" disabled={submitting} type="submit">
              {submitting ? "Creating account…" : "Create customer account"}
            </button>
          </form>
          <p className="auth-switch">
            Already registered? <Link to="/login">Sign in</Link>
          </p>
        </div>
        <footer className="auth-footer">© Support Intelligence · Secure by design</footer>
      </section>
    </main>
  );
}
