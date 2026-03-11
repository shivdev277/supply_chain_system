import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getTimeline } from "../services/api";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function Reports() {
  const [start, setStart] = useState("2026-01-01");
  const [end, setEnd] = useState("2026-03-10");

  const { data: timeline = [] } = useQuery({
    queryKey: ["timeline", start, end],
    queryFn: () => getTimeline(start, end),
  });

  return (
    <div>
      <h1>Scan Reports</h1>
      <div style={{ marginBottom: "1rem", display: "flex", gap: "1rem" }}>
        <label>
          From: <input type="date" value={start} onChange={(e) => setStart(e.target.value)} />
        </label>
        <label>
          To: <input type="date" value={end} onChange={(e) => setEnd(e.target.value)} />
        </label>
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <AreaChart data={timeline}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="day" />
          <YAxis />
          <Tooltip />
          <Area type="monotone" dataKey="count" stroke="#3498db" fill="#3498db33" name="Scans" />
          <Area type="monotone" dataKey="avg_risk" stroke="#e74c3c" fill="#e74c3c33" name="Avg Risk" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
