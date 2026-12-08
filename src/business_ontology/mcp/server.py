from typing import Any

from mcp.server.fastmcp import FastMCP

from business_ontology.semantic import SemanticQueryEngine


def create_mcp_server(query_engine: SemanticQueryEngine) -> FastMCP:
    """Create an MCP server exposing an ontology-backed business graph."""

    server = FastMCP(
        name="business-ontology-layer",
        instructions=(
            "Explore a validated business ontology and its knowledge graph. "
            "Use the available tools to inspect entities, search instances, "
            "discover relationships, and retrieve connected business context. "
            "All tools are read-only."
        ),
    )

    @server.tool(
        description=(
            "Return the complete ontology schema, including entities and relationships."
        )
    )
    def get_ontology() -> dict[str, Any]:
        return query_engine.business_graph.ontology.model_dump(mode="json")

    @server.tool(description="List all entity types and their property definitions.")
    def list_entities() -> list[dict[str, Any]]:
        ontology = query_engine.business_graph.ontology

        return [
            {
                "name": name,
                "description": definition.description,
                "properties": {
                    property_name: property_definition.model_dump(mode="json")
                    for property_name, property_definition in (
                        definition.properties.items()
                    )
                },
            }
            for name, definition in ontology.entities.items()
        ]

    @server.tool(description="List all relationship definitions in the ontology.")
    def list_relationships() -> list[dict[str, Any]]:
        ontology = query_engine.business_graph.ontology
        return [
            relationship.model_dump(mode="json")
            for relationship in ontology.relationships
        ]

    @server.tool(
        description=(
            "Retrieve one business instance using its graph ID, such as Customer:C001."
        )
    )
    def get_instance(instance_id: str) -> dict[str, Any]:
        return query_engine.business_graph.get_instance(instance_id)

    @server.tool(
        description=(
            "Search business instances by entity type and property filters. "
            "Use exact matching or case-insensitive substring matching."
        )
    )
    def search_instances(
        entity_type: str | None = None,
        filters: dict[str, Any] | None = None,
        match: str = "exact",
    ) -> list[dict[str, Any]]:
        return query_engine.search_instances(
            entity_type=entity_type,
            filters=filters,
            match=match,
        )

    @server.tool(
        description=(
            "Find the shortest relationship path between two business instances."
        )
    )
    def find_path(
        source_id: str,
        target_id: str,
        direction: str = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        return query_engine.find_path(
            source_id=source_id,
            target_id=target_id,
            direction=direction,
            relation=relation,
        )

    @server.tool(
        description=(
            "Explore connected business instances up to a specified graph depth."
        )
    )
    def traverse_graph(
        start_id: str,
        max_depth: int = 2,
        direction: str = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        return query_engine.traverse(
            start_id=start_id,
            max_depth=max_depth,
            direction=direction,
            relation=relation,
        )

    @server.tool(
        description=(
            "Build a structured business context package around one instance "
            "for an AI agent."
        )
    )
    def get_business_context(
        instance_id: str,
        max_depth: int = 2,
        direction: str = "both",
    ) -> dict[str, Any]:
        return query_engine.get_business_context(
            instance_id=instance_id,
            max_depth=max_depth,
            direction=direction,
        )

    return server
