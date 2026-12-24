import React from "react";

export default function KpiCard({ label, value, hint, delta }) {
  const direction = !delta ? null : delta.startsWith("+") ? "up" : "down";
  return (
    <div className="kpi" title={hint || undefined}>
      <div className="kpi-label" style={hint ? { cursor: "help" } : undefined}>{label}</div>
      <div className="kpi-value">{value}</div>
      {delta ? <div className={`kpi-delta ${direction}`}>{delta}</div> : null}
    </div>
  );
}
