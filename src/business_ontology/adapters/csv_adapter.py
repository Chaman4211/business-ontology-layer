import csv
import json
from pathlib import Path
from typing import Any

from business_ontology.adapters.base import BusinessData, BusinessDataAdapter


class CsvAdapter(BusinessDataAdapter):
    """Load business entities and optional relationships from CSV files."""

    def __init__(
        self,
        source: str | Path,
        entity_type: str,
        property_mapping: dict[str, str] | None = None,
        property_types: dict[str, str] | None = None,
        relationships_source: str | Path | None = None,
        relationship_columns: dict[str, str] | None = None,
    ) -> None:
        if not entity_type.strip():
            raise ValueError("entity_type must be a non-empty string.")

        self.source = Path(source)
        self.entity_type = entity_type
        self.property_mapping = property_mapping
        self.property_types = property_types or {}
        self.relationships_source = (
            Path(relationships_source) if relationships_source is not None else None
        )
        self.relationship_columns = relationship_columns or {
            "source": "source",
            "relation": "relation",
            "target": "target",
        }

        if set(self.relationship_columns) != {"source", "relation", "target"}:
            raise ValueError(
                "relationship_columns must map source, relation, and target."
            )

    @staticmethod
    def _convert_value(value: str, property_type: str) -> Any:
        """Convert a CSV string to a configured property type."""
        if property_type == "string":
            return value

        if property_type == "integer":
            return int(value)

        if property_type == "number":
            return float(value)

        if property_type == "boolean":
            normalized = value.strip().lower()
            if normalized not in {"true", "false"}:
                raise ValueError(f"Invalid boolean CSV value: {value!r}")
            return normalized == "true"

        if property_type in {"object", "array"}:
            converted = json.loads(value)
            expected_type = dict if property_type == "object" else list
            if not isinstance(converted, expected_type):
                raise ValueError(f"CSV value must contain a JSON {property_type}.")
            return converted

        if property_type in {"date", "datetime"}:
            return value

        raise ValueError(f"Unsupported CSV property type: {property_type}")

    def _load_instances(self) -> list[dict[str, Any]]:
        with self.source.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("CSV file must contain a header row.")

            mapping = self.property_mapping or {
                column: column for column in reader.fieldnames
            }

            missing_columns = set(mapping.values()) - set(reader.fieldnames)
            if missing_columns:
                raise ValueError(
                    f"CSV file is missing mapped columns: {sorted(missing_columns)}"
                )

            unknown_types = set(self.property_types) - set(mapping)
            if unknown_types:
                raise ValueError(
                    "CSV property types reference unmapped properties: "
                    f"{sorted(unknown_types)}"
                )

            instances = []

            for row_number, row in enumerate(reader, start=2):
                properties = {}

                for property_name, column_name in mapping.items():
                    value = row.get(column_name)

                    if value is None:
                        raise ValueError(
                            f"CSV row {row_number} has an invalid column value."
                        )

                    if value == "":
                        continue

                    property_type = self.property_types.get(property_name, "string")

                    try:
                        properties[property_name] = self._convert_value(
                            value,
                            property_type,
                        )
                    except (ValueError, json.JSONDecodeError) as error:
                        raise ValueError(
                            f"Invalid value for property '{property_name}' "
                            f"at CSV row {row_number}: {value!r}"
                        ) from error

                instances.append(
                    {
                        "entity_type": self.entity_type,
                        "properties": properties,
                    }
                )

            return instances

    def _load_relationships(self) -> list[dict[str, str]]:
        if self.relationships_source is None:
            return []

        with self.relationships_source.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("Relationship CSV must contain a header row.")

            missing_columns = set(self.relationship_columns.values()) - set(
                reader.fieldnames
            )
            if missing_columns:
                raise ValueError(
                    f"Relationship CSV is missing columns: {sorted(missing_columns)}"
                )

            relationships = []

            for row_number, row in enumerate(reader, start=2):
                relationship = {
                    field: row[column]
                    for field, column in self.relationship_columns.items()
                    if row[column] is not None
                }

                if set(relationship) != {"source", "relation", "target"} or not all(
                    value.strip() for value in relationship.values()
                ):
                    raise ValueError(
                        f"Invalid relationship data at CSV row {row_number}."
                    )

                relationships.append(relationship)

            return relationships

    def load(self) -> BusinessData:
        """Load and return normalized CSV business data."""
        return BusinessData(
            instances=self._load_instances(),
            relationships=self._load_relationships(),
        )
