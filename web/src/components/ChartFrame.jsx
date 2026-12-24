/* Every chart renders through this frame. It owns the plot margins and the
   axis defaults, so a tick label can never be clipped by the card: the frame
   reserves the space, and the axes use the same numbers everywhere. */
import React from "react";

export const CHART_MARGIN = { top: 6, right: 14, bottom: 6, left: 4 };
export const X_AXIS_HEIGHT = 28;
export const TICK = { fill: "var(--muted)", fontSize: 11 };

export const axisX = {
  tick: TICK,
  tickMargin: 10,
  height: X_AXIS_HEIGHT,
  axisLine: false,
  tickLine: false,
  interval: "preserveStartEnd",
};

export const axisY = {
  tick: TICK,
  tickMargin: 8,
  width: 52,
  axisLine: false,
  tickLine: false,
};

export const gridProps = { stroke: "var(--grid)", vertical: false };

export default function ChartFrame({ title, note, height = 260, children, aside }) {
  const auto = height === "auto";
  return (
    <section className="chart-card">
      <div className="chart-head">
        <h3 className="chart-title">{title}</h3>
        {note ? <p className="chart-note">{note}</p> : null}
      </div>
      <div className={auto ? "chart-body chart-body-auto" : "chart-body"}
           style={auto ? undefined : { height }}>
        {children}
      </div>
      {aside ? <div className="chart-note" style={{ marginTop: 8 }}>{aside}</div> : null}
    </section>
  );
}
