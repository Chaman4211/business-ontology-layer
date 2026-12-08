import json

import pytest

from business_ontology.adapters import CsvAdapter, JsonAdapter


def test_json_adapter_loads_normalized_data(tmp_path):
    data = {
        "instances": [
            {
                "entity_type": "Customer",
                "properties": {"id": "C001", "name": "Alice"},
            }
        ],
        "relationships": [
            {
                "source": "Customer:C001",
                "relation": "places",
                "target": "Order:O001",
            }
        ],
    }
    source = tmp_path / "business.json"
    source.write_text(json.dumps(data), encoding="utf-8")

    result = JsonAdapter(source).load()

    assert result.instances == data["instances"]
    assert result.relationships == data["relationships"]


def test_json_adapter_rejects_invalid_structure(tmp_path):
    source = tmp_path / "invalid.json"
    source.write_text('{"customers": []}', encoding="utf-8")

    with pytest.raises(ValueError, match="Unknown business data sections"):
        JsonAdapter(source).load()


def test_csv_adapter_loads_entity_rows(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text(
        "id,customer_name,age\nC001,Alice,30\nC002,Bob,25\n",
        encoding="utf-8",
    )

    result = CsvAdapter(
        source,
        entity_type="Customer",
        property_mapping={
            "id": "id",
            "name": "customer_name",
            "age": "age",
        },
        property_types={"age": "integer"},
    ).load()

    assert len(result.instances) == 2
    assert result.instances[0]["entity_type"] == "Customer"
    assert result.instances[0]["properties"] == {
        "id": "C001",
        "name": "Alice",
        "age": 30,
    }


def test_csv_adapter_loads_relationships(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("id\nC001\n", encoding="utf-8")

    relationships = tmp_path / "relationships.csv"
    relationships.write_text(
        "from_id,relationship,to_id\nCustomer:C001,places,Order:O001\n",
        encoding="utf-8",
    )

    result = CsvAdapter(
        source,
        entity_type="Customer",
        relationships_source=relationships,
        relationship_columns={
            "source": "from_id",
            "relation": "relationship",
            "target": "to_id",
        },
    ).load()

    assert result.relationships == [
        {
            "source": "Customer:C001",
            "relation": "places",
            "target": "Order:O001",
        }
    ]


def test_csv_adapter_rejects_missing_mapped_column(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("id,name\nC001,Alice\n", encoding="utf-8")

    adapter = CsvAdapter(
        source,
        entity_type="Customer",
        property_mapping={"email": "email_address"},
    )

    with pytest.raises(ValueError, match="missing mapped columns"):
        adapter.load()


def test_csv_adapter_rejects_invalid_integer(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("id,age\nC001,not-a-number\n", encoding="utf-8")

    adapter = CsvAdapter(
        source,
        entity_type="Customer",
        property_types={"age": "integer"},
    )

    with pytest.raises(ValueError, match="Invalid value for property 'age'"):
        adapter.load()


def test_csv_adapter_rejects_invalid_boolean(tmp_path):
    source = tmp_path / "customers.csv"
    source.write_text("id,active\nC001,yes\n", encoding="utf-8")

    adapter = CsvAdapter(
        source,
        entity_type="Customer",
        property_types={"active": "boolean"},
    )

    with pytest.raises(ValueError, match="Invalid value for property 'active'"):
        adapter.load()
