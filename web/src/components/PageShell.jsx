import React from "react";

export default function PageShell({ eyebrow, title, subtitle, badge, filters, footer, children }) {
  return (
    <main className="main">
      <div className="topbar">
        <div>
          <p className="eyebrow">{eyebrow}</p>
          <h1>{title}</h1>
          {subtitle ? <p className="subtitle">{subtitle}</p> : null}
        </div>
        {badge ? (
          <div className="topbar-right">
            <span className="period-badge">{badge}</span>
          </div>
        ) : null}
      </div>
      {filters}
      {children}
      {footer ? <p className="footer-note">{footer}</p> : null}
    </main>
  );
}
