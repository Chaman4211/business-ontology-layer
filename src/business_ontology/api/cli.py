import argparse
from pathlib import Path

import uvicorn
from fastapi import FastAPI

from business_ontology.api.app import create_app
from business_ontology.graph.loader import load_business_graph
from business_ontology.semantic.query import SemanticQueryEngine


def build_app(
    ontology_path: str | Path,
    data_path: str | Path,
) -> FastAPI:
    """Build a REST API application from ontology and business data files."""

    graph = load_business_graph(ontology_path, data_path)
    query_engine = SemanticQueryEngine(graph)

    return create_app(query_engine)


def main(argv: list[str] | None = None) -> None:
    """Run the Business Ontology Layer REST API."""

    parser = argparse.ArgumentParser(
        description="Run the Business Ontology Layer REST API."
    )

    parser.add_argument(
        "--ontology",
        required=True,
        help="Path to the ontology YAML file.",
    )

    parser.add_argument(
        "--data",
        required=True,
        help="Path to the business data YAML file.",
    )

    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host address (default: 127.0.0.1).",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port number (default: 8000).",
    )

    args = parser.parse_args(argv)

    app = build_app(args.ontology, args.data)
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
