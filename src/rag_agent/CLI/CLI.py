from ..Index.Index import Index
from ..Search.Search import Searcher
from pathlib import Path

class CLI:
    def __init__(self) -> None:
        pass

    def index(self, max_chunck_size: int = 2000) -> Index:
        """Ingest data/raw/ and build the index under data/processed/"""
        indexer = Index(max_chunck_size)
        indexer.index(Path("data/raw"))
        return indexer

    def search(self, query: str, k: int) -> None:
        indexer = self.index()
        print(Searcher.search(query, k, indexer))

    def search_dataset(self) -> None:
        raise NotImplementedError

    def answer(self) -> None:
        raise NotImplementedError

    def answer_dataset(self) -> None:
        raise NotImplementedError

    def evaluate(self) -> None:
        raise NotImplementedError