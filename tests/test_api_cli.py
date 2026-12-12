from pathlib import Path

import pytest
from fastapi import FastAPI

from business_ontology.api import cli
from business_ontology.api.app import create_app
from business_ontology.graph.loader import load_business_graph
from business_ontology.semantic.query import SemanticQueryEngine

ONTOLOGY_PATH = Path("examples/ecommerce/ontology.yaml")
DATA_PATH = Path("examples/ecommerce/instances.yaml")


def test_build_app() -> None:
    app = cli.build_app(ONTOLOGY_PATH, DATA_PATH)

    assert isinstance(app, FastAPI)
    assert app.title == "Business Ontology Layer API"


def test_build_app_exposes_health_endpoint() -> None:
    app = cli.build_app(ONTOLOGY_PATH, DATA_PATH)

    assert any(route.path == "/health" for route in app.routes)


def test_main_starts_uvicorn(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    def fake_run(app: FastAPI, host: str, port: int) -> None:
        captured["app"] = app
        captured["host"] = host
        captured["port"] = port

    monkeypatch.setattr(cli.uvicorn, "run", fake_run)

    cli.main(
        [
            "--ontology",
            str(ONTOLOGY_PATH),
            "--data",
            str(DATA_PATH),
            "--host",
            "0.0.0.0",
            "--port",
            "9000",
        ]
    )

    assert isinstance(captured["app"], FastAPI)
    assert captured["host"] == "0.0.0.0"
    assert captured["port"] == 9000


def test_main_uses_default_host_and_port(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_run(app: FastAPI, host: str, port: int) -> None:
        captured["host"] = host
        captured["port"] = port

    monkeypatch.setattr(cli.uvicorn, "run", fake_run)

    cli.main(
        [
            "--ontology",
            str(ONTOLOGY_PATH),
            "--data",
            str(DATA_PATH),
        ]
    )

    assert captured["host"] == "127.0.0.1"
    assert captured["port"] == 8000


def test_build_app_uses_loaded_graph(monkeypatch: pytest.MonkeyPatch) -> None:
    graph = load_business_graph(ONTOLOGY_PATH, DATA_PATH)
    captured: dict[str, object] = {}

    def fake_create_app(query_engine: SemanticQueryEngine) -> FastAPI:
        captured["query_engine"] = query_engine
        return create_app(query_engine)

    monkeypatch.setattr(cli, "load_business_graph", lambda *_: graph)
    monkeypatch.setattr(cli, "create_app", fake_create_app)

    app = cli.build_app(ONTOLOGY_PATH, DATA_PATH)

    assert isinstance(app, FastAPI)
    assert isinstance(captured["query_engine"], SemanticQueryEngine)
    assert captured["query_engine"].business_graph is graph
