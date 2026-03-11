import React from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getAlerts, acknowledgeAlert } from "../services/api";

const SEVERITY_COLORS = {
  critical: "#c0392b",
  high: "#e67e22",
  medium: "#f1c40f",
  low: "#2ecc71",
  info: "#95a5a6",
};

export default function AlertPanel() {
  const queryClient = useQueryClient();
  const { data: alerts = [], isLoading } = useQuery({
    queryKey: ["alerts"],
    queryFn: () => getAlerts({ acknowledged: false }),
    refetchInterval: 30_000,
  });

  const ackMutation = useMutation({
    mutationFn: acknowledgeAlert,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["alerts"] }),
  });

  if (isLoading) return <p>Loading alerts…</p>;

  return (
    <table style={{ width: "100%", borderCollapse: "collapse" }}>
      <thead>
        <tr style={{ background: "#f5f5f5" }}>
          <th style={th}>Severity</th>
          <th style={th}>Package</th>
          <th style={th}>Version</th>
          <th style={th}>Score</th>
          <th style={th}>Title</th>
          <th style={th}>Action</th>
        </tr>
      </thead>
      <tbody>
        {alerts.map((a) => (
          <tr key={a.id} style={{ borderBottom: "1px solid #eee" }}>
            <td style={{ ...td, color: SEVERITY_COLORS[a.severity], fontWeight: "bold" }}>
              {a.severity.toUpperCase()}
            </td>
            <td style={td}>{a.package_id}</td>
            <td style={td}>{a.package_version}</td>
            <td style={td}>{a.risk_score.toFixed(2)}</td>
            <td style={td}>{a.title}</td>
            <td style={td}>
              <button onClick={() => ackMutation.mutate(a.id)}>Acknowledge</button>
            </td>
          </tr>
        ))}
        {alerts.length === 0 && (
          <tr><td colSpan={6} style={{ textAlign: "center", padding: "2rem", color: "#888" }}>
            No active alerts.
          </td></tr>
        )}
      </tbody>
    </table>
  );
}

const th = { padding: "8px 12px", textAlign: "left", borderBottom: "2px solid #ddd" };
const td = { padding: "8px 12px" };
