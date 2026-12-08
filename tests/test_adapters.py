import pytest

from business_ontology.adapters import BusinessData, BusinessDataAdapter


def test_business_data_has_empty_defaults():
    first = BusinessData()
    second = BusinessData()

    first.instances.append({"entity_type": "Customer"})

    assert len(first.instances) == 1
    assert second.instances == []
    assert second.relationships == []


def test_adapter_contract_requires_load_implementation():
    with pytest.raises(TypeError, match="abstract"):
        BusinessDataAdapter()


def test_custom_adapter_implements_contract():
    class ExampleAdapter(BusinessDataAdapter):
        def load(self) -> BusinessData:
            return BusinessData(
                instances=[
                    {
                        "entity_type": "Customer",
                        "properties": {
                            "id": "C001",
                            "name": "Alice",
                        },
                    }
                ]
            )

    adapter = ExampleAdapter()
    result = adapter.load()

    assert isinstance(result, BusinessData)
    assert len(result.instances) == 1
    assert result.instances[0]["properties"]["id"] == "C001"


def test_yaml_adapter_loads_ecommerce_data():
    from business_ontology.adapters import YamlAdapter

    result = YamlAdapter("examples/ecommerce/instances.yaml").load()

    assert len(result.instances) == 4
    assert len(result.relationships) > 0
    assert result.instances[0]["entity_type"] == "Customer"


def test_yaml_adapter_rejects_invalid_root(tmp_path):
    from business_ontology.adapters import YamlAdapter

    data_file = tmp_path / "invalid.yaml"
    data_file.write_text("- invalid\n", encoding="utf-8")

    with pytest.raises(ValueError, match="mapping at its root"):
        YamlAdapter(data_file).load()


def test_yaml_adapter_rejects_unknown_sections(tmp_path):
    from business_ontology.adapters import YamlAdapter

    data_file = tmp_path / "invalid.yaml"
    data_file.write_text("customers: []\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Unknown business data sections"):
        YamlAdapter(data_file).load()


def test_yaml_adapter_rejects_invalid_instance(tmp_path):
    from business_ontology.adapters import YamlAdapter

    data_file = tmp_path / "invalid.yaml"
    data_file.write_text(
        "instances:\n  - entity_type: Customer\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="entity_type.*properties"):
        YamlAdapter(data_file).load()
