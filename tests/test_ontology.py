import pytest
from pydantic import ValidationError

from business_ontology.ontology.loader import load_ontology
from business_ontology.ontology.models import OntologyDefinition

ONTOLOGY_PATH = "examples/ecommerce/ontology.yaml"


def test_load_ecommerce_ontology():
    ontology = load_ontology(ONTOLOGY_PATH)

    assert ontology.name == "ecommerce"
    assert ontology.version == "1.0.0"
    assert len(ontology.entities) == 4
    assert len(ontology.relationships) == 3


def test_entity_properties_are_loaded():
    ontology = load_ontology(ONTOLOGY_PATH)

    customer = ontology.entities["Customer"]

    assert customer.properties["id"].type == "string"
    assert customer.properties["id"].required is True
    assert customer.properties["email"].required is True


def test_relationships_reference_existing_entities():
    ontology = load_ontology(ONTOLOGY_PATH)

    for relationship in ontology.relationships:
        assert relationship.source in ontology.entities
        assert relationship.target in ontology.entities


def test_invalid_relationship_source_is_rejected():
    data = {
        "name": "invalid",
        "description": "Invalid ontology",
        "version": "1.0.0",
        "entities": {"Customer": {"description": "A customer"}},
        "relationships": [
            {
                "source": "Unknown",
                "relation": "places",
                "target": "Customer",
            }
        ],
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)


def test_invalid_relationship_target_is_rejected():
    data = {
        "name": "invalid",
        "description": "Invalid ontology",
        "version": "1.0.0",
        "entities": {"Customer": {"description": "A customer"}},
        "relationships": [
            {
                "source": "Customer",
                "relation": "places",
                "target": "Unknown",
            }
        ],
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)


def test_duplicate_relationships_are_rejected():
    data = {
        "name": "invalid",
        "description": "Invalid ontology",
        "version": "1.0.0",
        "entities": {
            "Customer": {"description": "A customer"},
            "Order": {"description": "An order"},
        },
        "relationships": [
            {
                "source": "Customer",
                "relation": "places",
                "target": "Order",
            },
            {
                "source": "Customer",
                "relation": "places",
                "target": "Order",
            },
        ],
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)


def test_empty_ontology_is_rejected():
    data = {
        "name": "empty",
        "description": "Empty ontology",
        "version": "1.0.0",
        "entities": {},
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)


def test_invalid_identifier_is_rejected():
    data = {
        "name": "invalid",
        "description": "Invalid ontology",
        "version": "1.0.0",
        "entities": {"Customer Account": {"description": "A customer account"}},
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)


def test_unknown_model_fields_are_rejected():
    data = {
        "name": "invalid",
        "description": "Invalid ontology",
        "version": "1.0.0",
        "unexpected_field": "not allowed",
        "entities": {"Customer": {"description": "A customer"}},
    }

    with pytest.raises(ValidationError):
        OntologyDefinition.model_validate(data)
