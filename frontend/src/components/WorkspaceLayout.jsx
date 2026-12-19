import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import Icon from "./Icon";

const navigation = [
  { to: "/dashboard", label: "Dashboard", icon: "dashboard", end: true },
  { to: "/links", label: "Links", icon: "links" },
  { to: "/custom-link", label: "Custom link", icon: "custom" },
  { to: "/settings", label: "Settings", icon: "settings" },
];

export default function WorkspaceLayout({ children, pageTitle = "LinkLite" }) {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();

  function logout() {
    localStorage.removeItem("linklite_token");
    navigate("/login");
  }

  return (
    <div className={`workspace-shell${collapsed ? " sidebar-collapsed" : ""}`}>
      <aside className="sidebar">
        <Link className="workspace-brand" to="/dashboard" aria-label="LinkLite dashboard">
          <span className="brand-mark">L</span>
          {!collapsed && <span>LinkLite</span>}
        </Link>
        <div className="sidebar-section-label">{!collapsed && "WORKSPACE"}</div>
        <nav className="sidebar-nav" aria-label="Workspace navigation">
          {navigation.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => `sidebar-link${isActive ? " active" : ""}`}
              title={collapsed ? item.label : undefined}
            >
              <Icon name={item.icon} />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>
        <button className="sidebar-logout" type="button" onClick={logout} title={collapsed ? "Log out" : undefined}>
          <Icon name="logout" /> {!collapsed && <span>Log out</span>}
        </button>
      </aside>
      <div className="workspace-main">
        <header className="workspace-topbar">
          <button
            className="icon-action menu-action"
            type="button"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            onClick={() => setCollapsed((value) => !value)}
          >
            <Icon name="menu" />
          </button>
          <span className="topbar-title">{pageTitle}</span>
          <div className="topbar-actions">
            <Link className="icon-action" to="/settings" aria-label="Settings" title="Settings">
              <Icon name="settings" />
            </Link>
            <button className="account-button" type="button" onClick={logout} title="Log out">
              <span className="account-avatar">L</span><span className="account-label">My account</span><Icon name="logout" size={16} />
            </button>
          </div>
        </header>
        {children}
      </div>
    </div>
  );
}
