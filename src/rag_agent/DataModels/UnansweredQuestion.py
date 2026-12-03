import uuid

from pydantic import BaseModel, Field


class UnansweredQuestion(BaseModel):
    """Input for search"""
    question_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str