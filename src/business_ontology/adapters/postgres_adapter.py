import json
from typing import Any

from business_ontology.adapters.base import (
    BusinessData,
    BusinessDataAdapter,
    normalize_business_data,
)


class PostgresAdapter(BusinessDataAdapter):
    """Load normalized business data from a PostgreSQL database."""

    def __init__(
        self,
        instances_query: str,
        relationships_query: str | None = None,
        conninfo: str | None = None,
        connect_kwargs: dict[str, Any] | None = None,
    ) -> None:
        if not isinstance(instances_query, str) or not instances_query.strip():
            raise ValueError("instances_query must be a non-empty SQL query.")

        if relationships_query is not None and (
            not isinstance(relationships_query, str) or not relationships_query.strip()
        ):
            raise ValueError("relationships_query must be a non-empty SQL query.")

        self.instances_query = instances_query
        self.relationships_query = relationships_query
        self.conninfo = conninfo
        self.connect_kwargs = connect_kwargs or {}

    def load(self) -> BusinessData:
        """Execute configured queries and return normalized business data."""
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise ImportError(
                "PostgreSQL support requires the optional dependency. "
                'Install it with: pip install "business-ontology-layer[postgres]"'
            ) from exc

        raw_instances = []
        raw_relationships = []

        with psycopg.connect(
            self.conninfo,
            row_factory=dict_row,
            **self.connect_kwargs,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(self.instances_query)

                for row in cursor.fetchall():
                    try:
                        entity_type = row["entity_type"]
                        properties = row["properties"]
                    except (KeyError, TypeError) as exc:
                        raise ValueError(
                            "Entity query rows must contain "
                            "'entity_type' and 'properties' columns."
                        ) from exc

                    if isinstance(properties, str):
                        try:
                            properties = json.loads(properties)
                        except json.JSONDecodeError as exc:
                            raise ValueError(
                                "Entity properties contain invalid JSON."
                            ) from exc

                    raw_instances.append(
                        {
                            "entity_type": entity_type,
                            "properties": properties,
                        }
                    )

                if self.relationships_query is not None:
                    cursor.execute(self.relationships_query)

                    for row in cursor.fetchall():
                        try:
                            raw_relationships.append(
                                {
                                    "source": row["source"],
                                    "relation": row["relation"],
                                    "target": row["target"],
                                }
                            )
                        except (KeyError, TypeError) as exc:
                            raise ValueError(
                                "Relationship query rows must contain "
                                "'source', 'relation', and 'target' columns."
                            ) from exc

        return normalize_business_data(
            {
                "instances": raw_instances,
                "relationships": raw_relationships,
            }
        )
