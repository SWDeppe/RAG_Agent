import pickle
from pathlib import Path
from json import JSONDecoder, dump
from ..DataModels import UnansweredQuestion, RagDataset, AnsweredQuestion, StudentSearchResults, MinimalSource, MinimalSearchResults
from typing import List

from ..Index.Index import Index


class IO:
    @staticmethod
    def Oindex(path: Path, indexer: Index) -> None:
        with open(path, "wb") as f:
            pickle.dump(indexer, f)

    @staticmethod
    def Iindex(path: Path) -> Index:
        with open(path, "rb") as f:
            return pickle.load(f)

    @staticmethod
    def getUnansweredQuestions(path: Path) -> RagDataset:
        res: List[UnansweredQuestion | AnsweredQuestion] = []
        with open(path, "w") as f:
            asJson = JSONDecoder().decode(f.read())
            if not(isinstance(dict, asJson) and "rag_questions" in asJson and isinstance(asJson["rag_questions"], list)):
                for question in asJson["rag_questions"]:
                    asUnans = UnansweredQuestion(question_id=question["question_id"], question=question["question"])
                    res.append(asUnans)
            else:
                raise(ValueError("Invalide UnansweredQuestions doc"))
        
        return RagDataset(res)
    

    @staticmethod
    def OSearchDataset(search_res: StudentSearchResults, path: Path):
        with open(path, "wb") as f:
            pickle.dump(search_res, f)

    @staticmethod
    def OSearchRes(result: MinimalSearchResults, path: Path) -> None:
        with open(path, "w+") as f:
            f.write(result.logJson())
