from pathlib import Path

from pydantic import BaseModel
from .MinimalAnswer import MinimalAnswer
from typing import List


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: List[MinimalAnswer]
    k: int

    @classmethod
    def from_json(cls, path: str | Path) -> "StudentSearchResultsAndAnswer":
        """loads a StudentSearchResultsAndAnswer from path and returns it"""
        return cls.model_validate_json(Path(path).read_text())
