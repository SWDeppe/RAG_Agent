from pathlib import Path

from pydantic import ValidationError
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
    AnsweredQuestion
)
from ..Index.Index import Index
from ..IO.IO import IO
from ..Search.Search import Searcher

INDEX_PATH = Path("data/processed/index.json")


class CLI:
    def index(self, max_chunk_size: int = 2000) -> None:
        """Ingest data/raw/ and build the index under data/processed/"""
        indexer = Index(max_chunk_size)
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
        chunks = Searcher.search(query, k, indexer)
        sources: list[MinimalSource] = []
        for chunk_id in chunks:
            sources.append(
                MinimalSource(
                    file_path=indexer.chunk_ids[chunk_id][0],
                    first_character_index=indexer.chunk_ids[chunk_id][1],
                    last_character_index=indexer.chunk_ids[chunk_id][2],
                )
            )
        question = UnansweredQuestion(question=query)
        result = MinimalSearchResults(
            question_id=question.question_id,
            question=question.question,
            retrieved_sources=sources,
        )
        IO.OSearchRes(result, Path("data/processed/search_output.json"))
        return result

    def search_dataset(self,
                       dataset_path: str,
                       k: int,
                       save_directory: str) -> None:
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
            chunks = Searcher.search(question.question, k, indexer)
            sources: list[MinimalSource] = []
            for chunk_id in chunks:
                sources.append(
                    MinimalSource(
                        file_path=indexer.chunk_ids[chunk_id][0],
                        first_character_index=indexer.chunk_ids[chunk_id][1],
                        last_character_index=indexer.chunk_ids[chunk_id][2],
                    )
                )
            search_results.append(
                MinimalSearchResults(
                    question_id=question.question_id,
                    question=question.question,
                    retrieved_sources=sources,
                )
            )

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
                text[source.first_character_index:
                     source.last_character_index]
            )
        answer = ans.answer(query, context)
        return MinimalAnswer(
            question_id=search_res.question_id,
            question=search_res.question,
            retrieved_sources=search_res.retrieved_sources,
            answer=answer,
        )

    def answer_dataset(
        self, student_search_results_path: str, save_directory: str
    ) -> None:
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
                         source.last_character_index]
                )
            answer = ans.answer(res.question, context)
            answers.append(
                MinimalAnswer(
                    question_id=res.question_id,
                    question=res.question,
                    retrieved_sources=res.retrieved_sources,
                    answer=answer,
                )
            )

        result = StudentSearchResultsAndAnswer(search_results=answers,
                                               k=search_res.k)
        out_dir = Path(save_directory)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / Path(student_search_results_path).name
        out_path.write_text(result.model_dump_json(indent=2))
        print(f"Saved student_search_results_and_answer to {out_path}")

    def evaluate(
            self,
            student_search_results_path: str,
            dataset_path: str
          ) -> None:
        """
        Report your own recall@k against
        a ground-truth dataset, for your own testing.
        """
        tested_k = [1, 3, 5, 10]
        if not Path(student_search_results_path).exists():
            raise FileNotFoundError("Student search result not found")
        elif not Path(dataset_path).exists():
            raise FileNotFoundError("Dataset not found")

        try:
            student_res = StudentSearchResults.from_json(
                student_search_results_path
            )
            awaited = RagDataset.from_json(dataset_path)
        except ValidationError:
            raise ValueError("Student result or dataset is not a valide JSON")

        if len(awaited.rag_questions) != len(student_res.search_results):
            raise ValueError(
                "The data represented by search result" +
                " is for a different dataset then given"
            )

        valides: list[list[tuple[bool, float, str]]] = [[] for _ in tested_k]
        for question in awaited.rag_questions:
            if not isinstance(question, AnsweredQuestion):
                continue
            for result in student_res.search_results:
                if result.question_id == question.question_id:
                    student_ans = result
                    break
            if student_ans.question_id != question.question_id:
                raise ValueError(
                    f"No answer found for question '{question.question}'"
                )
            for i, k in enumerate(tested_k):
                if len(student_ans.retrieved_sources) < k:
                    print(f"Can't test recall@{k} cause sources missing")
                    tested_k.pop(i)
                    break
                for res in student_ans.retrieved_sources[:k]:
                    source = question.sources[0]
                    if res.file_path == question.sources[0].file_path:
                        left = max(
                            source.first_character_index,
                            res.first_character_index
                        )
                        right = min(
                            source.last_character_index,
                            res.last_character_index
                        )
                        intersection = max(0, right - left)
                        union = (
                            source.last_character_index -
                            source.first_character_index
                            + res.last_character_index -
                            res.first_character_index
                            - intersection
                        )
                        score = intersection / union if union > 0 else 0.0
                        valides[i].append(
                            (True, score, question.question)
                            if score > 0.0
                            else (True, 0.0, question.question)
                        )
                    else:
                        valides[i].append((False, 0, question.question))
        touches: dict[str, float] = {
            "recall@1": 0.0,
            "recall@3": 0.0,
            "recall@5": 0.0,
            "recall@10": 0.0,
        }
        percents: dict[str, float] = {
            "recall@1": 0.0,
            "recall@3": 0.0,
            "recall@5": 0.0,
            "recall@10": 0.0,
        }
        for i, level in enumerate(valides):
            if i >= len(tested_k):
                continue
            nres = 0.0
            percent = 0.0
            max_question: dict[str, float] = {}

            for val in level:
                if val[2] not in max_question or max_question[val[2]] < val[1]:
                    max_question[val[2]] = val[1]

            if len(max_question) != len(awaited.rag_questions):
                raise RuntimeError("somethings wrong")
            for score in max_question.values():
                nres += score >= 0.05
                percent += score

            touches[f"recall@{tested_k[i]}"] = (nres /
                                                len(awaited.rag_questions))
            percents[f"recall@{tested_k[i]}"] = (percent /
                                                 len(awaited.rag_questions))
        print(
            "Percent of questions that overlap of even a single character\n",
            touches,
        )
        print()
        print(
            "Percent of character ovelaping for each questions best source\n",
            percents,
        )
        print()
        print(
            "Average of the 2 before",
            [(touches[f"recall@{y}"] + percents[f"recall@{y}"]) / 2
             for y in tested_k],
        )
        # raise NotImplementedError


# [0] [0.4]
# 10-20

# 5-15
# 10-19
# 18-25
# 25-30
# 0-5

# max, min

# 10 - 15 = 5
# 10 - 19 = 9
# 18 - 20 = 2
# 25 - 20 = -5
