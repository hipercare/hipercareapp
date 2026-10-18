import { useEffect, useRef, useState } from "react";
import { Link, NavLink, Outlet, useLocation } from "react-router";
import { navigation, screenCatalog } from "./navigation";
import { usePrototype } from "./PrototypeContext";
import { Badge, Icon } from "./ui";

export function PrototypeShell() {
  const { state } = usePrototype();
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();
  const main = useRef<HTMLElement>(null);
  const previousPath = useRef(location.pathname);
  const pageTitle =
    screenCatalog.find((page) => page.path === location.pathname)?.title ?? "Workspace";
  const reviewCount = Object.values(state.runs).filter(
    (run) => run.state === "needs_review",
  ).length;

  useEffect(() => {
    document.title = `${pageTitle} · HiPerCare prototype`;
    if (previousPath.current !== location.pathname) {
      main.current?.focus();
      window.scrollTo(0, 0);
      previousPath.current = location.pathname;
    }
  }, [location.pathname, pageTitle]);

  return (
    <div className={`prototype density-${state.density}`}>
      <a className="skip-link" href="#main-content">
        Skip to main content
      </a>
      <div className="mobile-bar">
        <Link className="brand" to="/">
          <span className="brand-mark">
            H<span>+</span>
          </span>
          HiPerCare
        </Link>
        <button
          className="icon-button"
          type="button"
          aria-label={menuOpen ? "Close navigation" : "Open navigation"}
          aria-expanded={menuOpen}
          aria-controls="workspace-sidebar"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          <Icon name={menuOpen ? "close" : "menu"} />
        </button>
      </div>
      <aside
        id="workspace-sidebar"
        className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}
        onKeyDown={(event) => {
          if (event.key === "Escape") setMenuOpen(false);
        }}
      >
        <Link className="brand sidebar-brand" to="/" onClick={() => setMenuOpen(false)}>
          <span className="brand-mark">
            H<span>+</span>
          </span>
          HiPerCare<span className="brand-period">.</span>
        </Link>
        <Link className="workspace-switch" to="/organization" onClick={() => setMenuOpen(false)}>
          <span className="workspace-avatar">
            <Icon name="building" />
          </span>
          <span>
            <strong>Demo care workspace</strong>
            <small>Synthetic organization</small>
          </span>
          <Icon name="arrow" size={15} />
        </Link>
        <nav
          aria-label="Main navigation"
          onClick={(event) => {
            if ((event.target as HTMLElement).closest("a")) setMenuOpen(false);
          }}
        >
          {navigation.map((group) => (
            <div className="nav-group" key={group.label}>
              <p>{group.label}</p>
              {group.items.map((item) => (
                <NavLink key={item.to} to={item.to} end={item.to === "/"}>
                  <Icon name={item.icon} />
                  <span>{item.label}</span>
                  {item.to === "/reviews" && reviewCount > 0 && (
                    <span className="nav-count">{reviewCount}</span>
                  )}
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <Link className="guide-link" to="/help" onClick={() => setMenuOpen(false)}>
            <Icon name="help" />
            Prototype guide
            <Icon name="arrow" size={16} />
          </Link>
          <div className="profile">
            <span className="avatar">DP</span>
            <div>
              <strong>Demo practitioner</strong>
              <small>Unverified demo perspective</small>
            </div>
          </div>
        </div>
      </aside>
      <div className="workspace-main">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span aria-hidden="true">/</span>
            <strong>{pageTitle}</strong>
          </div>
          <div className="topbar-right">
            <Badge tone="teal">Frontend prototype</Badge>
            <Link to="/help" className="icon-button" aria-label="Open prototype guide">
              <Icon name="help" />
            </Link>
          </div>
        </header>
        <div className="demo-banner">
          <span className="demo-indicator" />
          <strong>Synthetic data only</strong>
          <span>Not for clinical use. No backend, model calls or chart changes.</span>
          <Link to="/help">
            What’s simulated <span aria-hidden="true">↗</span>
          </Link>
        </div>
        <main id="main-content" ref={main} tabIndex={-1} className="page-content">
          <Outlet key={location.pathname} />
        </main>
        <div
          className={`local-status ${state.notice ? "has-notice" : ""}`}
          role="status"
          aria-live="polite"
          aria-atomic="true"
        >
          {state.notice}
        </div>
        <footer className="workspace-footer">
          <span>
            HiPerCare <span aria-hidden="true">/</span> A considered approach to care.
          </span>
          <span>Demo session · Changes reset on reload</span>
        </footer>
      </div>
    </div>
  );
}
