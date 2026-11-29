import { Link, Outlet } from "react-router-dom";

export default function PublicLayout({ items }) {
  return (
    <div className="app-shell public-shell">
      <header className="public-header">
        <Link className="brand" to="/">LMS<span>Platform</span></Link>
        <nav>
          {items.map((item) => <Link key={item.path} to={item.path}>{item.label}</Link>)}
        </nav>
        <div className="header-actions">
          <Link className="button button-secondary" to="/login">Sign in</Link>
          <Link className="button" to="/register">Get started</Link>
        </div>
      </header>
      <main className="public-main"><Outlet /></main>
    </div>
  );
}
