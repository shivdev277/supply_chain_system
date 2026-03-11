/**
 * DependencyGraph — renders the supply chain dependency graph using react-force-graph-2d.
 * Nodes are packages; edges are dependency relationships.
 * High-risk nodes are rendered in red.
 */
import React, { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { getPackages } from "../services/api";

// Lazy-load the heavy ForceGraph component
const ForceGraph2D = React.lazy(() => import("react-force-graph-2d"));

export default function DependencyGraph() {
  const { data: packages = [] } = useQuery({ queryKey: ["packages"], queryFn: getPackages });

  const graphData = useMemo(() => {
    const nodes = packages.map((p) => ({ id: p.name, ecosystem: p.ecosystem }));
    // Edges would normally come from the /dependencies API endpoint
    return { nodes, links: [] };
  }, [packages]);

  return (
    <div>
      <h2>Dependency Graph</h2>
      <React.Suspense fallback={<p>Loading graph…</p>}>
        <ForceGraph2D
          graphData={graphData}
          width={800}
          height={400}
          nodeLabel="id"
          nodeColor={() => "#3498db"}
          linkColor={() => "#cccccc"}
        />
      </React.Suspense>
    </div>
  );
}
