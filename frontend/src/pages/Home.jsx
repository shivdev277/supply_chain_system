import React from "react";
import { useQuery } from "@tanstack/react-query";
import { getSummary } from "../services/api";
import PackageTable from "../components/PackageTable";
import DependencyGraph from "../components/DependencyGraph";

export default function Home() {
  const { data: summary } = useQuery({ queryKey: ["summary"], queryFn: getSummary });

  return (
    <div>
      <h1>Dashboard</h1>
      {summary && (
        <div style={{ display: "flex", gap: "2rem", marginBottom: "2rem" }}>
          <StatCard label="Total Scans" value={summary.total_scans} />
          <StatCard label="High-Risk Scans" value={summary.high_risk_scans} color="#e74c3c" />
        </div>
      )}
      <PackageTable />
      <DependencyGraph />
    </div>
  );
}

function StatCard({ label, value, color = "#2ecc71" }) {
  return (
    <div style={{ padding: "1rem 2rem", border: "1px solid #ddd", borderRadius: 8 }}>
      <div style={{ fontSize: 28, fontWeight: "bold", color }}>{value ?? "—"}</div>
      <div style={{ color: "#888" }}>{label}</div>
    </div>
  );
}
