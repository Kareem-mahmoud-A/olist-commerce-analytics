import React, { useEffect, useState } from "react";
import Overview from "./pages/Overview.jsx";

const PAGES = [{ id: "overview", label: "Overview", component: Overview }];

export default function App() {
  const [pageId, setPageId] = useState(PAGES[0].id);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "dark");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
  }, [theme]);

  useEffect(() => {
    let alive = true;
    fetch(`${import.meta.env.BASE_URL}data/overview.json`)
      .then((response) => {
        if (!response.ok) throw new Error(`data request failed (${response.status})`);
        return response.json();
      })
      .then((payload) => alive && setData(payload))
      .catch((err) => alive && setError(err.message));
    return () => { alive = false; };
  }, []);

  const Page = PAGES.find((page) => page.id === pageId)?.component;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">Olist analytics</div>
          <div className="brand-sub">Commerce</div>
        </div>
        <nav className="nav">
          {PAGES.map((page) => (
            <button key={page.id} onClick={() => setPageId(page.id)}
                    aria-current={page.id === pageId ? "page" : undefined}>
              {page.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-foot">
          <button className="ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Light mode" : "Dark mode"}
          </button>
        </div>
      </aside>

      {error ? (
        <main className="main">
          <div className="topbar"><div><h1>Data unavailable</h1></div></div>
          <div className="empty">Could not load the exported data: {error}. Run <code>make export</code>.</div>
        </main>
      ) : !data ? (
        <main className="main">
          <div className="topbar"><div><h1>Loading…</h1></div></div>
          <div className="empty">Loading the exported warehouse data…</div>
        </main>
      ) : (
        <Page data={data} />
      )}
    </div>
  );
}
