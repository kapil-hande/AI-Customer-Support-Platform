import { Link, Outlet } from "react-router-dom";

export default function AuthLayout() {
  return (
    <main className="auth-shell">
      <section className="auth-aside">
        <Link className="brand brand-light" to="/">LMS<span>Platform</span></Link>
        <h2>Build skills.<br />Advance confidently.</h2>
        <p>Your learning journey starts here.</p>
      </section>
      <section className="auth-content"><Outlet /></section>
    </main>
  );
}
