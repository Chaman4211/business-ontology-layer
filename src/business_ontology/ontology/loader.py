from pathlib import Path

import yaml

from business_ontology.ontology.models import OntologyDefinition


def load_ontology(path: str | Path) -> OntologyDefinition:
    ontology_path = Path(path)

    with ontology_path.open("r", encoding="utf-8") as file:
        raw_data = yaml.safe_load(file)

    if not isinstance(raw_data, dict):
        raise ValueError("Ontology YAML must contain a mapping at its root.")

    return OntologyDefinition.model_validate(raw_data)
