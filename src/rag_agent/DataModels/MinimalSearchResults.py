from .MinimalSource import MinimalSource
from typing import List
from pydantic import BaseModel
from json import JSONEncoder

class MinimalSearchResults(BaseModel):
    """Output Search"""
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]

    def logJson(self) -> str:
        return self.model_dump_json()