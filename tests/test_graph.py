import pytest

from business_ontology.graph import BusinessGraph
from business_ontology.ontology.loader import load_ontology


@pytest.fixture
def business_graph():
    ontology = load_ontology("examples/ecommerce/ontology.yaml")
    return BusinessGraph(ontology)


def test_add_and_retrieve_customer(business_graph):
    node_id = business_graph.add_instance(
        "Customer",
        {
            "id": "C001",
            "name": "Alice",
            "email": "alice@example.com",
        },
    )

    customer = business_graph.get_instance(node_id)

    assert node_id == "Customer:C001"
    assert customer["entity_type"] == "Customer"
    assert customer["properties"]["name"] == "Alice"


def test_reject_unknown_entity_type(business_graph):
    with pytest.raises(ValueError, match="Unknown entity type"):
        business_graph.add_instance("Employee", {"id": "E001"})


def test_reject_missing_required_property(business_graph):
    with pytest.raises(ValueError, match="Missing required property"):
        business_graph.add_instance(
            "Customer",
            {"id": "C001", "name": "Alice"},
        )


def test_reject_invalid_property_type(business_graph):
    with pytest.raises(ValueError, match="must have type"):
        business_graph.add_instance(
            "Product",
            {"id": "P001", "name": "Laptop", "price": "expensive"},
        )


def test_reject_invalid_enum_value(business_graph):
    with pytest.raises(ValueError, match="Invalid value"):
        business_graph.add_instance(
            "Order",
            {"id": "O001", "status": "processing"},
        )


def test_reject_unknown_property(business_graph):
    with pytest.raises(ValueError, match="Unknown properties"):
        business_graph.add_instance(
            "Customer",
            {
                "id": "C001",
                "name": "Alice",
                "email": "alice@example.com",
                "age": 25,
            },
        )


def test_reject_duplicate_instance(business_graph):
    customer = {"id": "C001", "name": "Alice", "email": "alice@example.com"}

    business_graph.add_instance("Customer", customer)

    with pytest.raises(ValueError, match="already exists"):
        business_graph.add_instance("Customer", customer)


def test_add_and_traverse_relationship(business_graph):
    customer_id = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    order_id = business_graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 150.0, "status": "confirmed"},
    )

    business_graph.add_relationship(customer_id, "places", order_id)

    neighbors = business_graph.get_neighbors(customer_id)

    assert len(neighbors) == 1
    assert neighbors[0]["relation"] == "places"
    assert neighbors[0]["instance"]["id"] == order_id


def test_reject_undefined_relationship(business_graph):
    customer_id = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    product_id = business_graph.add_instance(
        "Product",
        {"id": "P001", "name": "Laptop", "price": 1000.0},
    )

    with pytest.raises(ValueError, match="not defined"):
        business_graph.add_relationship(
            customer_id,
            "places",
            product_id,
        )


def test_reject_duplicate_relationship(business_graph):
    customer_id = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    order_id = business_graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 150.0, "status": "confirmed"},
    )

    business_graph.add_relationship(customer_id, "places", order_id)

    with pytest.raises(ValueError, match="already exists"):
        business_graph.add_relationship(customer_id, "places", order_id)


def test_one_to_many_allows_multiple_orders(business_graph):
    customer_id = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    first_order = business_graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 100.0},
    )
    second_order = business_graph.add_instance(
        "Order",
        {"id": "O002", "total_amount": 200.0},
    )

    business_graph.add_relationship(customer_id, "places", first_order)
    business_graph.add_relationship(customer_id, "places", second_order)

    assert len(business_graph.get_neighbors(customer_id, "places")) == 2


def test_one_to_many_rejects_second_customer_for_same_order(business_graph):
    first_customer = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    second_customer = business_graph.add_instance(
        "Customer",
        {"id": "C002", "name": "Bob", "email": "bob@example.com"},
    )
    order_id = business_graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 100.0},
    )

    business_graph.add_relationship(first_customer, "places", order_id)

    with pytest.raises(ValueError, match="Cardinality violation"):
        business_graph.add_relationship(second_customer, "places", order_id)


def test_list_instances_by_entity_type(business_graph):
    business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    business_graph.add_instance(
        "Product",
        {"id": "P001", "name": "Laptop", "price": 1000.0},
    )

    customers = business_graph.list_instances("Customer")

    assert len(customers) == 1
    assert customers[0]["id"] == "Customer:C001"


def test_get_incoming_neighbors(business_graph):
    customer_id = business_graph.add_instance(
        "Customer",
        {"id": "C001", "name": "Alice", "email": "alice@example.com"},
    )
    order_id = business_graph.add_instance(
        "Order",
        {"id": "O001", "total_amount": 150.0},
    )

    business_graph.add_relationship(customer_id, "places", order_id)

    neighbors = business_graph.get_neighbors(
        order_id,
        direction="incoming",
    )

    assert len(neighbors) == 1
    assert neighbors[0]["direction"] == "incoming"
    assert neighbors[0]["instance"]["id"] == customer_id
