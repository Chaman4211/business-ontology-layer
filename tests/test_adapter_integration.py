import pytest

from business_ontology.adapters import BusinessData, BusinessDataAdapter
from business_ontology.graph.engine import BusinessGraph
from business_ontology.ontology.loader import load_ontology

ONTOLOGY_PATH = "examples/ecommerce/ontology.yaml"


class InMemoryAdapter(BusinessDataAdapter):
    """Provide business data without depending on a file."""

    def __init__(self, data: BusinessData) -> None:
        self.data = data

    def load(self) -> BusinessData:
        return self.data


def test_adapter_data_can_populate_business_graph():
    ontology = load_ontology(ONTOLOGY_PATH)
    adapter = InMemoryAdapter(
        BusinessData(
            instances=[
                {
                    "entity_type": "Customer",
                    "properties": {
                        "id": "C100",
                        "name": "Test Customer",
                        "email": "test@example.com",
                    },
                }
            ]
        )
    )

    graph = BusinessGraph(ontology)

    for instance in adapter.load().instances:
        graph.add_instance(instance["entity_type"], instance["properties"])

    customer = graph.get_instance("Customer:C100")

    assert customer["properties"]["name"] == "Test Customer"


def test_graph_rejects_invalid_adapter_data():
    ontology = load_ontology(ONTOLOGY_PATH)
    adapter = InMemoryAdapter(
        BusinessData(
            instances=[
                {
                    "entity_type": "UnknownEntity",
                    "properties": {"id": "X001"},
                }
            ]
        )
    )

    graph = BusinessGraph(ontology)

    with pytest.raises(ValueError, match="Unknown entity type"):
        for instance in adapter.load().instances:
            graph.add_instance(instance["entity_type"], instance["properties"])


def test_json_adapter_builds_business_graph(tmp_path):
    import json

    from business_ontology.adapters import JsonAdapter
    from business_ontology.graph.loader import load_business_graph_from_adapter

    source = tmp_path / "customers.json"
    source.write_text(
        json.dumps(
            {
                "instances": [
                    {
                        "entity_type": "Customer",
                        "properties": {
                            "id": "C200",
                            "name": "JSON Customer",
                            "email": "json@example.com",
                        },
                    }
                ],
                "relationships": [],
            }
        ),
        encoding="utf-8",
    )

    graph = load_business_graph_from_adapter(
        ONTOLOGY_PATH,
        JsonAdapter(source),
    )

    assert graph.get_instance("Customer:C200")["properties"]["name"] == (
        "JSON Customer"
    )


def test_csv_adapter_builds_business_graph(tmp_path):
    from business_ontology.adapters import CsvAdapter
    from business_ontology.graph.loader import load_business_graph_from_adapter

    source = tmp_path / "customers.csv"
    source.write_text(
        "id,name,email\nC300,CSV Customer,csv@example.com\n",
        encoding="utf-8",
    )

    graph = load_business_graph_from_adapter(
        ONTOLOGY_PATH,
        CsvAdapter(source, entity_type="Customer"),
    )

    assert graph.get_instance("Customer:C300")["properties"]["email"] == (
        "csv@example.com"
    )


def test_postgres_adapter_builds_business_graph(monkeypatch):
    import psycopg

    from business_ontology.adapters import PostgresAdapter
    from business_ontology.graph.loader import load_business_graph_from_adapter

    class FakeCursor:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, query):
            self.query = query

        def fetchall(self):
            if self.query == "SELECT entities":
                return [
                    {
                        "entity_type": "Customer",
                        "properties": {
                            "id": "C400",
                            "name": "PostgreSQL Customer",
                            "email": "postgres@example.com",
                        },
                    }
                ]
            return []

    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def cursor(self):
            return FakeCursor()

    monkeypatch.setattr(
        psycopg,
        "connect",
        lambda *args, **kwargs: FakeConnection(),
    )

    adapter = PostgresAdapter(
        instances_query="SELECT entities",
        conninfo="postgresql://example",
    )

    graph = load_business_graph_from_adapter(ONTOLOGY_PATH, adapter)

    customer = graph.get_instance("Customer:C400")

    assert customer["properties"]["name"] == "PostgreSQL Customer"
    assert customer["properties"]["email"] == "postgres@example.com"
