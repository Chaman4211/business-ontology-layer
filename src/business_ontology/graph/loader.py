from pathlib import Path

import yaml

from business_ontology.graph.engine import BusinessGraph
from business_ontology.ontology.loader import load_ontology


def load_business_graph(
    ontology_path: str | Path,
    data_path: str | Path,
) -> BusinessGraph:
    """Load an ontology and its business instances into a validated graph."""

    ontology = load_ontology(ontology_path)

    with Path(data_path).open("r", encoding="utf-8") as file:
        raw_data = yaml.safe_load(file)

    if not isinstance(raw_data, dict):
        raise ValueError("Business data YAML must contain a mapping at its root.")

    unknown_keys = set(raw_data) - {"instances", "relationships"}
    if unknown_keys:
        raise ValueError(f"Unknown business data sections: {sorted(unknown_keys)}")

    instances = raw_data.get("instances", [])
    relationships = raw_data.get("relationships", [])

    if not isinstance(instances, list):
        raise ValueError("'instances' must be a list.")

    if not isinstance(relationships, list):
        raise ValueError("'relationships' must be a list.")

    graph = BusinessGraph(ontology)

    for index, instance in enumerate(instances):
        if not isinstance(instance, dict):
            raise ValueError(f"Instance at index {index} must be a mapping.")

        if set(instance) != {"entity_type", "properties"}:
            raise ValueError(
                f"Instance at index {index} must contain "
                "'entity_type' and 'properties'."
            )

        entity_type = instance["entity_type"]
        properties = instance["properties"]

        if not isinstance(entity_type, str):
            raise ValueError(f"Instance at index {index} has an invalid entity_type.")

        if not isinstance(properties, dict):
            raise ValueError(f"Instance at index {index} properties must be a mapping.")

        graph.add_instance(entity_type, properties)

    for index, relationship in enumerate(relationships):
        if not isinstance(relationship, dict):
            raise ValueError(f"Relationship at index {index} must be a mapping.")

        if set(relationship) != {"source", "relation", "target"}:
            raise ValueError(
                f"Relationship at index {index} must contain "
                "'source', 'relation', and 'target'."
            )

        source = relationship["source"]
        relation = relationship["relation"]
        target = relationship["target"]

        if not all(isinstance(value, str) for value in (source, relation, target)):
            raise ValueError(
                f"Relationship at index {index} fields must all be strings."
            )

        graph.add_relationship(source, relation, target)

    return graph
