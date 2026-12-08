import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")


def validate_identifier(value: str) -> str:
    if not IDENTIFIER_PATTERN.fullmatch(value):
        raise ValueError(
            f"Invalid identifier '{value}'. "
            "Use letters, numbers, and underscores; start with a letter."
        )
    return value


class OntologyModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class PropertyDefinition(OntologyModel):
    description: str = ""
    type: Literal[
        "string",
        "integer",
        "number",
        "boolean",
        "date",
        "datetime",
        "object",
        "array",
    ]
    required: bool = False
    enum: list[str | int | float | bool] | None = None


class EntityDefinition(OntologyModel):
    description: str
    properties: dict[str, PropertyDefinition] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_property_names(self):
        for property_name in self.properties:
            validate_identifier(property_name)
        return self


class RelationshipDefinition(OntologyModel):
    source: str
    relation: str
    target: str
    description: str = ""
    cardinality: Literal[
        "one-to-one",
        "one-to-many",
        "many-to-one",
        "many-to-many",
    ] = "many-to-many"

    @model_validator(mode="after")
    def validate_identifiers(self):
        validate_identifier(self.source)
        validate_identifier(self.relation)
        validate_identifier(self.target)
        return self


class OntologyDefinition(OntologyModel):
    name: str
    description: str
    version: str
    entities: dict[str, EntityDefinition]
    relationships: list[RelationshipDefinition] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_ontology(self):
        if not self.entities:
            raise ValueError("An ontology must define at least one entity.")

        for entity_name in self.entities:
            validate_identifier(entity_name)

        seen_relationships = set()

        for relationship in self.relationships:
            if relationship.source not in self.entities:
                raise ValueError(f"Unknown source entity: {relationship.source}")

            if relationship.target not in self.entities:
                raise ValueError(f"Unknown target entity: {relationship.target}")

            relationship_key = (
                relationship.source,
                relationship.relation,
                relationship.target,
            )

            if relationship_key in seen_relationships:
                raise ValueError(f"Duplicate relationship: {relationship_key}")

            seen_relationships.add(relationship_key)

        return self
