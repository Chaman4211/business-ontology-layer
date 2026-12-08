from datetime import date, datetime
from typing import Any

import networkx as nx

from business_ontology.ontology.models import OntologyDefinition


class BusinessGraph:
    """Validated business-instance graph backed by NetworkX."""

    def __init__(self, ontology: OntologyDefinition) -> None:
        self.ontology = ontology
        self.graph = nx.MultiDiGraph(
            ontology=ontology.name,
            ontology_version=ontology.version,
        )

    @staticmethod
    def _matches_type(value: Any, property_type: str) -> bool:
        if property_type == "string":
            return isinstance(value, str)

        if property_type == "integer":
            return isinstance(value, int) and not isinstance(value, bool)

        if property_type == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool)

        if property_type == "boolean":
            return isinstance(value, bool)

        if property_type == "date":
            if isinstance(value, datetime):
                return False
            if isinstance(value, date):
                return True
            if isinstance(value, str):
                try:
                    date.fromisoformat(value)
                    return True
                except ValueError:
                    return False
            return False

        if property_type == "datetime":
            if isinstance(value, datetime):
                return True
            if isinstance(value, str):
                try:
                    datetime.fromisoformat(value)
                    return True
                except ValueError:
                    return False
            return False

        if property_type == "object":
            return isinstance(value, dict)

        if property_type == "array":
            return isinstance(value, list)

        return False

    def _validate_properties(
        self,
        entity_type: str,
        properties: dict[str, Any],
    ) -> None:
        if entity_type not in self.ontology.entities:
            raise ValueError(f"Unknown entity type: {entity_type}")

        definition = self.ontology.entities[entity_type]
        unknown = set(properties) - set(definition.properties)

        if unknown:
            raise ValueError(f"Unknown properties for {entity_type}: {sorted(unknown)}")

        for name, property_definition in definition.properties.items():
            if property_definition.required and name not in properties:
                raise ValueError(
                    f"Missing required property '{name}' for {entity_type}"
                )

        for name, value in properties.items():
            property_definition = definition.properties[name]

            if not self._matches_type(value, property_definition.type):
                raise ValueError(
                    f"Property '{name}' on {entity_type} must have type "
                    f"'{property_definition.type}'"
                )

            if (
                property_definition.enum is not None
                and value not in property_definition.enum
            ):
                raise ValueError(
                    f"Invalid value for '{name}' on {entity_type}: {value!r}. "
                    f"Allowed values: {property_definition.enum}"
                )

    def add_instance(
        self,
        entity_type: str,
        properties: dict[str, Any],
    ) -> str:
        """Validate and add an entity instance; return its graph node ID."""
        if not isinstance(properties, dict):
            raise ValueError("Instance properties must be a dictionary.")

        self._validate_properties(entity_type, properties)

        instance_id = properties.get("id")
        if not isinstance(instance_id, str) or not instance_id.strip():
            raise ValueError(
                f"{entity_type} instances require a non-empty string 'id'."
            )

        node_id = f"{entity_type}:{instance_id}"

        if node_id in self.graph:
            raise ValueError(f"Instance already exists: {node_id}")

        self.graph.add_node(
            node_id,
            entity_type=entity_type,
            instance_id=instance_id,
            properties=dict(properties),
        )

        return node_id

    def get_instance(self, node_id: str) -> dict[str, Any]:
        """Return a business instance and its properties."""
        if node_id not in self.graph:
            raise KeyError(f"Instance not found: {node_id}")

        data = self.graph.nodes[node_id]

        return {
            "id": node_id,
            "entity_type": data["entity_type"],
            "instance_id": data["instance_id"],
            "properties": dict(data["properties"]),
        }

    def list_instances(
        self,
        entity_type: str | None = None,
    ) -> list[dict[str, Any]]:
        """List all instances, optionally filtered by entity type."""
        instances = []

        for node_id, data in self.graph.nodes(data=True):
            if entity_type is not None and data["entity_type"] != entity_type:
                continue

            instances.append(self.get_instance(node_id))

        return instances

    def add_relationship(
        self,
        source_id: str,
        relation: str,
        target_id: str,
    ) -> None:
        """Add a relationship after validating its ontology definition."""
        if source_id not in self.graph:
            raise KeyError(f"Source instance not found: {source_id}")

        if target_id not in self.graph:
            raise KeyError(f"Target instance not found: {target_id}")

        source_type = self.graph.nodes[source_id]["entity_type"]
        target_type = self.graph.nodes[target_id]["entity_type"]

        definitions = [
            item
            for item in self.ontology.relationships
            if item.source == source_type
            and item.relation == relation
            and item.target == target_type
        ]

        if not definitions:
            raise ValueError(
                f"Relationship '{relation}' from {source_type} "
                f"to {target_type} is not defined in the ontology."
            )

        definition = definitions[0]

        if self.graph.has_edge(source_id, target_id, key=relation):
            raise ValueError(
                f"Relationship already exists: {source_id} -[{relation}]-> {target_id}"
            )

        cardinality = definition.cardinality

        outgoing = [
            data
            for _, _, _, data in self.graph.out_edges(
                source_id,
                keys=True,
                data=True,
            )
            if data["relation"] == relation
        ]

        incoming = [
            data
            for _, _, _, data in self.graph.in_edges(
                target_id,
                keys=True,
                data=True,
            )
            if data["relation"] == relation
        ]

        if cardinality in {"one-to-one", "many-to-one"} and outgoing:
            raise ValueError(
                f"Cardinality violation: {source_id} can have only one "
                f"outgoing '{relation}' relationship."
            )

        if cardinality in {"one-to-one", "one-to-many"} and incoming:
            raise ValueError(
                f"Cardinality violation: {target_id} can have only one "
                f"incoming '{relation}' relationship."
            )

        self.graph.add_edge(
            source_id,
            target_id,
            key=relation,
            relation=relation,
            description=definition.description,
            cardinality=cardinality,
        )

    def get_neighbors(
        self,
        node_id: str,
        relation: str | None = None,
        direction: str = "outgoing",
    ) -> list[dict[str, Any]]:
        """Return connected instances and relationship names."""
        if node_id not in self.graph:
            raise KeyError(f"Instance not found: {node_id}")

        if direction not in {"outgoing", "incoming", "both"}:
            raise ValueError("direction must be 'outgoing', 'incoming', or 'both'.")

        edges = []

        if direction in {"outgoing", "both"}:
            edges.extend(
                (node_id, target, data)
                for _, target, _, data in self.graph.out_edges(
                    node_id,
                    keys=True,
                    data=True,
                )
            )

        if direction in {"incoming", "both"}:
            edges.extend(
                (source, node_id, data)
                for source, _, _, data in self.graph.in_edges(
                    node_id,
                    keys=True,
                    data=True,
                )
            )

        results = []

        for source, target, data in edges:
            if relation is not None and data["relation"] != relation:
                continue

            neighbor_id = target if source == node_id else source

            results.append(
                {
                    "relation": data["relation"],
                    "direction": ("outgoing" if source == node_id else "incoming"),
                    "instance": self.get_instance(neighbor_id),
                }
            )

        return results
