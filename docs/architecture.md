# Architecture

The system is split into four stages, each a separate module under `src/rag_agent/`:

| Stage | Module | Responsibility |
|---|---|---|
| Indexing | `Index/` | Walk the corpus, chunck each file, build a searchable term index |
| Retrieval | `Search/` | Score chuncks against a query and return the top-k sources |
| Generation | `Answer/` | Build a prompt from retrieved sources and query `Qwen/Qwen3-0.6B` |
| Orchestration | `CLI/` | Expose everything as a [Python Fire](https://github.com/google/python-fire) CLI |

## Data flow

1. `index` walks `data/raw/`, splits every file into chuncks (see
   [chuncking strategy](chuncking.md)), and builds an inverted index mapping
   each term to the chuncks that contain it, with a precomputed term-frequency
   score per chunck.
2. `search`/`search_dataset` tokenize a question the same way the corpus was
   tokenized, look up the matching chuncks, combine term-frequency with
   inverse document frequency (see [Retrieval](retrieval.md)), and return the
   top-k chuncks as `(file_path, first_character_index, last_character_index)`.
3. `answer`/`answer_dataset` take those retrieved sources, read back the
   corresponding text, and hand it to `Qwen/Qwen3-0.6B` as context for a
   grounded answer.

## Why a small local model

`Qwen/Qwen3-0.6B` is loaded directly via `transformers`
(`AutoModelForCausalLM` + `AutoTokenizer`), CPU-only. At this scale, running
it in-process avoids the complexity of a separate inference server while
keeping the whole pipeline runnable on modest hardware.
