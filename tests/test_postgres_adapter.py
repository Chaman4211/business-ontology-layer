import json

import psycopg
import pytest

from business_ontology.adapters import PostgresAdapter


class FakeCursor:
    def __init__(self, results):
        self.results = results
        self.current_query = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query):
        self.current_query = query

    def fetchall(self):
        return self.results.get(self.current_query, [])


class FakeConnection:
    def __init__(self, results):
        self.cursor_instance = FakeCursor(results)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def cursor(self):
        return self.cursor_instance


def mock_postgres(monkeypatch, results):
    def fake_connect(*args, **kwargs):
        assert kwargs["row_factory"] is not None
        return FakeConnection(results)

    monkeypatch.setattr(psycopg, "connect", fake_connect)


def test_postgres_adapter_loads_instances_and_relationships(monkeypatch):
    mock_postgres(
        monkeypatch,
        {
            "SELECT entities": [
                {
                    "entity_type": "Customer",
                    "properties": {"id": "C100", "name": "Postgres Customer"},
                }
            ],
            "SELECT relationships": [
                {
                    "source": "Customer:C100",
                    "relation": "places",
                    "target": "Order:O100",
                }
            ],
        },
    )

    adapter = PostgresAdapter(
        instances_query="SELECT entities",
        relationships_query="SELECT relationships",
        conninfo="postgresql://example",
    )

    result = adapter.load()

    assert len(result.instances) == 1
    assert result.instances[0]["entity_type"] == "Customer"
    assert result.instances[0]["properties"]["name"] == "Postgres Customer"
    assert result.relationships == [
        {
            "source": "Customer:C100",
            "relation": "places",
            "target": "Order:O100",
        }
    ]


def test_postgres_adapter_parses_json_string_properties(monkeypatch):
    mock_postgres(
        monkeypatch,
        {
            "SELECT entities": [
                {
                    "entity_type": "Customer",
                    "properties": json.dumps({"id": "C101", "name": "JSON Customer"}),
                }
            ]
        },
    )

    adapter = PostgresAdapter(instances_query="SELECT entities")
    result = adapter.load()

    assert result.instances[0]["properties"]["name"] == "JSON Customer"
    assert result.relationships == []


def test_postgres_adapter_rejects_missing_entity_columns(monkeypatch):
    mock_postgres(
        monkeypatch,
        {"SELECT entities": [{"wrong_column": "value"}]},
    )

    adapter = PostgresAdapter(instances_query="SELECT entities")

    with pytest.raises(ValueError, match="entity_type"):
        adapter.load()


def test_postgres_adapter_rejects_invalid_json_properties(monkeypatch):
    mock_postgres(
        monkeypatch,
        {
            "SELECT entities": [
                {"entity_type": "Customer", "properties": "{invalid json"}
            ]
        },
    )

    adapter = PostgresAdapter(instances_query="SELECT entities")

    with pytest.raises(ValueError, match="invalid JSON"):
        adapter.load()


def test_postgres_adapter_requires_instances_query():
    with pytest.raises(ValueError, match="instances_query"):
        PostgresAdapter(instances_query="  ")
