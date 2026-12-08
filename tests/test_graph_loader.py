import pytest

from business_ontology.graph.loader import load_business_graph

ONTOLOGY_PATH = "examples/ecommerce/ontology.yaml"
DATA_PATH = "examples/ecommerce/instances.yaml"


def test_load_business_graph():
    graph = load_business_graph(ONTOLOGY_PATH, DATA_PATH)

    assert len(graph.list_instances()) == 4
    assert graph.get_instance("Customer:C001")["properties"]["name"] == ("Alice Smith")
    assert graph.get_instance("Order:O001")["properties"]["status"] == ("confirmed")


def test_load_business_graph_relationships():
    graph = load_business_graph(ONTOLOGY_PATH, DATA_PATH)

    neighbors = graph.get_neighbors("Customer:C001")

    assert len(neighbors) == 1
    assert neighbors[0]["relation"] == "places"
    assert neighbors[0]["instance"]["id"] == "Order:O001"


def test_reject_invalid_data_root(tmp_path):
    data_file = tmp_path / "invalid.yaml"
    data_file.write_text("- invalid\n", encoding="utf-8")

    with pytest.raises(ValueError, match="mapping at its root"):
        load_business_graph(ONTOLOGY_PATH, data_file)


def test_reject_invalid_instances_section(tmp_path):
    data_file = tmp_path / "invalid.yaml"
    data_file.write_text("instances: invalid\n", encoding="utf-8")

    with pytest.raises(ValueError, match="'instances' must be a list"):
        load_business_graph(ONTOLOGY_PATH, data_file)
