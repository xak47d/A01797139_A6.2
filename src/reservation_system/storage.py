"""File persistence for the reservation system."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonStorage:
    """Persists entities in JSON files."""

    def __init__(self, base_path: str | Path):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def load_records(self, name: str) -> list[dict[str, Any]]:
        """Load records from `<name>.json`. Invalid content is ignored."""
        file_path = self._file_path(name)
        if not file_path.exists():
            return []

        try:
            raw_data = json.loads(file_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Invalid JSON in {file_path.name}: {exc}")
            return []

        if not isinstance(raw_data, list):
            print(f"Invalid top-level structure in {file_path.name}: expected list.")
            return []

        valid_records: list[dict[str, Any]] = []
        for index, record in enumerate(raw_data):
            if isinstance(record, dict):
                valid_records.append(record)
            else:
                print(
                    f"Invalid record in {file_path.name} at index {index}: "
                    f"expected object."
                )
        return valid_records

    def save_records(self, name: str, records: list[dict[str, Any]]) -> None:
        """Save a list of records into `<name>.json`."""
        file_path = self._file_path(name)
        file_path.write_text(
            json.dumps(records, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def _file_path(self, name: str) -> Path:
        """Build the full path for an entity file."""
        return self.base_path / f"{name}.json"
