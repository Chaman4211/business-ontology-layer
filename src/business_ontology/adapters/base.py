from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class BusinessData:
    """Normalized business data returned by a data adapter."""

    instances: list[dict[str, Any]] = field(default_factory=list)
    relationships: list[dict[str, Any]] = field(default_factory=list)


def normalize_business_data(raw_data: Any) -> BusinessData:
    """Validate and normalize the common instances/relationships structure."""
    if not isinstance(raw_data, dict):
        raise ValueError("Business data must contain a mapping at its root.")

    unknown_keys = set(raw_data) - {"instances", "relationships"}
    if unknown_keys:
        raise ValueError(f"Unknown business data sections: {sorted(unknown_keys)}")

    instances = raw_data.get("instances", [])
    relationships = raw_data.get("relationships", [])

    if not isinstance(instances, list):
        raise ValueError("'instances' must be a list.")

    if not isinstance(relationships, list):
        raise ValueError("'relationships' must be a list.")

    validated_instances = []

    for index, instance in enumerate(instances):
        if not isinstance(instance, dict):
            raise ValueError(f"Instance at index {index} must be a mapping.")

        if set(instance) != {"entity_type", "properties"}:
            raise ValueError(
                f"Instance at index {index} must contain "
                "'entity_type' and 'properties'."
            )

        if not isinstance(instance["entity_type"], str):
            raise ValueError(f"Instance at index {index} has an invalid entity_type.")

        if not isinstance(instance["properties"], dict):
            raise ValueError(f"Instance at index {index} properties must be a mapping.")

        validated_instances.append(
            {
                "entity_type": instance["entity_type"],
                "properties": dict(instance["properties"]),
            }
        )

    validated_relationships = []

    for index, relationship in enumerate(relationships):
        if not isinstance(relationship, dict):
            raise ValueError(f"Relationship at index {index} must be a mapping.")

        if set(relationship) != {"source", "relation", "target"}:
            raise ValueError(
                f"Relationship at index {index} must contain "
                "'source', 'relation', and 'target'."
            )

        if not all(
            isinstance(relationship[field], str)
            for field in ("source", "relation", "target")
        ):
            raise ValueError(
                f"Relationship at index {index} fields must all be strings."
            )

        validated_relationships.append(dict(relationship))

    return BusinessData(
        instances=validated_instances,
        relationships=validated_relationships,
    )


class BusinessDataAdapter(ABC):
    """Common interface for business data source adapters."""

    @abstractmethod
    def load(self) -> BusinessData:
        """Load and return normalized business data."""
        raise NotImplementedError
