from pathlib import Path
from ..IO.IO import IO
import numpy as np

class Index:

    def __init__(self, max_chunck: int):
        self.max_chunck = max_chunck
        self.scaler = 1
        self.avg_doc_length = 0
        self.docs_length = 0
        self.nb_docs = 0
        self.chunk_ids: dict[int, tuple[str, int, int]] = {}
        self.terms: dict[int, dict[str, int]] = {}
        self.tfs: dict[str, dict[int, float]] = {}

    def ingest_chunk(self, chunk_id: int, chunk: str):
        self.terms[chunk_id] = {}
        terms = chunk.split()
        for term in terms:
            if term not in self.terms[chunk_id]:
                self.terms[chunk_id][term] = 1
            else:

                self.terms[chunk_id][term] += 1
        # self.docs_length += len(res)
        # self.avg_doc_length = self.docs_length / self.nb_docs
        tf: dict[str, float] = {}
        for term, s in self.terms[chunk_id].items():
            tf[term] = self.TF(s, self.scaler, len(chunk), self.avg_doc_length, 1.0)
        return tf

    def index(self, path: Path) -> dict[str, dict[int, float]]:
        # get all the files
        files = path.rglob("*.py")
        print(files)
        # make the chuncking
        chunks: list[str] = []
        lengths: list[int] = []
        length = 0
        for file in files:
            # print(file)
            with open(file) as f:
                pos = 0
                while True:
                    res = f.read(self.max_chunck)
                    if res == "":
                        break
                    self.chunk_ids[len(chunks)] = (str(file), pos, pos + len(res))
                    pos += len(res)
                    chunks.append(res)
                    lengths.append(len(chunks[-1]))
                    length += lengths[-1]
                    if len(chunks[-1]) != self.max_chunck:
                        break
        print(len(chunks))
        # make the avg
        self.avg_doc_length = length / len(chunks)
        self.nb_docs = len(chunks)
        # ingest the chunks
        for id, chunk in enumerate(chunks):
            print(id)
            tf = self.ingest_chunk(id, chunk)
            for term in tf:
                if term in self.tfs:
                    self.tfs[term][id] = tf[term]
                else:
                    self.tfs[term] = {}
                    self.tfs[term][id] = tf[term]
        return self.tfs

    # def BM25():
    #     Score(q, d) = SUM(teq) IDF(t) * TF(td)
        
    @staticmethod
    def TF(term_frequency: int,
           scaler: float,
           doc_length: int,
           avg_doc_lenght: float,
           doc_length_norm: float):
        return term_frequency / (term_frequency + scaler * (1 - doc_length_norm + doc_length_norm * (doc_length / avg_doc_lenght)))

