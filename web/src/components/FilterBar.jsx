import React, { useEffect, useRef, useState } from "react";
import { monthLabel } from "../lib/format.js";

function MultiSelect({ label, options, value, onChange, allLabel }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    const onDoc = (event) => {
      if (ref.current && !ref.current.contains(event.target)) setOpen(false);
    };
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  const summary = value.length === 0 ? allLabel : value.length === 1 ? value[0] : `${value.length} selected`;

  return (
    <div className="field">
      <label>{label}</label>
      <div className="popover-wrap" ref={ref}>
        <button className="control" style={{ minWidth: 150, textAlign: "left" }}
                onClick={() => setOpen(!open)} aria-expanded={open}>
          {summary}
        </button>
        {open ? (
          <div className="popover" role="group" aria-label={label}>
            <button className="ghost" onClick={() => onChange([])}>Clear</button>
            {options.map((option) => (
              <label key={option}>
                <input type="checkbox" checked={value.includes(option)}
                       onChange={(event) => {
                         onChange(event.target.checked
                           ? [...value, option]
                           : value.filter((v) => v !== option));
                       }} />
                {option}
              </label>
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
}

export default function FilterBar({ meta, from, to, onFrom, onTo, states, onStates, categories, onCategories, note }) {
  return (
    <div className="filterbar">
      <div className="field">
        <label htmlFor="from">From</label>
        <select id="from" className="control" value={from} onChange={(e) => onFrom(e.target.value)}>
          {meta.months.map((m) => <option key={m} value={m}>{monthLabel(m)}</option>)}
        </select>
      </div>
      <div className="field">
        <label htmlFor="to">To</label>
        <select id="to" className="control" value={to} onChange={(e) => onTo(e.target.value)}>
          {meta.months.map((m) => <option key={m} value={m}>{monthLabel(m)}</option>)}
        </select>
      </div>
      <MultiSelect label="Customer state" options={meta.states} value={states}
                   onChange={onStates} allLabel="All states" />
      <MultiSelect label="Product category" options={meta.categories.slice(0, 40)} value={categories}
                   onChange={onCategories} allLabel="All categories" />
      {note ? <span className="filter-note">{note}</span> : null}
    </div>
  );
}
