import re
from pathlib import Path


class Index:
    """Class representing an index for document chunks."""

    def __init__(self, max_chunk: int):
        """Initialize the Index object with the maximum chunk size."""
        if max_chunk <= 0:
            raise ValueError("max_chunk must be more or equal to 1")
        self.max_chunk = max_chunk
        self.scaler = 0.7
        self.avg_doc_length = 0.0
        self.docs_length = 0
        self.nb_docs = 0
        self.length = 0
        self.chunk_ids: list[tuple[str, int, int]] = []
        self.terms: dict[int, dict[str, int]] = {}
        self.tfs: dict[str, dict[int, float]] = {}

    def ingest_chunk(
        self, chunk_id: int, chunk: str, file_name: str
    ) -> dict[str, float]:
        """Ingest a document chunk and compute its term frequencies."""
        self.terms[chunk_id] = {}
        terms = re.findall(r"[a-z0-9]+", chunk.lower())
        for term in terms:
            self.terms[chunk_id][term] = 1 + self.terms[chunk_id].get(
                term, 0)

        FILENAME_BOOST = 3
        parts = file_name.split("/")
        end = parts[-1]
        file_terms = re.findall(r"[a-z0-9]+", end.lower())
        # print(str(parts[3:]))
        for term in file_terms:
            self.terms[chunk_id][term] = (
                self.terms[chunk_id].get(term, 0) + FILENAME_BOOST
            )

        tf: dict[str, float] = {}
        for term, s in self.terms[chunk_id].items():
            tf[term] = self.TF(s, self.scaler, len(chunk),
                               self.avg_doc_length, 1.0)
        return tf

    def chunk_py(self, files: list[Path]) -> list[str]:
        """chunk Python files into manageable pieces based
        on decorators and function definitions."""
        chunks: list[str] = []
        for file in files:
            with open(file) as f:
                new = True
                content = f.read()
                if not content:
                    continue
                tmp1 = re.split(r"(@)", content)
                tmp2 = []

                for i, deco in enumerate(tmp1):
                    if i == 0:
                        tmp2.extend(re.split(r"(def )", deco))
                    else:
                        tmp2.append(deco)

                self.length += len(content)
                spos = 0
                for chunk in tmp2:
                    if len(chunk) == 0:
                        continue
                    if len(chunk) <= self.max_chunk:
                        if (
                         len(chunks) != 0
                         and not new
                         and len(chunks[-1]) + len(chunk) <= self.max_chunk
                        ):
                            chunks[-1] += content[
                                spos: spos + len(chunk)
                            ]
                            tup = (
                                self.chunk_ids[-1][0],
                                self.chunk_ids[-1][1],
                                spos + len(chunk),
                            )
                            self.chunk_ids[-1] = tup
                        else:
                            chunks.append(content[spos: spos + len(chunk)])
                            self.chunk_ids.append(
                                (str(file), spos, spos + len(chunk))
                            )
                    else:
                        # If the chunk is larger than max_chunk, split it
                        start = spos
                        while start < spos + len(chunk):
                            end = min(
                                start + self.max_chunk, spos + len(chunk))
                            chunks.append(content[start:end])
                            self.chunk_ids.append((str(file), start, end))
                            start = end
                    spos += len(chunk)
                    new = False

        return chunks

    def chunk_md(self, files: list[Path]) -> list[str]:
        chunks: list[str] = []
        count = 0
        for file in files:
            with open(file) as f:
                new = True
                content = f.read()
                if not content:
                    continue
                tmp = re.split(r"(?<=\n)(?=#)", content)
                self.length += len(content)
                spos = 0
                for chunk in tmp:
                    if len(chunk) == 0:
                        continue
                    if len(chunk) <= self.max_chunk:
                        hashts = 0
                        while hashts != len(chunk) and chunk[hashts] == "#":
                            hashts += 1
                        if (
                            len(chunks) != 0
                            and hashts != 1
                            and not new
                            and len(chunks[-1]) +
                            len(chunk) <= self.max_chunk
                            and chunks[-1][hashts - 1] == "#"
                        ):
                            count += 1
                            chunks[-1] += content[spos: spos + len(chunk)]
                            tup = (
                                str(file),
                                self.chunk_ids[-1][1],
                                spos + len(chunk),
                            )
                            if tup[1] > tup[2]:
                                raise RuntimeError("Invalid chunk ID range")
                            self.chunk_ids[-1] = tup
                        else:
                            chunks.append(content[spos: spos + len(chunk)])
                            self.chunk_ids.append(
                                (str(file), spos, spos + len(chunk))
                            )
                        new = False
                    else:
                        # If the chunk is larger than max_chunk, split it
                        start = spos
                        while start < spos + len(chunk):
                            end = min(
                                start + self.max_chunk, spos + len(chunk))
                            chunks.append(content[start:end])
                            self.chunk_ids.append((str(file), start, end))
                            start = end
                    spos += len(chunk)
        print(f"Total merged chunks: {count}")
        return chunks

    def index(self, path: Path) -> dict[str, dict[int, float]]:
        """Index all Python and Markdown files in the given path."""
        # get all the py files
        files = list(path.rglob("*.py"))
        # make the py chunking
        chunks = self.chunk_py(files)
        # get all the md files
        files = list(path.rglob("*.md"))
        files += list(path.rglob("*.txt"))
        # make the md chunking
        chunks += self.chunk_md(files)
        # make the avg
        if len(chunks) != 0:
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
    def TF(
        term_frequency: int,
        scaler: float,
        doc_length: int,
        avg_doc_lenght: float,
        doc_length_norm: float,
    ) -> float:
        return term_frequency / (
            term_frequency
            + scaler
            * (1 - doc_length_norm + doc_length_norm
               * (doc_length / avg_doc_lenght))
        )
