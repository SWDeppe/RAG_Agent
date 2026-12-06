import pickle
from pathlib import Path
from ..DataModels import StudentSearchResults, MinimalSearchResults

from ..Index.Index import Index


class IO:
    @staticmethod
    def Oindex(path: Path, indexer: Index) -> None:
        with open(path, "wb+") as f:
            pickle.dump(indexer, f)

    @staticmethod
    def Iindex(path: Path) -> Index:
        with open(path, "rb") as f:
            return pickle.load(f)

    @staticmethod
    def OSearchDataset(search_res: StudentSearchResults, path: Path):
        with open(path, "wb") as f:
            pickle.dump(search_res, f)

    @staticmethod
    def OSearchRes(result: MinimalSearchResults, path: Path) -> None:
        with open(path, "w+") as f:
            f.write(result.logJson())
