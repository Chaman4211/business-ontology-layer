from pathlib import Path

import yaml

from business_ontology.adapters.base import (
    BusinessData,
    BusinessDataAdapter,
    normalize_business_data,
)


class YamlAdapter(BusinessDataAdapter):
    """Load normalized business data from a YAML file."""

    def __init__(self, source: str | Path) -> None:
        self.source = Path(source)

    def load(self) -> BusinessData:
        with self.source.open("r", encoding="utf-8") as file:
            raw_data = yaml.safe_load(file)

        try:
            return normalize_business_data(raw_data)
        except ValueError as error:
            if str(error) == "Business data must contain a mapping at its root.":
                raise ValueError(
                    "Business data YAML must contain a mapping at its root."
                ) from error
            raise
