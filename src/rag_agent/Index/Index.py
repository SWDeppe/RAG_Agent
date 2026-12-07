import re
from pathlib import Path

class ChunkTree:
    def __init__(self, chunck_size: int, base: str):
        self.siz = chunck_size
        self.base = base
        self.childs: dict
    

# [hello world]
# child -> hello| |world
# 

class Index:
    """Class representing an index for document chuncks."""

    def __init__(self, max_chunck: int):
        """Initialize the Index object with the maximum chunck size."""
        if max_chunck <= 0:
            raise ValueError("max_chunck must be more or equal to 1")
        self.max_chunck = max_chunck
        self.scaler = 0.7
        self.avg_doc_length = 0.0
        self.docs_length = 0
        self.nb_docs = 0
        self.length = 0
        self.chunck_ids: list[tuple[str, int, int]] = []
        self.terms: dict[int, dict[str, int]] = {}
        self.tfs: dict[str, dict[int, float]] = {}

    def ingest_chunck(self,
                      chunck_id: int,
                      chunck: str,
                      file_name: str) -> dict[str, float]:
        """Ingest a document chunck and compute its term frequencies."""
        self.terms[chunck_id] = {}
        terms = re.findall(r"[a-z0-9]+", chunck.lower())
        for term in terms:
            self.terms[chunck_id][term] = 1 + self.terms[chunck_id].get(
                term, 0)

        FILENAME_BOOST = 10
        parts = file_name.split('/')
        file_terms = re.findall(r"[a-z0-9]+", str(parts[:-2]).lower())
        # print(str(parts[3:]))
        for term in file_terms:
            self.terms[chunck_id][term] = (self.terms[chunck_id].get(term, 0)
                                           + FILENAME_BOOST)

        tf: dict[str, float] = {}
        for term, s in self.terms[chunck_id].items():
            tf[term] = self.TF(s, self.scaler, len(chunck),
                               self.avg_doc_length, 1.0)
        return tf

    def chunck_py(self, files: list[Path]) -> list[str]:
        """chunck Python files into manageable pieces based
        on decorators and function definitions."""
        chuncks: list[str] = []
        for file in files:
            with open(file) as f:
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
                for chunck in tmp2:
                    if len(chunck) == 0:
                        continue
                    if len(chunck) <= self.max_chunck:
                        if len(chuncks) != 0 and len(chuncks[-1]) + len(chunck) <= self.max_chunck:
                            chuncks[-1] += content[spos:spos + len(chunck)]   #.append((str(file), spos,
                            tup = (self.chunck_ids[-1][0],
                                   self.chunck_ids[-1][1],
                                   spos + len(chunck))
                            self.chunck_ids[-1] = tup
                        else:
                            chuncks.append(content[spos:spos + len(chunck)])
                            self.chunck_ids.append((str(file), spos,
                                                    spos + len(chunck)))
                    else:
                        # If the chunk is larger than max_chunck, split it
                        start = spos
                        while start < spos + len(chunck):
                            end = min(start + self.max_chunck, spos + len(chunck))
                            chuncks.append(content[start:end])
                            self.chunck_ids.append((str(file), start, end))
                            start = end
                    spos += len(chunck)
                # spos = 0
                # epos = 0
                # chunck = ""
                # keepDef = False
                # while True:
                #     line = f.readline()
                #     if epos - spos + len(line) >= self.max_chunck:
                #         self.chunck_ids.append((str(file), spos, epos))
                #         chuncks.append(chunck)
                #         lengths.append(len(chuncks[-1]))
                #         self.length += lengths[-1]
                #         chunck = ""
                #         spos = epos
                #     if line == "":
                #         if chunck:
                #             self.chunck_ids.append((str(file), spos, epos))
                #             chuncks.append(chunck)
                #             lengths.append(len(chuncks[-1]))
                #             self.length += lengths[-1]
                #         break

                #     if line.lstrip().startswith("@"):
                #         keepDef = True
                #         self.chunck_ids.append((str(file), spos, epos))
                #         chuncks.append(chunck)
                #         lengths.append(len(chuncks[-1]))
                #         self.length += lengths[-1]
                #         chunck = ""
                #         spos = epos

                #     elif line.lstrip().startswith("def "):
                #         if keepDef:
                #             keepDef = False
                #         else:
                #             self.chunck_ids.append((str(file), spos, epos))
                #             chuncks.append(chunck)
                #             lengths.append(len(chuncks[-1]))
                #             self.length += lengths[-1]
                #             chunck = ""
                #             spos = epos

                #     chunck += line
                #     epos += len(line)

        return chuncks

    def chunck_md(self, files: list[Path]) -> list[str]:
        chuncks: list[str] = []
        for file in files:
            with open(file) as f:
                content = f.read()
                if not content:
                    continue
                tmp = re.split(r"(?<=\n)(?=#)", content)
                while True:
                    
                # self.length += len(content)
                # spos = 0
                # for chunck in tmp:
                #     if len(chunck) == 0:
                #         continue
                #     if len(chunck) <= self.max_chunck:
                #         hashts = 0
                #         while hashts != len(chunck) and chunck[hashts] == '#':
                #             hashts += 1
                #         if len(chuncks) != 0 and hashts != 1 and self.chunck_ids[-1][0] == str(file) and len(chuncks[-1]) + len(chunck) <= self.max_chunck and chuncks[-1][hashts - 1] == '#' and chuncks[-1][hashts] != '#':
                #             print("it happend")
                #             chuncks[-1] += content[spos:spos + len(chunck)]   #.append((str(file), spos,
                #             tup = (self.chunck_ids[-1][0],
                #                    self.chunck_ids[-1][1],
                #                    spos + len(chunck))
                #             self.chunck_ids[-1] = tup
                #         else:
                #             chuncks.append(content[spos:spos + len(chunck)])
                #             self.chunck_ids.append((str(file), spos,
                #                                     spos + len(chunck)))
                #     else:
                #         # If the chunk is larger than max_chunck, split it
                #         start = spos
                #         while start < spos + len(chunck):
                #             end = min(start + self.max_chunck, spos + len(chunck))
                #             chuncks.append(content[start:end])
                #             self.chunck_ids.append((str(file), start, end))
                #             start = end
                #     spos += len(chunck)
        return chuncks

    # def chunck_md(self, files: list[Path]) -> list[str]:
    #     chuncks: list[str] = []
    #     for file in files:
    #         with open(file) as f:
    #             content = f.read()
    #             if not content:
    #                 continue
    #             tmp = re.split(r"(?<=\n)(?=#)", content)
    #             self.length += len(content)
    #             spos = 0
    #             for chunck in tmp:
    #                 if len(chunck) == 0:
    #                     continue
    #                 if len(chunck) <= self.max_chunck:
    #                     hashts = 0
    #                     while hashts != len(chunck) and chunck[hashts] == '#':
    #                         hashts += 1
    #                     if len(chuncks) != 0 and hashts != 1 and self.chunck_ids[-1][0] == str(file) and len(chuncks[-1]) + len(chunck) <= self.max_chunck and chuncks[-1][hashts - 1] == '#' and chuncks[-1][hashts] != '#':
    #                         print("it happend")
    #                         chuncks[-1] += content[spos:spos + len(chunck)]   #.append((str(file), spos,
    #                         tup = (self.chunck_ids[-1][0],
    #                                self.chunck_ids[-1][1],
    #                                spos + len(chunck))
    #                         self.chunck_ids[-1] = tup
    #                     else:
    #                         chuncks.append(content[spos:spos + len(chunck)])
    #                         self.chunck_ids.append((str(file), spos,
    #                                                 spos + len(chunck)))
    #                 else:
    #                     # If the chunk is larger than max_chunck, split it
    #                     start = spos
    #                     while start < spos + len(chunck):
    #                         end = min(start + self.max_chunck, spos + len(chunck))
    #                         chuncks.append(content[start:end])
    #                         self.chunck_ids.append((str(file), start, end))
    #                         start = end
    #                 spos += len(chunck)
    #     return chuncks

    def index(self, path: Path) -> dict[str, dict[int, float]]:
        """Index all Python and Markdown files in the given path."""
        # get all the py files
        files = list(path.rglob("*.py"))
        # make the py chuncking
        chuncks = self.chunck_py(files)
        # get all the md files
        files = list(path.rglob("*.md"))
        # make the md chuncking
        chuncks += self.chunck_md(files)
        # make the avg
        if (len(chuncks) != 0):
            self.avg_doc_length = self.length / len(chuncks)
        else:
            raise ValueError("No file found in data/raw")
        self.nb_docs = len(chuncks)

        # ingest the chuncks
        for id, chunck in enumerate(chuncks):
            tf = self.ingest_chunck(id, chunck, self.chunck_ids[id][0])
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
