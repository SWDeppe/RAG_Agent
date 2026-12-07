import pickle
from pathlib import Path
from ..DataModels import StudentSearchResults, MinimalSearchResults

from ..Index.Index import Index


class IO:
    @staticmethod
    def Oindex(path: Path, indexer: Index) -> None:
        """Save an Index object to a pickle file."""
        with open(path, "wb+") as f:
            pickle.dump(indexer, f)

    @staticmethod
    def Iindex(path: Path) -> Index:
        """Load an Index object from a pickle file."""
        with open(path, "rb") as f:
            res = pickle.load(f)
            if not isinstance(res, Index):
                raise ValueError("Wrong type in the pickle index")
            return res

    @staticmethod
    def OSearchDataset(search_res: StudentSearchResults, path: Path) -> None:
        """Save a StudentSearchResults object to a pickle file."""
        with open(path, "wb") as f:
            pickle.dump(search_res, f)

    @staticmethod
    def OSearchRes(result: MinimalSearchResults, path: Path) -> None:
        """Save a MinimalSearchResults object to a JSON file."""
        with open(path, "w+") as f:
            f.write(result.logJson())
