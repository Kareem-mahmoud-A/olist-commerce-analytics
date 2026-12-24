import React from "react";

/* A ranked bar list. Used where a chart library's category axis would add
   nothing: the label, the bar and the value in one row, readable at any width. */
export default function BarList({ rows, valueFormat, shareFormat }) {
  const max = Math.max(...rows.map((row) => row.value), 1);
  return (
    <ul className="barlist">
      {rows.map((row) => (
        <li key={row.label}>
          <span className="barlist-label" title={row.label}>{row.label}</span>
          <span className="barlist-track">
            <span className="barlist-fill" style={{ width: `${(100 * row.value) / max}%` }} />
          </span>
          <span className="barlist-value">{valueFormat(row.value)}</span>
          {shareFormat ? <span className="barlist-share">{shareFormat(row.share)}</span> : null}
        </li>
      ))}
    </ul>
  );
}
