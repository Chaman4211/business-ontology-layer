import json
from pathlib import Path

from business_ontology.adapters.base import (
    BusinessData,
    BusinessDataAdapter,
    normalize_business_data,
)


class JsonAdapter(BusinessDataAdapter):
    """Load normalized business data from a JSON file."""

    def __init__(self, source: str | Path) -> None:
        self.source = Path(source)

    def load(self) -> BusinessData:
        with self.source.open("r", encoding="utf-8") as file:
            raw_data = json.load(file)

        return normalize_business_data(raw_data)
