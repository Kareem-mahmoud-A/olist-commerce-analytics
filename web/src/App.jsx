import React, { useEffect, useState } from "react";

import Overview from "./pages/Overview.jsx";
import Customers from "./pages/Customers.jsx";
import Delivery from "./pages/Delivery.jsx";
import Products from "./pages/Products.jsx";
import Geography from "./pages/Geography.jsx";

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
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "light");

  useEffect(() => {
    const onHash = () => setPageId(readHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    if (readHash() !== pageId) window.history.replaceState(null, "", `#/${pageId}`);
  }, [pageId]);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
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
          <div className="brand-mark">Olist analytics</div>
          <div className="brand-sub">Commerce intelligence</div>
        </div>
        <div className="nav-eyebrow">Sections</div>
        <nav className="nav">
          {PAGES.map((item) => (
            <button key={item.id} onClick={() => setPageId(item.id)}
                    aria-current={item.id === pageId ? "page" : undefined}>
              {item.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-foot">
          <button className="ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
            {theme === "dark" ? "Light mode" : "Dark mode"}
          </button>
        </div>
        <div className="sidebar-note">
          Olist public dataset<br />Sep 2016 to Oct 2018<br />dbt · Postgres · React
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
          <div className="empty">Loading the exported warehouse data.</div>
        </main>
      ) : (
        <Component data={store.overview} {...store} />
      )}
    </div>
  );
}
