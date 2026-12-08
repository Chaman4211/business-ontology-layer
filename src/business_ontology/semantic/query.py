from collections import deque
from typing import Any

import networkx as nx

from business_ontology.graph import BusinessGraph


class SemanticQueryEngine:
    """Deterministic semantic queries over a validated business graph."""

    def __init__(self, business_graph: BusinessGraph) -> None:
        self.business_graph = business_graph

    def search_instances(
        self,
        entity_type: str | None = None,
        filters: dict[str, Any] | None = None,
        match: str = "exact",
    ) -> list[dict[str, Any]]:
        """Search instances using exact or case-insensitive substring matches."""
        ontology = self.business_graph.ontology

        if entity_type is not None and entity_type not in ontology.entities:
            raise ValueError(f"Unknown entity type: {entity_type}")

        if match not in {"exact", "contains"}:
            raise ValueError("match must be 'exact' or 'contains'.")

        filters = filters or {}

        if entity_type is not None:
            allowed_properties = ontology.entities[entity_type].properties
            unknown = set(filters) - set(allowed_properties)

            if unknown:
                raise ValueError(
                    f"Unknown search properties for {entity_type}: {sorted(unknown)}"
                )

        results = []

        for instance in self.business_graph.list_instances(entity_type):
            properties = instance["properties"]
            matched = True

            for property_name, expected in filters.items():
                actual = properties.get(property_name)

                if match == "exact":
                    if actual != expected:
                        matched = False
                        break
                elif (
                    not isinstance(actual, str)
                    or not isinstance(expected, str)
                    or expected.casefold() not in actual.casefold()
                ):
                    matched = False
                    break

            if matched:
                results.append(instance)

        return results

    def _get_edges(
        self,
        source: str,
        target: str,
        relation: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return relationship metadata between two connected nodes."""
        graph = self.business_graph.graph
        edges = []

        if graph.has_edge(source, target):
            for data in graph.get_edge_data(source, target).values():
                if relation is None or data["relation"] == relation:
                    edges.append(
                        {
                            "source": source,
                            "relation": data["relation"],
                            "target": target,
                        }
                    )

        return edges

    def find_path(
        self,
        source_id: str,
        target_id: str,
        direction: str = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        """Find a shortest relationship path between two instances."""
        graph = self.business_graph.graph

        if source_id not in graph:
            raise KeyError(f"Source instance not found: {source_id}")

        if target_id not in graph:
            raise KeyError(f"Target instance not found: {target_id}")

        if direction not in {"outgoing", "incoming", "both"}:
            raise ValueError("direction must be 'outgoing', 'incoming', or 'both'.")

        if direction == "both":
            search_graph = graph.to_undirected()
        elif direction == "incoming":
            search_graph = graph.reverse(copy=False)
        else:
            search_graph = graph

        if relation is not None:
            filtered_graph = (
                nx.MultiGraph() if direction == "both" else nx.MultiDiGraph()
            )
            filtered_graph.add_nodes_from(search_graph.nodes(data=True))

            for source, target, key, data in search_graph.edges(
                keys=True,
                data=True,
            ):
                if data["relation"] == relation:
                    filtered_graph.add_edge(
                        source,
                        target,
                        key=key,
                        **data,
                    )

            search_graph = filtered_graph

        try:
            node_path = nx.shortest_path(
                search_graph,
                source=source_id,
                target=target_id,
            )
        except nx.NetworkXNoPath:
            return {
                "found": False,
                "nodes": [],
                "relationships": [],
            }

        relationships = []

        for source, target in zip(node_path, node_path[1:], strict=False):
            edges = self._get_edges(source, target, relation)

            if not edges and direction == "both":
                edges = self._get_edges(target, source, relation)

            if direction == "incoming":
                edges = self._get_edges(target, source, relation)

            if not edges:
                raise RuntimeError(
                    f"Could not resolve relationship between {source} and {target}."
                )

            relationships.append(edges[0])

        return {
            "found": True,
            "nodes": [
                self.business_graph.get_instance(node_id) for node_id in node_path
            ],
            "relationships": relationships,
        }

    def traverse(
        self,
        start_id: str,
        max_depth: int = 2,
        direction: str = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        """Explore connected instances using bounded breadth-first traversal."""
        graph = self.business_graph.graph

        if start_id not in graph:
            raise KeyError(f"Instance not found: {start_id}")

        if max_depth < 0:
            raise ValueError("max_depth must be zero or greater.")

        if direction not in {"outgoing", "incoming", "both"}:
            raise ValueError("direction must be 'outgoing', 'incoming', or 'both'.")

        visited = {start_id: 0}
        queue = deque([start_id])
        relationships = []

        while queue:
            current = queue.popleft()
            current_depth = visited[current]

            if current_depth >= max_depth:
                continue

            neighbors = self.business_graph.get_neighbors(
                current,
                relation=relation,
                direction=direction,
            )

            for neighbor in neighbors:
                neighbor_id = neighbor["instance"]["id"]

                edge = (
                    {
                        "source": current,
                        "relation": neighbor["relation"],
                        "target": neighbor_id,
                    }
                    if neighbor["direction"] == "outgoing"
                    else {
                        "source": neighbor_id,
                        "relation": neighbor["relation"],
                        "target": current,
                    }
                )

                if edge not in relationships:
                    relationships.append(edge)

                if neighbor_id not in visited:
                    visited[neighbor_id] = current_depth + 1
                    queue.append(neighbor_id)

        return {
            "root": self.business_graph.get_instance(start_id),
            "nodes": [
                {
                    "depth": depth,
                    "instance": self.business_graph.get_instance(node_id),
                }
                for node_id, depth in visited.items()
                if node_id != start_id
            ],
            "relationships": relationships,
        }

    def get_business_context(
        self,
        instance_id: str,
        max_depth: int = 2,
        direction: str = "both",
    ) -> dict[str, Any]:
        """Build a structured business context package for an AI agent."""
        traversal = self.traverse(
            start_id=instance_id,
            max_depth=max_depth,
            direction=direction,
        )

        root = traversal["root"]

        return {
            "ontology": {
                "name": self.business_graph.ontology.name,
                "version": self.business_graph.ontology.version,
            },
            "focus": root,
            "connected_entities": traversal["nodes"],
            "relationships": traversal["relationships"],
            "summary": {
                "entity_type": root["entity_type"],
                "instance_id": root["instance_id"],
                "connected_entity_count": len(traversal["nodes"]),
                "relationship_count": len(traversal["relationships"]),
                "depth": max(
                    (item["depth"] for item in traversal["nodes"]),
                    default=0,
                ),
            },
        }
