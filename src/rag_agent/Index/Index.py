from pathlib import Path
import re


class Index:

    def __init__(self, max_chunck: int):
        self.max_chunck = max_chunck
        self.scaler = 0.7
        self.avg_doc_length = 0.0
        self.docs_length = 0
        self.nb_docs = 0
        self.length = 0
        self.chunk_ids: list[tuple[str, int, int]] = []
        self.terms: dict[int, dict[str, int]] = {}
        self.tfs: dict[str, dict[int, float]] = {}

    def ingest_chunk(self,
                     chunk_id: int,
                     chunk: str,
                     file_name: str) -> dict[str, float]:
        self.terms[chunk_id] = {}
        terms = re.findall(r"[a-z0-9]+", chunk.lower())
        for term in terms:
            self.terms[chunk_id][term] = self.terms[chunk_id].get(term, 0) + 1

        FILENAME_BOOST = 2
        file_terms = re.findall(r"[a-z0-9]+", file_name.split('/')[-1].lower())
        for term in file_terms:
            self.terms[chunk_id][term] = (self.terms[chunk_id].get(term, 0)
                                          + FILENAME_BOOST)

        tf: dict[str, float] = {}
        for term, s in self.terms[chunk_id].items():
            tf[term] = self.TF(s, self.scaler, len(chunk),
                               self.avg_doc_length, 1.0)
        return tf

    def chunk_py(self, files: list[Path]) -> list[str]:
        chunks: list[str] = []
        lengths: list[int] = []
        for file in files:
            with open(file) as f:
                spos = 0
                epos = 0
                chunk = ""
                keepDef = False
                while True:
                    line = f.readline()
                    if epos - spos + len(line) >= self.max_chunck:
                        self.chunk_ids.append((str(file), spos, epos))
                        chunks.append(chunk)
                        lengths.append(len(chunks[-1]))
                        self.length += lengths[-1]
                        chunk = ""
                        spos = epos
                    if line == "":
                        if chunk:
                            self.chunk_ids.append((str(file), spos, epos))
                            chunks.append(chunk)
                            lengths.append(len(chunks[-1]))
                            self.length += lengths[-1]
                        break

                    if line.lstrip().startswith("@"):
                        keepDef = True
                        self.chunk_ids.append((str(file), spos, epos))
                        chunks.append(chunk)
                        lengths.append(len(chunks[-1]))
                        self.length += lengths[-1]
                        chunk = ""
                        spos = epos

                    elif line.lstrip().startswith("def "):
                        if keepDef:
                            keepDef = False
                        else:
                            self.chunk_ids.append((str(file), spos, epos))
                            chunks.append(chunk)
                            lengths.append(len(chunks[-1]))
                            self.length += lengths[-1]
                            chunk = ""
                            spos = epos

                    chunk += line
                    epos += len(line)

        return chunks

    def chunk_md(self, files: list[Path]) -> list[str]:
        chunks: list[str] = []
        lengths: list[int] = []
        for file in files:
            with open(file) as f:
                spos = 0
                epos = 0
                chunk = ""
                while True:
                    line = f.readline()
                    epos += len(line)
                    if epos - spos >= self.max_chunck:
                        self.chunk_ids.append((str(file),
                                               spos, epos - len(line)))
                        chunks.append(chunk)
                        lengths.append(len(chunks[-1]))
                        self.length += lengths[-1]
                        chunk = ""
                        spos = epos - len(line)
                    elif line == "":
                        if chunk:
                            self.chunk_ids.append((str(file), spos, epos))
                            chunks.append(chunk)
                            lengths.append(len(chunks[-1]))
                            self.length += lengths[-1]
                        break
                    elif (line.lstrip().startswith("#")
                          and line.lstrip()[1] != "#" and chunk):
                        self.chunk_ids.append((str(file),
                                               spos, epos - len(line)))
                        chunks.append(chunk)
                        lengths.append(len(chunks[-1]))
                        self.length += lengths[-1]
                        chunk = ""
                        spos = epos - len(line)

                    chunk += line

        return chunks

    def index(self, path: Path) -> dict[str, dict[int, float]]:
        # get all the py files
        files = list(path.rglob("*.py"))
        # make the py chuncking
        chunks = self.chunk_py(files)
        # get all the md files
        files = list(path.rglob("*.md"))
        # make the md chuncking
        chunks += self.chunk_md(files)
        # make the avg
        if (len(chunks) != 0):
            self.avg_doc_length = self.length / len(chunks)
        else:
            raise ValueError("No file found in data/raw")
        self.nb_docs = len(chunks)

        # ingest the chunks
        for id, chunk in enumerate(chunks):
            tf = self.ingest_chunk(id, chunk, self.chunk_ids[id][0])
            for term in tf:
                if term in self.tfs:
                    self.tfs[term][id] = tf[term]
                else:
                    self.tfs[term] = {}
                    self.tfs[term][id] = tf[term]
        return self.tfs

    @staticmethod
    def TF(term_frequency: int,
           scaler: float,
           doc_length: int,
           avg_doc_lenght: float,
           doc_length_norm: float) -> float:
        return term_frequency / (term_frequency + scaler *
                                 (1 - doc_length_norm + doc_length_norm *
                                  (doc_length / avg_doc_lenght)))
