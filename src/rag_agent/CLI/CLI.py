from pathlib import Path

from tqdm import tqdm

from ..Answer.Answer import Answer
from ..DataModels import (
    MinimalAnswer,
    MinimalSearchResults,
    MinimalSource,
    RagDataset,
    StudentSearchResults,
    StudentSearchResultsAndAnswer,
    UnansweredQuestion,
)
from ..Index.Index import Index
from ..IO.IO import IO
from ..Search.Search import Searcher

INDEX_PATH = Path("data/processed/index.json")


class CLI:
    def index(self, max_chunck_size: int = 2000) -> None:
        """Ingest data/raw/ and build the index under data/processed/"""
        indexer = Index(max_chunck_size)
        if not Path("data/raw").exists():
            raise ValueError("No data found")
        indexer.index(Path("data/raw"))
        IO.Oindex(INDEX_PATH, indexer)

    def search(self, query: str, k: int) -> MinimalSearchResults:
        """Return the top-k sources for a single query."""
        try:
            indexer = IO.Iindex(INDEX_PATH)
        except OSError:
            raise RuntimeError("Use index before search")
        chuncks = Searcher.search(query, k, indexer)
        sources: list[MinimalSource] = []
        for chunck_id in chuncks:
            sources.append(MinimalSource(
                file_path=indexer.chunck_ids[chunck_id][0],
                first_character_index=indexer.chunck_ids[chunck_id][1],
                last_character_index=indexer.chunck_ids[chunck_id][2]
            ))
        question = UnansweredQuestion(question=query)
        result = MinimalSearchResults(question_id=question.question_id,
                                      question=question.question,
                                      retrieved_sources=sources)
        IO.OSearchRes(result, Path("data/processed/search_output.json"))
        return result

    def search_dataset(self, dataset_path: str,
                       k: int, save_directory: str) -> None:
        """
        Run search over a whole dataset
        and write a StudentSearchResults JSON file.
        """
        try:
            indexer = IO.Iindex(INDEX_PATH)
        except OSError:
            raise RuntimeError("Use index before search")

        dataset = RagDataset.from_json(dataset_path)
        search_results: list[MinimalSearchResults] = []
        for question in tqdm(dataset.rag_questions, desc="search_dataset"):
            chuncks = Searcher.search(question.question, k, indexer)
            sources: list[MinimalSource] = []
            for chunck_id in chuncks:
                sources.append(MinimalSource(
                    file_path=indexer.chunck_ids[chunck_id][0],
                    first_character_index=indexer.chunck_ids[chunck_id][1],
                    last_character_index=indexer.chunck_ids[chunck_id][2]
                ))
            search_results.append(MinimalSearchResults(
                question_id=question.question_id,
                question=question.question,
                retrieved_sources=sources,
            ))

        result = StudentSearchResults(search_results=search_results, k=k)
        out_dir = Path(save_directory)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / Path(dataset_path).name
        out_path.write_text(result.logJson())
        print(f"Saved student_search_results to {out_path}")

    def answer(self, query: str, k: int) -> MinimalAnswer:
        """Answer a single query using the retrieved context."""
        search_res = self.search(query, k)
        ans = Answer()
        context: list[str] = []
        for source in search_res.retrieved_sources:
            with open(source.file_path) as f:
                text = f.read()
            context.append(
                text[source.first_character_index:source.last_character_index])
        answer = ans.answer(query, context)
        return MinimalAnswer(
            question_id=search_res.question_id,
            question=search_res.question,
            retrieved_sources=search_res.retrieved_sources,
            answer=answer,
        )

    def answer_dataset(self, student_search_results_path: str,
                       save_directory: str) -> None:
        """
        Generate answers for a dataset, producing
        a StudentSearchResultsAndAnswer JSON file.
        """
        search_res = StudentSearchResults.from_json(
            student_search_results_path
        )
        ans = Answer()
        answers: list[MinimalAnswer] = []
        for res in tqdm(search_res.search_results, desc="answer_dataset"):
            context: list[str] = []
            for source in res.retrieved_sources:
                with open(source.file_path) as f:
                    text = f.read()
                context.append(
                    text[source.first_character_index:
                         source.last_character_index])
            answer = ans.answer(res.question, context)
            answers.append(MinimalAnswer(
                question_id=res.question_id,
                question=res.question,
                retrieved_sources=res.retrieved_sources,
                answer=answer,
            ))

        result = StudentSearchResultsAndAnswer(search_results=answers,
                                               k=search_res.k)
        out_dir = Path(save_directory)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / Path(student_search_results_path).name
        out_path.write_text(result.model_dump_json(indent=2))
        print(f"Saved student_search_results_and_answer to {out_path}")

    def evaluate(self, student_search_results_path: str,
                 dataset_path: str) -> None:
        """
        Report your own recall@k against
        a ground-truth dataset, for your own testing.
        """
        # tested_k = [3, 5, 10]
        raise NotImplementedError
