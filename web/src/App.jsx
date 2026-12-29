import React, { useEffect, useState } from "react";

import Overview from "./pages/Overview.jsx";
import Customers from "./pages/Customers.jsx";
import Delivery from "./pages/Delivery.jsx";
import Products from "./pages/Products.jsx";
import Geography from "./pages/Geography.jsx";

const ICONS = {
  overview: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/></svg>,
  customers: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>,
  delivery: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><rect x="1" y="3" width="15" height="13" rx="1"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>,
  products: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>,
  geography: <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>,
};

const PAGES = [
  { id: "overview", label: "Overview", component: Overview },
  { id: "customers", label: "Customers", component: Customers },
  { id: "delivery", label: "Delivery & payments", component: Delivery },
  { id: "products", label: "Products", component: Products },
  { id: "geography", label: "Geography", component: Geography },
];

const DATA_FILES = ["overview", "customers", "delivery", "products", "geography"];

export default function App() {
  const readHash = () => {
    const id = window.location.hash.replace(/^#\/?/, "");
    return PAGES.some((item) => item.id === id) ? id : PAGES[0].id;
  };
  const [pageId, setPageId] = useState(readHash);
  const [store, setStore] = useState(null);
  const [error, setError] = useState(null);
  const [theme, setTheme] = useState(() => localStorage.getItem("olist-theme") || "light");

  useEffect(() => {
    const onHash = () => setPageId(readHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    if (readHash() !== pageId) window.history.replaceState(null, "", `#/${pageId}`);
  }, [pageId]);

  useEffect(() => {
    document.documentElement.setAttribute("data-brand", "olist");
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("olist-theme", theme);
  }, [theme]);

  useEffect(() => {
    const base = import.meta.env.BASE_URL;
    Promise.all(DATA_FILES.map((name) =>
      fetch(`${base}data/${name}.json`).then((response) => {
        if (!response.ok) throw new Error(`${name}.json (${response.status})`);
        return response.json();
      })
    ))
      .then(([overview, customers, delivery, products, geography]) =>
        setStore({ overview, customers, delivery, products, geography }))
      .catch((err) => setError(err.message));
  }, []);

  const page = PAGES.find((item) => item.id === pageId);
  const Component = page.component;

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <span style={{width:28,height:28,borderRadius:7,background:"linear-gradient(135deg,#2563eb,#1e40af)",display:"grid",placeItems:"center",color:"#fff",fontSize:13,fontWeight:800,flex:"none"}}>O</span>
            <span>Olist Analytics</span>
          </div>
          <div className="brand-sub">Commerce Intelligence</div>
        </div>
        <div className="nav-eyebrow">Analytics</div>
        <nav className="nav" aria-label="Dashboard sections">
          {PAGES.map((item) => (
            <button key={item.id} type="button" onClick={() => setPageId(item.id)}
                    aria-current={item.id === pageId ? "page" : undefined}>
              {ICONS[item.id]}
              <span>{item.label}</span>
            </button>
          ))}
        </nav>
        <div className="sidebar-foot">
          <button type="button" className="ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Switch to Light" : "Switch to Dark"}
          </button>
        </div>
        <div className="sidebar-note">
          Olist public dataset<br />Sep 2016 – Oct 2018<br />Postgres · dbt · React
        </div>
      </aside>

      {error ? (
        <main className="main">
          <div className="topbar"><div><h1>Data unavailable</h1></div></div>
          <div className="empty">Could not load the exported data: {error}. Run <code>make export</code>.</div>
        </main>
      ) : !store ? (
        <main className="main">
          <div className="topbar"><div><h1>Loading</h1></div></div>
          <div className="empty">Loading the exported warehouse data…</div>
        </main>
      ) : (
        <Component data={store.overview} {...store} />
      )}
    </div>
  );
}
