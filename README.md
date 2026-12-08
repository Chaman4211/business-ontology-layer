 <div align="center">

# Business Ontology Layer

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=25&duration=2800&pause=1000&color=2F81F7&center=true&vCenter=true&width=850&lines=Give+AI+Agents+a+Semantic+Understanding;Transform+Business+Data+into+Knowledge;Connect+Business+Knowledge+with+AI+Agents" alt="Animated project headline" />

**An open-source semantic foundation for AI-powered business systems.**

Transform business data into structured, validated, queryable knowledge that AI agents can understand and use through the Model Context Protocol (MCP).

<br/>

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![NetworkX](https://img.shields.io/badge/Graph-NetworkX-2E8B57?style=for-the-badge)](https://networkx.org/)
[![Pydantic](https://img.shields.io/badge/Validation-Pydantic-E92063?style=for-the-badge)](https://docs.pydantic.dev/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-8A2BE2?style=for-the-badge)](https://modelcontextprotocol.io/)

[![Tests](https://img.shields.io/badge/Tests-52_Passing-success?style=flat-square)](https://github.com/Chaman4211/business-ontology-layer)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/Chaman4211/business-ontology-layer?style=flat-square)](https://github.com/Chaman4211/business-ontology-layer/stargazers)
[![GitHub Issues](https://img.shields.io/github/issues/Chaman4211/business-ontology-layer?style=flat-square)](https://github.com/Chaman4211/business-ontology-layer/issues)

<br/>

**Define. Validate. Connect. Query.**

</div>

---

## Overview

AI agents can process large amounts of business data, but understanding the meaning behind that data is a different challenge.

A customer, an order, a payment, and a product are not just independent records. They represent business concepts connected through relationships, rules, and constraints.

**Business Ontology Layer** provides a reusable foundation for representing those concepts and relationships in a structured knowledge graph.

It brings together:

- **Ontology definitions** — Describe business entities, properties, and relationships.
- **Schema validation** — Validate business structures and data using Pydantic.
- **Knowledge graphs** — Represent business entities and relationships using NetworkX.
- **Data loading** — Load ontology definitions and business instances from YAML.
- **Semantic querying** — Search entities, discover paths, traverse relationships, and build business context.
- **MCP integration** — Expose structured business knowledge to AI agents through read-only MCP tools.

The framework is domain-independent. The included e-commerce example demonstrates one possible domain, but the same architecture can be used for other business environments.

## Why Business Ontology Layer?

Traditional business data systems often expose records through tables, APIs, or documents. AI agents need more than raw records: they need structured context about what those records represent and how they relate.

| Traditional data access | Business Ontology Layer |
|---|---|
| Isolated records | Connected business entities |
| Implicit relationships | Explicit relationships |
| Inconsistent structures | Validated ontology schemas |
| Application-specific queries | Reusable semantic queries |
| Raw data returned to agents | Structured business context |
| Custom integration per domain | Domain-independent architecture |

The goal is to provide a semantic layer between business data and AI agents.

## Key Features

### 1. Domain-Independent Ontologies

Define business domains using YAML ontology files rather than hardcoding domain-specific entities into the framework.

An ontology describes:

- Entity types
- Entity properties
- Property data types
- Required and optional fields
- Enumerated values
- Relationship definitions
- Relationship cardinality

### 2. Schema Validation

Pydantic validates ontology definitions and business structures.

The framework checks:

- Valid entity definitions
- Supported property types
- Required properties
- Property values and types
- Unknown properties
- Relationship endpoints
- Relationship definitions
- Identifier constraints

### 3. Business Knowledge Graph

The graph engine uses NetworkX `MultiDiGraph` to represent business instances and their relationships.

Capabilities include:

- Add business instances
- Retrieve individual instances
- List instances by entity type
- Create validated relationships
- Enforce relationship cardinality
- Discover connected neighbors
- Preserve ontology metadata

### 4. Generic Business Data Loader

Load ontology definitions and business data from YAML files.

The loader is not tied to the e-commerce example. It accepts different valid ontology and data definitions.

### 5. Semantic Query Engine

The semantic query engine provides reusable operations for exploring business knowledge:

| Operation | Purpose |
|---|---|
| `search_instances` | Search business instances by properties |
| `find_path` | Find paths between graph instances |
| `traverse` | Explore connected graph nodes |
| `get_business_context` | Build a structured context package around an instance |

### 6. MCP Integration

The framework exposes business knowledge through the Model Context Protocol.

An MCP-compatible AI application can discover and invoke tools to retrieve ontology information, inspect entities, search instances, explore relationships, and obtain business context.

### 7. Modular Architecture

The project separates ontology definitions, graph operations, semantic queries, data loading, MCP integration, and extension points into independent packages.

This makes the framework easier to extend without coupling the core implementation to one business domain.

---

## Architecture

<div align="center">

```mermaid
flowchart TB
    A["Business Data<br/>YAML / Structured Records"]
    B["Ontology Definitions<br/>Entities · Properties · Relationships"]
    C["Ontology Loader<br/>Pydantic Validation"]
    D["Business Graph<br/>NetworkX MultiDiGraph"]
    E["Semantic Query Engine"]
    F["MCP Server<br/>FastMCP"]
    G["AI Agents and MCP Clients"]

    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

</div>

### Architecture Components

| Component | Responsibility |
|---|---|
| Ontology | Defines business entities, properties, and relationships |
| Loader | Reads and validates YAML definitions and data |
| Graph | Stores business instances and connections |
| Semantic | Provides search, traversal, path discovery, and context |
| MCP | Exposes semantic operations as MCP tools |
| Adapters | Reserved extension point for external data integrations |
| API | Reserved extension point for HTTP API integration |

### Technology Stack

| Technology | Usage |
|---|---|
| Python 3.11+ | Core implementation |
| Pydantic | Schema and data validation |
| PyYAML | YAML parsing |
| NetworkX | Business knowledge graph |
| MCP SDK | AI-agent tool integration |
| FastAPI | Optional API extension |
| Pytest | Automated testing |
| Ruff | Linting and formatting |

---

## Project Structure

```text
business-ontology-layer/
│
├── examples/
│   └── ecommerce/
│       ├── ontology.yaml
│       └── instances.yaml
│
├── src/
│   └── business_ontology/
│       ├── __init__.py
│       │
│       ├── ontology/
│       │   ├── __init__.py
│       │   ├── models.py
│       │   └── loader.py
│       │
│       ├── graph/
│       │   ├── __init__.py
│       │   ├── engine.py
│       │   └── loader.py
│       │
│       ├── semantic/
│       │   ├── __init__.py
│       │   └── query.py
│       │
│       ├── mcp/
│       │   ├── __init__.py
│       │   ├── server.py
│       │   └── cli.py
│       │
│       ├── adapters/
│       │   └── __init__.py
│       │
│       └── api/
│           └── __init__.py
│
├── tests/
│   ├── test_ontology.py
│   ├── test_graph.py
│   ├── test_graph_loader.py
│   ├── test_semantic.py
│   ├── test_mcp.py
│   └── test_cli.py
│
├── .gitignore
├── LICENSE
├── README.md
└── pyproject.toml
```

---

## Getting Started

### Prerequisites

- Python 3.11 or newer
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Chaman4211/business-ontology-layer.git

cd business-ontology-layer
```

### 2. Create a virtual environment

Linux / macOS:

```bash
python3 -m venv .venv

source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv

.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

Install the framework in editable mode:

```bash
python -m pip install -e .
```

Install development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Install optional API dependencies:

```bash
python -m pip install -e ".[api]"
```

Install both optional groups:

```bash
python -m pip install -e ".[dev,api]"
```

---

## Example: E-commerce Domain

The repository includes a small e-commerce example to demonstrate how a business domain can be represented.

### Business entities

| Entity | Description |
|---|---|
| Customer | Represents a business customer |
| Order | Represents a customer order |
| Product | Represents a product |
| Payment | Represents a payment associated with an order |

### Business relationships

```mermaid
flowchart LR
    C["Customer"]
    O["Order"]
    P["Product"]
    PAY["Payment"]

    C -->|"places"| O
    O -->|"contains"| P
    O -->|"has_payment"| PAY
```

The example ontology and business instances are defined separately:

```text
examples/ecommerce/
├── ontology.yaml
└── instances.yaml
```

This separation allows the framework to load different business domains without changing its core graph implementation.

### Load an ontology

```python
from business_ontology.ontology import load_ontology

ontology = load_ontology("examples/ecommerce/ontology.yaml")

print(ontology.entities.keys())
```

### Load a business graph

```python
from business_ontology.graph import load_business_graph

graph = load_business_graph(
    ontology_path="examples/ecommerce/ontology.yaml",
    data_path="examples/ecommerce/instances.yaml",
)
```

### Query business context

```python
from business_ontology.semantic import SemanticQueryEngine

query_engine = SemanticQueryEngine(graph)

context = query_engine.get_business_context("Customer:C001")

print(context)
```

These examples use the included e-commerce data. Replace the ontology and instance files with your own valid business definitions and data to work with another domain.

---

## Model Context Protocol Integration

The MCP server exposes the semantic query engine through read-only tools.

### Run the MCP server

The project provides a command-line entry point:

```bash
business-ontology-mcp \
    --ontology examples/ecommerce/ontology.yaml \
    --data examples/ecommerce/instances.yaml \
    --transport stdio
```

### Supported transports

The CLI accepts the following transport options:

| Transport | Purpose |
|---|---|
| `stdio` | Local MCP client integration |
| `sse` | Server-Sent Events transport |
| `streamable-http` | HTTP-based MCP transport |

The real end-to-end integration test currently verifies the stdio transport.

### Available MCP tools

The server currently registers eight read-only tools:

| Tool | Description |
|---|---|
| `get_ontology` | Retrieve ontology information |
| `list_entities` | List available entity definitions |
| `list_relationships` | List defined business relationships |
| `get_instance` | Retrieve a business instance |
| `search_instances` | Search business instances |
| `find_path` | Discover a path between graph instances |
| `traverse_graph` | Explore connected graph instances |
| `get_business_context` | Build structured context around an instance |

### MCP client configuration

For an MCP client that supports local stdio servers, configure the command and arguments using the client's MCP configuration format.

Example command and arguments:

```json
{
  "command": "/absolute/path/to/business-ontology-layer/.venv/bin/business-ontology-mcp",
  "args": [
    "--ontology",
    "/absolute/path/to/business-ontology-layer/examples/ecommerce/ontology.yaml",
    "--data",
    "/absolute/path/to/business-ontology-layer/examples/ecommerce/instances.yaml",
    "--transport",
    "stdio"
  ]
}
```

Replace the example paths with the actual absolute paths on your machine.

---

## Use Your Own Business Domain

The framework is designed to work with different business domains.

To introduce a new domain:

1. Define your business entities.
2. Specify properties and their data types.
3. Define relationships between entities.
4. Prepare business instances in the supported YAML data structure.
5. Load the ontology and business graph.
6. Use the semantic query engine.
7. Expose the graph through the MCP server.

Possible application domains include:

- E-commerce
- Retail
- Supply chain
- Healthcare administration
- Banking operations
- Enterprise resource planning
- Customer relationship management

These are potential application areas, not prebuilt integrations.

---

## Testing and Code Quality

The project uses Pytest for automated testing and Ruff for code quality.

### Run the complete test suite

```bash
python -m pytest -q
```

### Run tests with coverage

```bash
python -m pytest --cov=business_ontology --cov-report=term-missing
```

### Run Ruff linting

```bash
ruff check .
```

### Check code formatting

```bash
ruff format --check .
```

### Format the project

```bash
ruff format .
```

### Current verification

The initial published implementation has passed:

| Verification | Result |
|---|---|
| Automated tests | 52 passed |
| Ruff linting | Passed |
| Ruff formatting | Passed |
| Git whitespace check | Passed |
| MCP stdio integration | Passed |

---

## Current Development Status

### Implemented

- [x] Pydantic ontology models
- [x] YAML ontology loader
- [x] Ontology definition validation
- [x] NetworkX business knowledge graph
- [x] Business instance validation
- [x] Relationship validation and cardinality
- [x] Generic YAML business data loader
- [x] Semantic instance search
- [x] Graph path discovery
- [x] Graph traversal
- [x] Business context generation
- [x] FastMCP server
- [x] Eight read-only MCP tools
- [x] MCP command-line interface
- [x] Stdio integration test
- [x] E-commerce example
- [x] Automated test suite

### Planned

- [ ] Common business data adapter interface
- [ ] YAML and JSON adapter implementations
- [ ] Relational database adapter
- [ ] External API data integration
- [ ] Ontology-to-source field mapping
- [ ] Expanded API integration
- [ ] More example business domains
- [ ] Advanced semantic query capabilities
- [ ] Improved documentation and integration guides

---

## Design Principles

**Domain independence**

The core framework should not depend on a specific industry or business application.

**Validation first**

Business structures and relationships should be validated before they become part of the knowledge graph.

**Modularity**

Ontology, graph, semantic, adapter, API, and MCP components should remain independently maintainable.

**Reusable semantics**

Business concepts and relationships should be accessible through a consistent semantic interface.

**AI-agent interoperability**

Business context should be exposed through standard interfaces such as MCP.

---

## Reference Projects

The project takes inspiration from the broader ecosystem of business ontologies, knowledge graphs, and agent interoperability.

- [ModernRelay](https://github.com/modernrelay/modernrelay)
- [NVIDIA Auto Ontology](https://github.com/NVIDIA/)

These projects are references and sources of architectural inspiration. Business Ontology Layer is an independent implementation.

---

## Roadmap

<div align="center">

```mermaid
flowchart LR
    A["Ontology<br/>Foundation"]
    B["Knowledge<br/>Graph"]
    C["Semantic<br/>Query Engine"]
    D["MCP<br/>Integration"]
    E["Data<br/>Adapters"]
    F["Production<br/>Integrations"]

    A --> B --> C --> D --> E --> F
```

</div>

The long-term direction is to provide a reusable semantic business layer that can connect heterogeneous business data sources with AI agents.

---

## Contributing

Contributions, ideas, bug reports, and feature requests are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Add or update tests.
5. Run the test suite and Ruff checks.
6. Open a pull request with a clear description.

For major changes, open an issue first to discuss the proposed design.

[Report a bug](https://github.com/Chaman4211/business-ontology-layer/issues) · [Request a feature](https://github.com/Chaman4211/business-ontology-layer/issues)

---

## License

This project is licensed under the [MIT License](LICENSE).

You are free to use, modify, and distribute the software under the terms of that license.

---

<div align="center">

### Give your AI agents business context, not just business data.

**Business Ontology Layer**

[GitHub Repository](https://github.com/Chaman4211/business-ontology-layer) · [Issues](https://github.com/Chaman4211/business-ontology-layer/issues) · [Contributions](https://github.com/Chaman4211/business-ontology-layer/pulls)

<sub>Built with Python, NetworkX, Pydantic, and MCP.</sub>

</div>
