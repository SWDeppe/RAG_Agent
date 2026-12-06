from .UnansweredQuestion import UnansweredQuestion
from .MinimalSource import MinimalSource
from typing import List


class AnsweredQuestion(UnansweredQuestion):
    """generated as answer output"""
    sources: List[MinimalSource]
    answer: str
