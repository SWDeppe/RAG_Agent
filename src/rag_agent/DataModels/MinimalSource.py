from pathlib import Path

from pydantic import BaseModel


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int

    @classmethod
    def from_json(cls, path: str | Path) -> "MinimalSource":
        """loads a MinimalSource from path and returns it"""
        return cls.model_validate_json(Path(path).read_text())
