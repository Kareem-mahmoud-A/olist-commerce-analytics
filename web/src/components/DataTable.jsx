import React from "react";

/* A table that is honest on narrow screens: it scrolls, and it says so.
   The shell carries the fade at the right edge and the hint line, so a reader
   never sees a column cut off without a sign that more is there. */
export default function DataTable({ columns, rows, emptyLabel = "No rows." }) {
  if (!rows.length) return <div className="empty">{emptyLabel}</div>;
  return (
    <div className="table-shell">
      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column.key} style={column.align ? { textAlign: column.align } : undefined}>
                  {column.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={row.id ?? index}>
                {columns.map((column) => (
                  <td key={column.key} style={column.align ? { textAlign: column.align } : undefined}>
                    {column.render ? column.render(row) : row[column.key]}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="table-hint">Scroll the table sideways for the remaining columns.</p>
    </div>
  );
}
