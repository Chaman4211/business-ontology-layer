import pytest

from business_ontology.graph import BusinessGraph
from business_ontology.ontology.loader import load_ontology
from business_ontology.semantic import SemanticQueryEngine


@pytest.fixture
def query_engine():
    ontology = load_ontology("examples/ecommerce/ontology.yaml")
    graph = BusinessGraph(ontology)

    customer = graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice Smith", "email": "alice@example.com"},
    )
    order = graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 150.0, "status": "confirmed"},
    )
    product = graph.add_instance(
        "Product",
        {"id": "P001", "name": "Laptop", "price": 150.0},
    )
    payment = graph.add_instance(
        "Payment",
        {"id": "PAY001", "amount": 150.0, "method": "card"},
    )

    graph.add_relationship(customer, "places", order)
    graph.add_relationship(order, "contains", product)
    graph.add_relationship(order, "has_payment", payment)

    return SemanticQueryEngine(graph)


def test_search_instances_by_entity_type(query_engine):
    results = query_engine.search_instances(entity_type="Customer")

    assert len(results) == 1
    assert results[0]["instance_id"] == "C001"


def test_search_instances_with_exact_filter(query_engine):
    results = query_engine.search_instances(
        entity_type="Order",
        filters={"status": "confirmed"},
    )

    assert len(results) == 1
    assert results[0]["instance_id"] == "O001"


def test_search_instances_with_contains_filter(query_engine):
    results = query_engine.search_instances(
        entity_type="Customer",
        filters={"name": "alice"},
        match="contains",
    )

    assert len(results) == 1


def test_search_rejects_unknown_entity_type(query_engine):
    with pytest.raises(ValueError, match="Unknown entity type"):
        query_engine.search_instances(entity_type="Employee")


def test_search_rejects_unknown_property(query_engine):
    with pytest.raises(ValueError, match="Unknown search properties"):
        query_engine.search_instances(
            entity_type="Customer",
            filters={"unknown": "value"},
        )


def test_find_path_between_customer_and_product(query_engine):
    result = query_engine.find_path(
        "Customer:C001",
        "Product:P001",
    )

    assert result["found"] is True
    assert [node["id"] for node in result["nodes"]] == [
        "Customer:C001",
        "Order:O001",
        "Product:P001",
    ]
    assert [edge["relation"] for edge in result["relationships"]] == [
        "places",
        "contains",
    ]


def test_find_path_can_follow_incoming_relationships(query_engine):
    result = query_engine.find_path(
        "Product:P001",
        "Customer:C001",
        direction="incoming",
    )

    assert result["found"] is True
    assert len(result["relationships"]) == 2


def test_find_path_returns_not_found_for_disconnected_nodes(query_engine):
    graph = query_engine.business_graph
    graph.add_instance(
        "Customer",
        {"id": "C002", "name": "Bob", "email": "bob@example.com"},
    )

    result = query_engine.find_path(
        "Customer:C001",
        "Customer:C002",
    )

    assert result["found"] is False
    assert result["nodes"] == []


def test_find_path_can_filter_by_relationship(query_engine):
    result = query_engine.find_path(
        "Customer:C001",
        "Product:P001",
        relation="contains",
    )

    assert result["found"] is False


def test_traverse_respects_max_depth(query_engine):
    result = query_engine.traverse("Customer:C001", max_depth=1)

    assert len(result["nodes"]) == 1
    assert result["nodes"][0]["instance"]["id"] == "Order:O001"
    assert result["nodes"][0]["depth"] == 1


def test_traverse_discovers_multi_hop_entities(query_engine):
    result = query_engine.traverse("Customer:C001", max_depth=2)

    discovered = {item["instance"]["id"] for item in result["nodes"]}

    assert discovered == {"Order:O001", "Product:P001", "Payment:PAY001"}


def test_traverse_rejects_negative_depth(query_engine):
    with pytest.raises(ValueError, match="zero or greater"):
        query_engine.traverse("Customer:C001", max_depth=-1)


def test_get_business_context(query_engine):
    context = query_engine.get_business_context(
        "Customer:C001",
        max_depth=2,
    )

    assert context["ontology"]["name"] == "ecommerce"
    assert context["focus"]["id"] == "Customer:C001"
    assert context["summary"]["connected_entity_count"] == 3
    assert context["summary"]["relationship_count"] == 3
    assert context["summary"]["depth"] == 2
