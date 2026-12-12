from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

from business_ontology.semantic import SemanticQueryEngine


class SearchRequest(BaseModel):
    """Validated request body for business instance searches."""

    model_config = ConfigDict(extra="forbid")

    entity_type: str | None = None
    filters: dict[str, Any] = Field(default_factory=dict)
    match: Literal["exact", "contains"] = "exact"


def create_app(query_engine: SemanticQueryEngine) -> FastAPI:
    """Create a read-only REST API for an ontology-backed business graph."""

    app = FastAPI(
        title="Business Ontology Layer API",
        description=(
            "A REST API for exploring validated business ontologies, "
            "instances, relationships, and semantic business context."
        ),
        version="0.1.0",
    )

    graph = query_engine.business_graph

    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, str]:
        return {
            "status": "healthy",
            "ontology": graph.ontology.name,
            "version": graph.ontology.version,
        }

    @app.get("/api/v1/ontology", tags=["Ontology"])
    def get_ontology() -> dict[str, Any]:
        return graph.ontology.model_dump(mode="json")

    @app.get("/api/v1/entities", tags=["Ontology"])
    def list_entities() -> list[dict[str, Any]]:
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
            for name, definition in graph.ontology.entities.items()
        ]

    @app.get("/api/v1/relationships", tags=["Ontology"])
    def list_relationships() -> list[dict[str, Any]]:
        return [
            relationship.model_dump(mode="json")
            for relationship in graph.ontology.relationships
        ]

    @app.get("/api/v1/instances", tags=["Instances"])
    def list_instances(
        entity_type: str | None = Query(default=None),
    ) -> list[dict[str, Any]]:
        if entity_type is not None and entity_type not in graph.ontology.entities:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown entity type: {entity_type}",
            )

        return graph.list_instances(entity_type)

    @app.get("/api/v1/instances/{instance_id}", tags=["Instances"])
    def get_instance(instance_id: str) -> dict[str, Any]:
        try:
            return graph.get_instance(instance_id)
        except KeyError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc).strip("'"),
            ) from exc

    @app.post("/api/v1/instances/search", tags=["Search"])
    def search_instances(request: SearchRequest) -> list[dict[str, Any]]:
        try:
            return query_engine.search_instances(
                entity_type=request.entity_type,
                filters=request.filters,
                match=request.match,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/v1/paths", tags=["Graph"])
    def find_path(
        source_id: str,
        target_id: str,
        direction: Literal["outgoing", "incoming", "both"] = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        try:
            return query_engine.find_path(
                source_id=source_id,
                target_id=target_id,
                direction=direction,
                relation=relation,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc).strip("'"),
            ) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get(
        "/api/v1/instances/{instance_id}/traverse",
        tags=["Graph"],
    )
    def traverse_graph(
        instance_id: str,
        max_depth: int = Query(default=2, ge=0),
        direction: Literal["outgoing", "incoming", "both"] = "both",
        relation: str | None = None,
    ) -> dict[str, Any]:
        try:
            return query_engine.traverse(
                start_id=instance_id,
                max_depth=max_depth,
                direction=direction,
                relation=relation,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc).strip("'"),
            ) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get(
        "/api/v1/instances/{instance_id}/context",
        tags=["Graph"],
    )
    def get_business_context(
        instance_id: str,
        max_depth: int = Query(default=2, ge=0),
        direction: Literal["outgoing", "incoming", "both"] = "both",
    ) -> dict[str, Any]:
        try:
            return query_engine.get_business_context(
                instance_id=instance_id,
                max_depth=max_depth,
                direction=direction,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc).strip("'"),
            ) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    return app
