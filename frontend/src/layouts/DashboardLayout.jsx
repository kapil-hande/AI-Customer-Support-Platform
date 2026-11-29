import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Bell, ChevronLeft, Menu, UserRound } from "lucide-react";

export default function DashboardLayout({ role, title, items, breadcrumbs, children }) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const location = useLocation();

  return (
    <div className={`dashboard-shell ${collapsed ? "is-collapsed" : ""}`}>
      {mobileOpen && <button className="drawer-backdrop" aria-label="Close menu" onClick={() => setMobileOpen(false)} />}
      <aside className={`sidebar ${mobileOpen ? "is-open" : ""}`}>
        <div className="sidebar-header">
          <Link className="brand" to="/">LMS<span>Platform</span></Link>
          <button className="icon-button desktop-collapse" onClick={() => setCollapsed((value) => !value)} aria-label="Collapse sidebar">
            <ChevronLeft size={18} />
          </button>
        </div>
        <nav className="sidebar-nav" aria-label={`${title} navigation`}>
          {items.map(([label, path]) => (
            <Link
              key={path}
              to={path}
              className={location.pathname === path || location.pathname.startsWith(`${path}/`) ? "active" : ""}
              onClick={() => setMobileOpen(false)}
              title={collapsed ? label : undefined}
            >
              <span className="nav-dot" />
              <span className="nav-label">{label}</span>
            </Link>
          ))}
        </nav>
        <div className="sidebar-role">{title}</div>
      </aside>
      <section className="dashboard-main">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={20} /></button>
          <div className="breadcrumbs">
            {breadcrumbs.map((item, index) => <span key={`${item}-${index}`}>{index > 0 && "/ "}{item}</span>)}
          </div>
          <div className="topbar-actions">
            <button className="icon-button" aria-label="Notifications"><Bell size={19} /></button>
            <div className="profile-wrap">
              <button className="profile-button" onClick={() => setProfileOpen((value) => !value)} aria-label="Profile menu">
                <UserRound size={18} /><span>Account</span>
              </button>
              {profileOpen && (
                <div className="profile-menu">
                  <button type="button">Profile</button>
                  <button type="button">Logout</button>
                </div>
              )}
            </div>
          </div>
        </header>
        <main className="content-area">{children}</main>
      </section>
    </div>
  );
}
