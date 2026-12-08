import argparse
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from business_ontology.graph.loader import load_business_graph
from business_ontology.mcp.server import create_mcp_server
from business_ontology.semantic.query import SemanticQueryEngine


def build_server(
    ontology_path: str | Path,
    data_path: str | Path,
) -> FastMCP:
    """Build an MCP server from user-provided ontology and data files."""

    graph = load_business_graph(ontology_path, data_path)
    query_engine = SemanticQueryEngine(graph)

    return create_mcp_server(query_engine)


def main(argv: list[str] | None = None) -> None:
    """Run the Business Ontology Layer MCP server."""

    parser = argparse.ArgumentParser(
        description="Run an MCP server for a validated business ontology graph."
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
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="MCP transport protocol (default: stdio).",
    )

    args = parser.parse_args(argv)

    server = build_server(args.ontology, args.data)
    server.run(transport=args.transport)


if __name__ == "__main__":
    main()
