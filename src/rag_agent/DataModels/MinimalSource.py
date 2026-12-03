from pydantic import BaseModel


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int

    def as_dict(self) -> dict[str, str | int]:
        asDict: dict[str, str | int] = {
            "file_path": self.file_path,
            "first_character_index": self.first_character_index,
            "last_character_index": self.last_character_index
        }
        return asDict
        