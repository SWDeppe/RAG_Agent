from ..Index.Index import Index
import numpy as np
import re


class Searcher:
    @staticmethod
    def search(query: str, k: int, indexer: Index) -> list[int]:
        terms = re.findall(r"[a-z0-9]+", query.lower())
        scores: dict[int, float] = {}
        for term in terms:
            tf = indexer.tfs.get(term)
            if tf is None:
                continue  # terme absent du corpus, on ignore
            idf = Searcher.IDF(indexer.nb_docs, len(tf))
            for chunck_id, tf_value in tf.items():
                scores[chunck_id] = scores.get(chunck_id, 0.0) + tf_value * idf
        ret: list[int] = []
        sscores = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        for i in range(min(len(sscores), k)):
            ret.append(sscores[i][0])

        return ret

    @staticmethod
    def IDF(nb_docs: int, nb_docs_with_t: int) -> float:
        res = np.log((nb_docs - nb_docs_with_t + 0.5)
                     / (nb_docs_with_t + 0.5))
        if not isinstance(res, float):
            raise TypeError(
                "numpy failed to generate a logarithmic result"
            )
        return res
