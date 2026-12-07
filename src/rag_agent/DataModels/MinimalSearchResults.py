from pathlib import Path

from .MinimalSource import MinimalSource
from typing import List
from pydantic import BaseModel


class MinimalSearchResults(BaseModel):
    """Output Search"""
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]

    @classmethod
    def from_json(cls, path: str | Path) -> "MinimalSearchResults":
        """loads a MinimalSearchResult from path and returns it"""
        return cls.model_validate_json(Path(path).read_text())

    def logJson(self) -> str:
        """return a json version of the class as a str"""
        return self.model_dump_json(indent=2)
