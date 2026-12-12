from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from business_ontology.api import create_app
from business_ontology.graph import load_business_graph
from business_ontology.semantic import SemanticQueryEngine

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY_PATH = ROOT / "examples" / "ecommerce" / "ontology.yaml"
DATA_PATH = ROOT / "examples" / "ecommerce" / "instances.yaml"


@pytest.fixture
def client() -> TestClient:
    graph = load_business_graph(ONTOLOGY_PATH, DATA_PATH)
    query_engine = SemanticQueryEngine(graph)
    app = create_app(query_engine)

    return TestClient(app)


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "ontology": "ecommerce",
        "version": "1.0.0",
    }


def test_get_ontology(client: TestClient) -> None:
    response = client.get("/api/v1/ontology")

    assert response.status_code == 200
    assert response.json()["name"] == "ecommerce"
    assert "Customer" in response.json()["entities"]


def test_list_entities(client: TestClient) -> None:
    response = client.get("/api/v1/entities")

    assert response.status_code == 200
    assert len(response.json()) == 4
    assert response.json()[0]["name"] == "Customer"


def test_list_relationships(client: TestClient) -> None:
    response = client.get("/api/v1/relationships")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_list_all_instances(client: TestClient) -> None:
    response = client.get("/api/v1/instances")

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_list_instances_by_entity_type(client: TestClient) -> None:
    response = client.get("/api/v1/instances", params={"entity_type": "Customer"})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["instance_id"] == "C001"


def test_list_instances_rejects_unknown_entity(client: TestClient) -> None:
    response = client.get("/api/v1/instances", params={"entity_type": "Employee"})

    assert response.status_code == 400
    assert "Unknown entity type" in response.json()["detail"]


def test_get_instance(client: TestClient) -> None:
    response = client.get("/api/v1/instances/Customer:C001")

    assert response.status_code == 200
    assert response.json()["properties"]["name"] == "Alice Smith"


def test_get_missing_instance(client: TestClient) -> None:
    response = client.get("/api/v1/instances/Customer:C999")

    assert response.status_code == 404


def test_search_instances_exact_match(client: TestClient) -> None:
    response = client.post(
        "/api/v1/instances/search",
        json={
            "entity_type": "Customer",
            "filters": {"name": "Alice Smith"},
            "match": "exact",
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_instances_contains_match(client: TestClient) -> None:
    response = client.post(
        "/api/v1/instances/search",
        json={
            "entity_type": "Customer",
            "filters": {"name": "alice"},
            "match": "contains",
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_search_rejects_unknown_property(client: TestClient) -> None:
    response = client.post(
        "/api/v1/instances/search",
        json={
            "entity_type": "Customer",
            "filters": {"unknown_property": "value"},
        },
    )

    assert response.status_code == 400


def test_search_rejects_invalid_match(client: TestClient) -> None:
    response = client.post(
        "/api/v1/instances/search",
        json={
            "entity_type": "Customer",
            "filters": {},
            "match": "partial",
        },
    )

    assert response.status_code == 422


def test_find_path(client: TestClient) -> None:
    response = client.get(
        "/api/v1/paths",
        params={
            "source_id": "Customer:C001",
            "target_id": "Product:P001",
        },
    )

    assert response.status_code == 200
    assert response.json()["found"] is True
    assert len(response.json()["nodes"]) == 3


def test_find_path_with_missing_instance(client: TestClient) -> None:
    response = client.get(
        "/api/v1/paths",
        params={
            "source_id": "Customer:C999",
            "target_id": "Product:P001",
        },
    )

    assert response.status_code == 404


def test_traverse_graph(client: TestClient) -> None:
    response = client.get(
        "/api/v1/instances/Customer:C001/traverse",
        params={"max_depth": 2},
    )

    assert response.status_code == 200
    assert response.json()["root"]["instance_id"] == "C001"
    assert len(response.json()["nodes"]) == 3


def test_traverse_rejects_negative_depth(client: TestClient) -> None:
    response = client.get(
        "/api/v1/instances/Customer:C001/traverse",
        params={"max_depth": -1},
    )

    assert response.status_code == 422


def test_business_context(client: TestClient) -> None:
    response = client.get("/api/v1/instances/Customer:C001/context")

    assert response.status_code == 200
    assert response.json()["ontology"]["name"] == "ecommerce"
    assert response.json()["summary"]["connected_entity_count"] == 3


def test_context_for_missing_instance(client: TestClient) -> None:
    response = client.get("/api/v1/instances/Customer:C999/context")

    assert response.status_code == 404


def test_search_rejects_unknown_entity(client: TestClient) -> None:
    response = client.post(
        "/api/v1/instances/search",
        json={
            "entity_type": "Employee",
            "filters": {},
        },
    )

    assert response.status_code == 400


def test_path_rejects_invalid_direction(client: TestClient) -> None:
    response = client.get(
        "/api/v1/paths",
        params={
            "source_id": "Customer:C001",
            "target_id": "Product:P001",
            "direction": "sideways",
        },
    )

    assert response.status_code == 422
