import React, { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getPackages, registerPackage, deletePackage } from "../services/api";

export default function PackageTable() {
  const queryClient = useQueryClient();
  const { data: packages = [], isLoading } = useQuery({
    queryKey: ["packages"],
    queryFn: getPackages,
  });

  const [form, setForm] = useState({ name: "", ecosystem: "pypi" });

  const addMutation = useMutation({
    mutationFn: registerPackage,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["packages"] });
      setForm({ name: "", ecosystem: "pypi" });
    },
  });

  const removeMutation = useMutation({
    mutationFn: deletePackage,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["packages"] }),
  });

  if (isLoading) return <p>Loading packages…</p>;

  return (
    <div style={{ marginBottom: "2rem" }}>
      <h2>Monitored Packages</h2>
      <form
        onSubmit={(e) => { e.preventDefault(); addMutation.mutate(form); }}
        style={{ marginBottom: "1rem", display: "flex", gap: "0.5rem" }}
      >
        <input
          placeholder="Package name"
          value={form.name}
          onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
          required
        />
        <select
          value={form.ecosystem}
          onChange={(e) => setForm((f) => ({ ...f, ecosystem: e.target.value }))}
        >
          {["pypi", "npm", "maven", "nuget", "rubygems"].map((eco) => (
            <option key={eco} value={eco}>{eco}</option>
          ))}
        </select>
        <button type="submit">+ Add</button>
      </form>

      <table style={{ width: "100%", borderCollapse: "collapse" }}>
        <thead>
          <tr style={{ background: "#f5f5f5" }}>
            <th style={th}>Name</th>
            <th style={th}>Ecosystem</th>
            <th style={th}>Version</th>
            <th style={th}></th>
          </tr>
        </thead>
        <tbody>
          {packages.map((p) => (
            <tr key={p.id} style={{ borderBottom: "1px solid #eee" }}>
              <td style={td}>{p.name}</td>
              <td style={td}>{p.ecosystem}</td>
              <td style={td}>{p.current_version ?? "—"}</td>
              <td style={td}>
                <button onClick={() => removeMutation.mutate(p.id)} style={{ color: "red" }}>
                  Remove
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const th = { padding: "8px 12px", textAlign: "left", borderBottom: "2px solid #ddd" };
const td = { padding: "8px 12px" };
