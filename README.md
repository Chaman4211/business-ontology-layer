# Business Ontology Layer

\<p align="center">   \<strong>Give AI Agents a Semantic Understanding of Business.\</strong> \</p>

\<p align="center">   An open-source, domain-independent ontology and knowledge graph framework that transforms business data into structured, validated, queryable context for AI agents through the Model Context Protocol (MCP). \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python\&logoColor=white)" alt="Python 3.11+"/>   \<img src="[https://img.shields.io/badge/Knowledge_Graph-NetworkX-2E8B57](https://img.shields.io/badge/Knowledge_Graph-NetworkX-2E8B57)" alt="NetworkX"/>   \<img src="[https://img.shields.io/badge/Validation-Pydantic-E92063](https://img.shields.io/badge/Validation-Pydantic-E92063)" alt="Pydantic"/>   \<img src="[https://img.shields.io/badge/Protocol-MCP-8A2BE2](https://img.shields.io/badge/Protocol-MCP-8A2BE2)" alt="MCP"/>   \<img src="[https://img.shields.io/badge/Tests-52_Passing-success](https://img.shields.io/badge/Tests-52_Passing-success)" alt="Tests"/>   \<img src="[https://img.shields.io/badge/License-MIT-yellow](https://img.shields.io/badge/License-MIT-yellow)" alt="MIT License"/> \</p>

\<p align="center">
&#x20; \<em>Connecting Business Knowledge with AI Agents.\</em>
\</p>

---

## Overview

Traditional databases store business information in tables, records, and fields. However, AI agents need more than raw data to understand business operations.

They need to understand:

- What business entities represent.
- Which properties describe those entities.
- How different business entities relate to each other.
- Which relationships are valid.
- How to retrieve meaningful business context.
- How information connects across an organization.

**Business Ontology Layer** addresses this challenge by providing a reusable semantic layer between business data and AI agents.

It allows developers to define business ontologies, validate entity structures, construct knowledge graphs, perform semantic queries, and expose business knowledge through MCP.

The framework is designed to be **domain-independent**. Developers can define their own business domains without modifying the core engine.

## Why Business Ontology Layer?

AI agents frequently interact with unstructured information, APIs, databases, and isolated business records.

Without a semantic layer, agents may struggle to understand how business concepts connect.

Business Ontology Layer provides a structured foundation that helps agents move from individual records to connected business context.

| Without a semantic layer            | With Business Ontology Layer      |
| ----------------------------------- | --------------------------------- |
| Raw business records                | Structured business entities      |
| Implicit relationships              | Explicit relationship definitions |
| Inconsistent data structures        | Validated ontology schemas        |
| Isolated database records           | Connected knowledge graph         |
| Limited contextual understanding    | Semantic search and traversal     |
| Custom integrations for each domain | Reusable MCP interface            |

## Key Features

### 1. Domain-Independent Ontologies

Define entities, properties, relationships, and cardinality using YAML ontology definitions.

### 2. Schema Validation

Use Pydantic models to validate ontology definitions, property types, required fields, entity references, and relationship structures.

### 3. Business Knowledge Graph

Build a directed, multi-edge knowledge graph using NetworkX.

The graph supports business instances, relationships, neighbor discovery, and graph traversal.

### 4. Generic Business Data Loader

Load ontology definitions and business instances from separate YAML files.

The loader is not tied to e-commerce or any predefined business domain.

### 5. Semantic Query Engine

Search business instances, discover paths, traverse relationships, and retrieve structured business context.

### 6. MCP Integration

Expose ontology and knowledge graph capabilities through eight MCP tools, allowing compatible AI agents to explore business information.

### 7. Modular Architecture

Keep ontology validation, graph construction, semantic querying, and agent integration separated into reusable components.

---

## Architecture

The framework follows a modular pipeline:

```text
                 BUSINESS DATA
                       |
                       v
              ONTOLOGY DEFINITIONS
                     YAML
                       |
                       v
                ONTOLOGY LOADER
                       |
                       v
               PYDANTIC VALIDATION
                       |
                       v
              BUSINESS GRAPH ENGINE
                    NetworkX
                       |
                       v
              SEMANTIC QUERY ENGINE
                       |
                       v
                  MCP SERVER
                       |
                       v
                  MCP CLIENT
                       |
                       v
                   AI AGENTS
```

### Architecture Components

| Component       | Responsibility                                  |
| --------------- | ----------------------------------------------- |
| Ontology Models | Define entities, properties, and relationships  |
| Ontology Loader | Load and validate YAML ontology definitions     |
| Graph Engine    | Construct and manage business knowledge graphs  |
| Graph Loader    | Load business instances and relationships       |
| Semantic Layer  | Search, traverse, and retrieve business context |
| MCP Server      | Expose framework functionality through MCP      |
| API Layer       | Planned HTTP-based access through FastAPI       |

## Technology Stack

| Technology     | Purpose                        |
| -------------- | ------------------------------ |
| Python 3.11+   | Core development language      |
| Pydantic       | Ontology models and validation |
| PyYAML         | YAML parsing                   |
| NetworkX       | Knowledge graph representation |
| MCP Python SDK | AI agent interoperability      |
| FastAPI        | Planned HTTP API               |
| Pytest         | Automated testing              |
| Pytest-Cov     | Test coverage                  |
| Ruff           | Linting and formatting         |

---

## Project Structure

```text
business-ontology-layer/
│
├── src/
│   └── business_ontology/
│       │
│       ├── ontology/
│       │   ├── __init__.py
│       │   ├── models.py
│       │   └── loader.py
│       │
│       ├── adapters/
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
│       └── api/
│
├── examples/
│   └── ecommerce/
│       ├── ontology.yaml
│       └── instances.yaml
│
├── tests/
│   ├── test_ontology.py
│   ├── test_graph.py
│   ├── test_graph_loader.py
│   ├── test_semantic.py
│   ├── test_mcp.py
│   └── test_cli.py
│
├── docs/
│
├── pyproject.toml
├── README.md
├── LICENSE
└── .gitignore
```

*The e-commerce example is demonstration data. The framework itself is not restricted to e-commerce.*

---

## Getting Started

### Prerequisites

- Python 3.11 or later
- Git
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/Chaman4211/business-ontology-layer.git

cd business-ontology-layer
```

### 2. Create a Virtual Environment

```bash
python3.11 -m venv .venv
```

### 3. Install Dependencies

```bash
.venv/bin/python -m pip install -e ".[dev,api]"
```

This installs the framework in editable mode together with development and API dependencies.

---

## Example: E-commerce Domain

The project includes an e-commerce ontology to demonstrate how the framework works.

It defines four business entities:

| Entity   | Description                                      |
| -------- | ------------------------------------------------ |
| Customer | A person who purchases products                  |
| Order    | A purchase transaction created by a customer     |
| Product  | An item available for purchase                   |
| Payment  | A financial transaction associated with an order |

### Business Relationships

```text
             CUSTOMER
                 |
               places
                 |
                 v
               ORDER
              /     \
         contains   has_payment
            /           \
           v             v
        PRODUCT        PAYMENT
```

These relationships provide the semantic foundation for constructing a connected business knowledge graph.

### Load an Ontology

```python
from business_ontology.ontology import load_ontology

ontology = load_ontology("examples/ecommerce/ontology.yaml")

print("Ontology:", ontology.name)
print("Entities:", list(ontology.entities))
print("Relationships:", len(ontology.relationships))
```

### Load a Business Graph

The generic loader accepts an ontology file and a separate business data file.

```python
from business_ontology.graph.loader import load_business_graph

graph = load_business_graph(
    "examples/ecommerce/ontology.yaml",
    "examples/ecommerce/instances.yaml",
)

print("Business instances:", len(graph.list_instances()))

customer = graph.get_instance("Customer:C001")

print(customer)
```

### Query Business Context

```python
from business_ontology.graph.loader import load_business_graph
from business_ontology.semantic.query import SemanticQueryEngine

graph = load_business_graph(
    "examples/ecommerce/ontology.yaml",
    "examples/ecommerce/instances.yaml",
)

query_engine = SemanticQueryEngine(graph)

context = query_engine.get_business_context("Customer:C001")

print(context)
```

---

## Model Context Protocol Integration

Business Ontology Layer exposes its ontology and semantic query capabilities through an MCP server.

MCP-compatible clients can discover available tools and interact with business knowledge through a standardized interface.

### Run the MCP Server

The project provides an executable command:

```bash
.venv/bin/business-ontology-mcp \
  --ontology examples/ecommerce/ontology.yaml \
  --data examples/ecommerce/instances.yaml
```

The default transport is `stdio`.

### Supported Transports

| Transport         | Description                         |
| ----------------- | ----------------------------------- |
| `stdio`           | Standard input/output communication |
| `sse`             | Server-Sent Events                  |
| `streamable-http` | Streamable HTTP communication       |

To select another transport:

```bash
.venv/bin/business-ontology-mcp \
  --ontology examples/ecommerce/ontology.yaml \
  --data examples/ecommerce/instances.yaml \
  --transport streamable-http
```

### Available MCP Tools

The MCP server currently exposes eight read-only tools.

| Tool                   | Description                                          |
| ---------------------- | ---------------------------------------------------- |
| `get_ontology`         | Retrieve the loaded ontology definition              |
| `list_entities`        | List available business entity definitions           |
| `list_relationships`   | List defined business relationships                  |
| `get_instance`         | Retrieve a business entity instance                  |
| `search_instances`     | Search business instances using properties           |
| `find_path`            | Discover paths between graph instances               |
| `traverse_graph`       | Traverse connected business entities                 |
| `get_business_context` | Build structured business context around an instance |

### MCP Client Configuration

For an MCP client that supports standard `stdio` server configuration, the following is an example configuration:

```json
{
  "mcpServers": {
    "business-ontology-layer": {
      "command": "/absolute/path/to/business-ontology-layer/.venv/bin/business-ontology-mcp",
      "args": [
        "--ontology",
        "/absolute/path/to/business-ontology-layer/examples/ecommerce/ontology.yaml",
        "--data",
        "/absolute/path/to/business-ontology-layer/examples/ecommerce/instances.yaml"
      ]
    }
  }
}
```

Replace `/absolute/path/to/business-ontology-layer` with your actual project directory.

---

## Use Your Own Business Domain

The framework is not limited to the included e-commerce example.

Developers can define their own ontology and corresponding business data files.

Potential applications include:

| Domain          | Example Entities                  |
| --------------- | --------------------------------- |
| E-commerce      | Customer, Order, Product, Payment |
| Healthcare      | Patient, Doctor, Appointment      |
| Banking         | Customer, Account, Transaction    |
| Supply Chain    | Supplier, Warehouse, Shipment     |
| Human Resources | Employee, Department, Position    |
| Education       | Student, Course, Instructor       |

The core framework processes compatible ontology and data files without requiring domain-specific modifications.

---

## Testing and Code Quality

The project includes automated tests covering ontology validation, graph construction, graph loading, semantic queries, MCP tools, and the command-line interface.

### Run the Complete Test Suite

```bash
.venv/bin/python -m pytest -v
```

### Run Tests with Coverage

```bash
.venv/bin/python -m pytest --cov=business_ontology --cov-report=term-missing
```

### Run Ruff Linting

```bash
.venv/bin/ruff check .
```

### Check Code Formatting

```bash
.venv/bin/ruff format --check .
```

### Current Verification

- 52 automated tests passing
- MCP `stdio` integration test successful
- Eight MCP tools registered
- Ruff lint checks passing
- Ruff formatting checks passing

---

## Current Development Status

### Implemented

- [x] Initial repository structure
- [x] Python package configuration
- [x] Pydantic ontology models
- [x] Entity and property definitions
- [x] Relationship definitions and cardinality
- [x] YAML ontology loader
- [x] Ontology validation rules
- [x] E-commerce ontology example
- [x] NetworkX business knowledge graph
- [x] Business entity instance management
- [x] Relationship validation
- [x] Graph traversal and neighbor queries
- [x] Generic YAML business graph loader
- [x] Semantic query engine
- [x] Instance search and path discovery
- [x] Business context retrieval
- [x] MCP server implementation
- [x] Eight MCP tools
- [x] Generic MCP command-line launcher
- [x] MCP `stdio` integration test
- [x] Automated tests and Ruff checks

### Planned

- [ ] Extended ontology adapter architecture
- [ ] FastAPI integration
- [ ] Additional business domain examples
- [ ] Advanced semantic query capabilities
- [ ] Persistent graph storage
- [ ] Expanded MCP client integration examples
- [ ] More comprehensive documentation
- [ ] Open-source release preparation

---

## Design Principles

**Domain Independence**

The core framework should support multiple business domains without requiring domain-specific changes.

**Semantic Clarity**

Business concepts, properties, and relationships should have explicit and meaningful definitions.

**Validation First**

Business entities and relationships should be validated before being added to the knowledge graph.

**Modularity**

Ontology processing, graph construction, semantic querying, and MCP integration should remain independent components.

**Agent Interoperability**

Business knowledge should be accessible through standardized interfaces that MCP-compatible AI agents can consume.

**Open Source**

The project aims to provide an extensible foundation that developers can adapt to their own business requirements.

---

## Reference Projects

This project takes architectural inspiration from:

- [ModernRelay/omnigraph](https://github.com/ModernRelay/omnigraph)
- [NVIDIA/auto-ontology](https://github.com/NVIDIA/auto-ontology)

These projects provide inspiration for ontology representation, knowledge graph construction, and AI agent integration.

---

## Roadmap

1. Complete the ontology schema and adapter architecture.
2. Expand knowledge graph capabilities.
3. Improve semantic query functionality.
4. Extend MCP integration and client compatibility.
5. Add additional business domains.
6. Explore persistent graph storage.
7. Improve documentation and prepare for an open-source release.

---

## Contributing

Contributions, suggestions, bug reports, and discussions are welcome.

If you are interested in semantic business data, knowledge graphs, ontology engineering, or AI agent infrastructure, contributions are encouraged.

The goal is to build a reusable and extensible open-source foundation for business ontologies and agent-accessible knowledge graphs.

---

## License

This project is licensed under the [MIT License](LICENSE).

\<p align="center">
&#x20; \<strong>Business Ontology Layer\</strong>
&#x20; \<br/>
&#x20; \<em>Connecting Business Knowledge with AI Agents.\</em>
\</p>
