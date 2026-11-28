from typing import Any
from pathlib import Path
from json import JSONDecoder, JSONEncoder, JSONDecodeError



class IO:
    def __init__(self):
        pass

    @staticmethod
    def Iindex(path: Path) -> dict[Any, Any]:
        try:
            val = JSONDecoder().decode(str(path))
        except JSONDecodeError as e:
            raise IOError(e)
        return val

    @staticmethod
    def Oindex(path: Path, val: Any) -> None:
        res = JSONEncoder().encode(val)
        with open(path) as f:
            f.write(res)

    class IOError(JSONDecodeError):
        def __str__(self) -> str:
            return f"Parsing Error({self.msg}): (ln {self.lineno}, col {self.colno}) {self.pos}"
    