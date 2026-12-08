from business_ontology.mcp import cli

ONTOLOGY_PATH = "examples/ecommerce/ontology.yaml"
DATA_PATH = "examples/ecommerce/instances.yaml"


def test_build_server():
    server = cli.build_server(ONTOLOGY_PATH, DATA_PATH)

    tool_names = set(server._tool_manager._tools)

    assert {
        "get_ontology",
        "list_entities",
        "list_relationships",
        "get_instance",
        "search_instances",
        "find_path",
        "traverse_graph",
        "get_business_context",
    }.issubset(tool_names)


def test_main_starts_server(monkeypatch):
    captured = {}

    class FakeServer:
        def run(self, transport):
            captured["transport"] = transport

    def fake_build_server(ontology_path, data_path):
        captured["ontology"] = ontology_path
        captured["data"] = data_path
        return FakeServer()

    monkeypatch.setattr(cli, "build_server", fake_build_server)

    cli.main(
        [
            "--ontology",
            ONTOLOGY_PATH,
            "--data",
            DATA_PATH,
            "--transport",
            "stdio",
        ]
    )

    assert captured["ontology"] == ONTOLOGY_PATH
    assert captured["data"] == DATA_PATH
    assert captured["transport"] == "stdio"
