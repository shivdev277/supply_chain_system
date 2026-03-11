"""
Dependency graph builder — constructs a directed NetworkX graph where each
node is a package and each edge represents a dependency relationship.
Used by the risk engine to propagate and aggregate risk scores upstream.
"""

import networkx as nx
from typing import List
from app.models.dependency import Dependency


class DependencyGraphBuilder:
    def __init__(self) -> None:
        self.graph: nx.DiGraph = nx.DiGraph()

    def build(self, dependencies: List[Dependency]) -> nx.DiGraph:
        """
        Build the dependency graph from a list of Dependency ORM records.
        Edge direction: dependent → dependency (A depends on B).
        """
        for dep in dependencies:
            self.graph.add_edge(
                dep.dependent.name,
                dep.dependency_name,
                ecosystem=dep.ecosystem,
                version_constraint=dep.version_constraint,
            )
        return self.graph

    def get_downstream_dependents(self, package_name: str) -> List[str]:
        """
        Returns all packages that directly or transitively depend on `package_name`.
        Reversed edges: B → (who depends on B).
        """
        reversed_graph = self.graph.reverse(copy=True)
        if package_name not in reversed_graph:
            return []
        return list(nx.descendants(reversed_graph, package_name))

    def get_blast_radius(self, package_name: str) -> int:
        """Number of packages impacted if `package_name` is compromised."""
        return len(self.get_downstream_dependents(package_name))

    def centrality_scores(self) -> dict[str, float]:
        """
        Compute betweenness centrality — high-centrality packages are
        critical chokepoints in the supply chain.
        """
        return nx.betweenness_centrality(self.graph)
