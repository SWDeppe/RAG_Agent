import uuid
from pathlib import Path

from pydantic import BaseModel, Field


class UnansweredQuestion(BaseModel):
    """Input for search"""
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str

    @classmethod
    def from_json(cls, path: str | Path) -> "UnansweredQuestion":
        """loads a UnansweredQuestion from path and returns it"""
        return cls.model_validate_json(Path(path).read_text())
