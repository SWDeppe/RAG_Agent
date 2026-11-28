from ..Index.Index import Index
from ..Search.Search import Searcher
from ..Answer.Answer import Answer
from pathlib import Path

class CLI:
    def __init__(self) -> None:
        pass

    def index(self, max_chunck_size: int = 2000) -> Index:
        """Ingest data/raw/ and build the index under data/processed/"""
        indexer = Index(max_chunck_size)
        indexer.index(Path("data/raw"))
        return indexer

    def search(self, query: str, k: int) -> list[tuple[str, int, int]]:
        indexer = self.index()
        chunks = Searcher.search(query, k, indexer)
        vals: list[tuple[str, int, int]] = []
        for chunk_id in chunks:
            vals.append(indexer.chunk_ids[chunk_id])
        return vals

    def search_dataset(self) -> None:
        raise NotImplementedError

    def answer(self, query: str, k: int) -> None:
        parts = self.search(query, k)
        ans = Answer()
        context: list[str] = []
        print(parts)
        for part in parts:
            with open(part[0]) as f:
                text = f.read()    
            context.append(text[part[1]:part[2]])
        ans.answer(query, context)

    def answer_dataset(self) -> None:
        raise NotImplementedError

    def evaluate(self) -> None:
        raise NotImplementedError