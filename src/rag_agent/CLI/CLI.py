from ..Index.Index import Index
from ..Search.Search import Searcher
from ..Answer.Answer import Answer
from pathlib import Path
from ..IO.IO import IO
from ..DataModels import StudentSearchResults, MinimalSearchResults, MinimalSource, UnansweredQuestion


class CLI:
    def index(self, max_chunck_size: int = 2000) -> None:
        """Ingest data/raw/ and build the index under data/processed/"""
        indexer = Index(max_chunck_size)
        indexer.index(Path("data/raw"))
        IO.Oindex(Path("data/processed/index.json"), indexer)

    def search(self, query: str, k: int) -> MinimalSearchResults:
        indexer = IO.Iindex(Path("data/processed/index.json"))
        chunks = Searcher.search(query, k, indexer)
        sources: list[MinimalSource] = []
        for chunk_id in chunks:
            sources.append(MinimalSource(
                file_path=indexer.chunk_ids[chunk_id][0],
                first_character_index=indexer.chunk_ids[chunk_id][1],
                last_character_index=indexer.chunk_ids[chunk_id][2]
            ))
        question = UnansweredQuestion(question=query)
        result = MinimalSearchResults(question=question.question, question_id=question.question_id, retrieved_sources=sources)
        IO.OSearchRes(result, Path("data/processed/search_output.json"))
        return result
    

    def search_dataset(self, k: int) -> None:
        try:
            indexer = IO.Iindex(Path("datasets_private/private"))
        except OSError:
            raise RuntimeError("Use index before search")
        search_results: list[MinimalSearchResults] = []
        for question in IO.getUnansweredQuestions(Path("datasets_public/public/UnansweredQuestions/dataset_docs_public.json")).rag_questions:
            chunks = self.search(question.question, k, indexer=indexer)
            for chunk in chunks:
                search_results.append(MinimalSearchResults(question.question_id,
                                                        question.question,
                                                        MinimalSource(chunk[0], chunk[1], chunk[2])))
        # return StudentSearchResults and RagDataset
        search_res = StudentSearchResults(search_results, k=k)


    def answer(self, query: str, k: int) -> None:
        # from UnansweredQuestion
        parts = self.search(query, k)
        ans = Answer()
        context: list[str] = []
        print(parts)
        for part in parts:
            with open(part[0]) as f:
                text = f.read()    
            context.append(text[part[1]:part[2]])
        ans.answer(query, context)
        # return AnsweredQuestion

    def answer_dataset(self) -> None:
        # from StudentSearchResults and RagDataset
        # retrun StudentSearchAndAnswer
        raise NotImplementedError

    def evaluate(self) -> None:
        raise NotImplementedError
