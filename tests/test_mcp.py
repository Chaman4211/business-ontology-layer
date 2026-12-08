import asyncio

import pytest
from mcp.server.fastmcp.exceptions import ToolError

from business_ontology.graph import BusinessGraph
from business_ontology.mcp import create_mcp_server
from business_ontology.ontology.loader import load_ontology
from business_ontology.semantic import SemanticQueryEngine


@pytest.fixture
def mcp_manager():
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

    graph.add_relationship(customer, "places", order)
    graph.add_relationship(order, "contains", product)

    engine = SemanticQueryEngine(graph)
    server = create_mcp_server(engine)

    return server._tool_manager


def call_tool(manager, name, arguments=None):
    return asyncio.run(manager.call_tool(name, arguments or {}))


def test_registers_all_eight_tools(mcp_manager):
    tool_names = {tool.name for tool in mcp_manager.list_tools()}

    assert tool_names == {
        "get_ontology",
        "list_entities",
        "list_relationships",
        "get_instance",
        "search_instances",
        "find_path",
        "traverse_graph",
        "get_business_context",
    }


def test_get_ontology(mcp_manager):
    result = call_tool(mcp_manager, "get_ontology")

    assert result["name"] == "ecommerce"
    assert "Customer" in result["entities"]
    assert len(result["relationships"]) == 3


def test_list_entities(mcp_manager):
    result = call_tool(mcp_manager, "list_entities")

    entity_names = {entity["name"] for entity in result}

    assert entity_names == {"Customer", "Order", "Product", "Payment"}


def test_list_relationships(mcp_manager):
    result = call_tool(mcp_manager, "list_relationships")

    relationship_names = {item["relation"] for item in result}

    assert relationship_names == {"places", "contains", "has_payment"}


def test_get_instance(mcp_manager):
    result = call_tool(
        mcp_manager,
        "get_instance",
        {"instance_id": "Customer:C001"},
    )

    assert result["id"] == "Customer:C001"
    assert result["properties"]["name"] == "Alice Smith"


def test_search_instances(mcp_manager):
    result = call_tool(
        mcp_manager,
        "search_instances",
        {
            "entity_type": "Customer",
            "filters": {"name": "Alice"},
            "match": "contains",
        },
    )

    assert len(result) == 1
    assert result[0]["instance_id"] == "C001"


def test_find_path(mcp_manager):
    result = call_tool(
        mcp_manager,
        "find_path",
        {
            "source_id": "Customer:C001",
            "target_id": "Product:P001",
        },
    )

    assert result["found"] is True
    assert len(result["relationships"]) == 2


def test_traverse_graph(mcp_manager):
    result = call_tool(
        mcp_manager,
        "traverse_graph",
        {
            "start_id": "Customer:C001",
            "max_depth": 2,
        },
    )

    discovered = {item["instance"]["id"] for item in result["nodes"]}

    assert discovered == {"Order:O001", "Product:P001"}


def test_get_business_context(mcp_manager):
    result = call_tool(
        mcp_manager,
        "get_business_context",
        {"instance_id": "Customer:C001"},
    )

    assert result["ontology"]["name"] == "ecommerce"
    assert result["focus"]["id"] == "Customer:C001"
    assert result["summary"]["connected_entity_count"] == 2


def test_get_instance_rejects_unknown_instance(mcp_manager):
    with pytest.raises(ToolError, match="not found"):
        call_tool(
            mcp_manager,
            "get_instance",
            {"instance_id": "Customer:C999"},
        )
