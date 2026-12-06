from pathlib import Path

from pydantic import BaseModel
from typing import List
from .AnsweredQuestion import AnsweredQuestion
from .UnansweredQuestion import UnansweredQuestion


class RagDataset(BaseModel):
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]

    @classmethod
    def from_json(cls, path: str | Path) -> "RagDataset":
        return cls.model_validate_json(Path(path).read_text())
