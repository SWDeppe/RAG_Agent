from pathlib import Path

from pydantic import BaseModel
from typing import List
from .MinimalSearchResults import MinimalSearchResults


class StudentSearchResults(BaseModel):
    search_results: List[MinimalSearchResults]
    k: int

    @classmethod
    def from_json(cls, path: str | Path) -> "StudentSearchResults":
        return cls.model_validate_json(Path(path).read_text())

    def logJson(self) -> str:
        return self.model_dump_json(indent=2)
