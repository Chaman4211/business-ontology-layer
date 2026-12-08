from pathlib import Path

from business_ontology.adapters import BusinessDataAdapter, YamlAdapter
from business_ontology.graph.engine import BusinessGraph
from business_ontology.ontology.loader import load_ontology


def load_business_graph_from_adapter(
    ontology_path: str | Path,
    adapter: BusinessDataAdapter,
) -> BusinessGraph:
    """Build a validated business graph using any supported data adapter."""

    ontology = load_ontology(ontology_path)
    business_data = adapter.load()

    graph = BusinessGraph(ontology)

    for instance in business_data.instances:
        graph.add_instance(
            instance["entity_type"],
            instance["properties"],
        )

    for relationship in business_data.relationships:
        graph.add_relationship(
            relationship["source"],
            relationship["relation"],
            relationship["target"],
        )

    return graph


def load_business_graph(
    ontology_path: str | Path,
    data_path: str | Path,
) -> BusinessGraph:
    """Load an ontology and YAML business data into a validated graph."""

    return load_business_graph_from_adapter(
        ontology_path,
        YamlAdapter(data_path),
    )
