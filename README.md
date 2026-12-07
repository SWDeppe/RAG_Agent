*This project has been created as part of the 42 curriculum by sdeppe.*

# RAG Agent — RAG against the machine

## Description

RAG Agent is a Retrieval-Augmented Generation (RAG) system that answers
natural-language questions about the source code and documentation of
[vLLM](https://github.com/vllm-project/vllm) (version 0.10.1).

The goal is to build the whole pipeline by hand: chunck the corpus, index it,
retrieve the most relevant passages for a question, and ask a small local
language model to answer using only those passages. Every retrieved passage is
traceable to an exact character span of the file it came from.

Main characteristics:

- **Two chuncking strategies**: Python files are split on `def` boundaries,
  Markdown files on top-level headings.
- **Lexical retrieval** in the BM25 family, with a filename boost.
- **Local generation** with `Qwen/Qwen3-0.6B` on CPU, no external API.
- **Fire-based CLI** exposing indexing, search and answering, both for single
  questions and for whole JSON datasets.

## Instructions

### Requirements

- Python 3.14 or newer (see `requires-python` in [pyproject.toml](pyproject.toml)).
- [`uv`](https://docs.astral.sh/uv/) for dependency management.
- The corpus under `data/raw/` (the vLLM 0.10.1 tree). It is not versioned in Git.

### Installation

```bash
make install        # creates the cache folders and runs `uv sync`
```

or, without `make`:

```bash
uv sync
```

The `Makefile` sets `HF_HOME` and `TMPDIR` to `/goinfre/$USER/...`, a 42 cluster
convention. Adjust those variables if you run the project elsewhere.

### Build the index

Indexing must run before any search or answer command. It writes the index to
`data/processed/index.json`.

```bash
uv run python -m src index --max_chunck_size 2000
```

### Running

```bash
uv run python -m src <command> [options]
```

(`make run` starts the same entry point without arguments, which prints the Fire help.)

| Command | Description |
|---|---|
| `index [--max_chunck_size N]` | chunck `data/raw/` (`.py` and `.md`) and build the index |
| `search QUERY --k K` | Return the top-k sources for one query (also written to `data/processed/search_output.json`) |
| `answer QUERY --k K` | Retrieve the top-k sources and generate an answer with Qwen3-0.6B |
| `search_dataset DATASET K SAVE_DIR` | Run search over a `RagDataset` JSON file and write a `StudentSearchResults` JSON file |
| `answer_dataset RESULTS SAVE_DIR` | Generate answers for a `StudentSearchResults` JSON file and write a `StudentSearchResultsAndAnswer` JSON file |
| `evaluate` | Not implemented yet (recall@k against a ground truth) |

### Development

```bash
make lint          # flake8 + mypy
make lint-strict   # flake8 + mypy --strict
make clean         # remove caches
```

### Documentation

The detailed documentation is in [docs/](docs/) and can be previewed with MkDocs:

```bash
uv run --group docs mkdocs serve   # http://127.0.0.1:8000
```

## System architecture

The pipeline has four stages, each in its own package under
[src/rag_agent/](src/rag_agent/):

| Stage | Module | Role |
|---|---|---|
| Indexing | `Index/Index.py` | Walks the corpus, chuncks each file, builds the term index and TF scores |
| Retrieval | `Search/Search.py` | Tokenizes the query, scores chuncks, returns the top-k chunck ids |
| Generation | `Answer/Answer.py` | Builds a chat prompt from the retrieved passages and generates the answer |
| Orchestration | `CLI/CLI.py`, `IO/IO.py`, `DataModels/` | Fire CLI, pickle persistence, pydantic models for the JSON formats |

```
data/raw/ (vLLM sources)
   │  Index.index  — chunck_py / chunck_md, one (file, start, end) per chunck
   ▼
data/processed/index.json  (pickled Index: chunck_ids, tfs, lengths)
   │  Searcher.search — query terms → TF·IDF sum → top-k
   ▼
MinimalSource(file_path, first_character_index, last_character_index)
   │  CLI.answer — read the character span back from the file
   ▼
Answer.answer — Qwen/Qwen3-0.6B with the passages as context → text answer
```

The index is built once and loaded at the start of each search or answer
command, so queries never re-index the corpus.

## chuncking strategy

chuncks are capped by `max_chunck_size` characters (default 2000). Each chunck
keeps its exact `(file_path, start, end)` span, so retrieval results point to
character ranges of the original file.

- **Python (`chunck_py`)**: a new chunck starts at every line whose stripped
  content begins with `def ` (this includes `async def` only if written as
  `def`; nested methods are split too). Decorators (`@...`) are kept with the
  function they decorate. A chunck that would exceed the size limit is cut at
  that limit.
- **Markdown (`chunck_md`)**: a new chunck starts at every top-level heading (a
  line starting with a single `#`). Sections that are too long are cut at the
  size limit, and the line that triggers the cut starts the next chunck.

Splitting on logical boundaries keeps a function or a doc section together,
which gives the ranker and the generator more coherent context than a
fixed-size window.

## Retrieval method

Retrieval is a lexical, BM25-like ranking implemented in `Index` and `Searcher`.

1. **Tokenization**: text is lowercased and split on `[a-z0-9]+`. Indexing and
   querying use the same rule, so `activation_formats` matches the query words
   `activation` and `formats`.
2. **Filename boost**: the tokens of the file name are added to each chunck of
   that file with a weight of 2. A chunck from `fused_batched_moe.py` therefore
   ranks higher for a query mentioning "fused batched MoE".
3. **Term frequency**: `TF = f / (f + 0.7 · (|d| / avgdl))`, where `f` is the
   (boosted) count of the term in the chunck, `|d|` the chunck length and `avgdl`
   the average chunck length. This is BM25-style saturation and length
   normalization with a fixed scaler of 0.7 and full length normalization.
4. **Inverse document frequency**: `IDF = log((N − n + 0.5) / (n + 0.5))`, where
   `N` is the number of chuncks and `n` the number of chuncks containing the term.
5. **Ranking**: for each query term found in the index, every chunck containing
   it gets `score += TF · IDF`. chuncks are sorted by score and the top-k are
   returned.

## Performance analysis

Measured with the project's own index (26 308 chuncks, 21 319 distinct terms,
`max_chunck_size = 2000`) on the public datasets in
`datasets_public/public/AnsweredQuestions/`. A retrieved chunck counts as a hit
if it comes from the same file as a ground-truth source and their character
spans overlap. This is a local approximation; the official grader may use a
different criterion.

| Dataset | Questions | Recall@1 | Recall@5 | Recall@10 | Avg. search latency |
|---|---|---|---|---|---|
| Docs (`dataset_docs_public.json`) | 100 | 58.0 % | 85.0 % | 88.0 % | ~13 ms |
| Code (`dataset_code_public.json`) | 99 | 37.4 % | 64.6 % | 70.7 % | ~17 ms |

Indexing the whole vLLM tree took about 3 seconds on the development machine.
Search is fast because only the postings of the query terms are visited.
Answer generation is much slower: `Qwen3-0.6B` runs on CPU with up to 512 new
tokens per answer, so `answer` and `answer_dataset` are dominated by the model.
Its latency was not measured.

Project targets: recall@5 of at least 80 % on docs and 50 % on code. Both are
met by this local measurement. Recall@1 stays low on code, so the right file is
often found but not the most precise passage.

## Design decisions

- **Lexical retrieval instead of embeddings.** It needs no extra model, indexes
  in seconds, and works well for identifier-heavy queries. Semantic embeddings
  and hybrid retrieval are listed as possible bonuses in [TODO.md](TODO.md).
- **Filename boost.** In a large codebase, file names summarize content well,
  and domain vocabulary repeats across many files.
- **Character-span offsets instead of stored text.** The index stays small, and
  the generator reads the exact passage from disk when needed.
- **Structure-aware chuncking** (`def` for Python, headings for Markdown) rather
  than one fixed window for everything.
- **Small local model, loaded in-process.** `Qwen/Qwen3-0.6B` runs on CPU through
  `transformers`, so the project needs no GPU and no inference server. The system
  prompt asks the model to answer only from the context and to say when the
  answer is missing.
- **Pickle persistence of the index.** It is simple and fast to load, but only
  safe for files produced locally.
- **Fire CLI.** Every public method of `CLI` becomes a command with its options,
  with no argument-parsing code to maintain.

## Challenges faced

- **Identifiers in queries.** Natural-language questions and snake_case code
  identifiers do not match as whole words. A shared tokenizer that splits on
  non-alphanumeric characters solved this.
- **chunck boundaries cutting code in half.** Fixed-size chuncks often split a
  function. Splitting on `def` and keeping decorators attached fixed most cases.
  Very long functions still need the hard size cut.
- **Negative IDF.** The IDF formula gives negative values for terms present in
  more than half of the chuncks, which lowers the score of chuncks containing
  them. This is a known limitation of the formula and is not corrected yet.
- **Code versus docs.** Code questions reach 64.6 % recall@5 against 85 % for
  docs. Code vocabulary repeats across many files, so the filename boost and
  term frequency help less there.
- **Pickle in a file named `index.json`.** The index is stored as pickle, which
  is not JSON. This is confusing and is noted in [docs/status.md](docs/status.md).
- **Empty corpus.** Indexing when `data/raw/` contains no `.py` or `.md` file
  raises a clear `ValueError`.

## Example usage

```bash
# 1. Build the index (about 3 seconds)
uv run python -m src index --max_chunck_size 2000

# 2. Retrieve the top-3 sources for one question
uv run python -m src search "What HTTP endpoint is used to dynamically load a LoRA adapter in vLLM?" --k 3
```

Output (shortened):

```
retrieved_sources=[MinimalSource(file_path='data/raw/vllm-0.10.1/docs/features/lora.md',
                                 first_character_index=3843, last_character_index=5716), ...]
```

```bash
# 3. Answer one question from the retrieved context (loads Qwen3-0.6B)
uv run python -m src answer "What HTTP endpoint is used to dynamically load a LoRA adapter in vLLM?" --k 5

# 4. Run retrieval over a full dataset of questions
uv run python -m src search_dataset datasets_public/public/AnsweredQuestions/dataset_docs_public.json 5 results/

# 5. Generate answers for those search results
uv run python -m src answer_dataset results/dataset_docs_public.json answers/
```

Commands 1, 2 and 4 were run while writing this README. Commands 3 and 5 were
not run, because they load the language model.

## Resources

### References

- [vLLM documentation](https://docs.vllm.ai/) and [vLLM repository](https://github.com/vllm-project/vllm): the corpus
- Robertson, S. and Zaragoza, H., *The Probabilistic Relevance Framework: BM25 and Beyond* (2009): the ranking formula
- [Qwen/Qwen3-0.6B model card](https://huggingface.co/Qwen/Qwen3-0.6B): the generation model
- [Hugging Face Transformers documentation](https://huggingface.co/docs/transformers): model and tokenizer loading, chat templates
- [Python Fire](https://github.com/google/python-fire): the command-line interface
- [Pydantic documentation](https://docs.pydantic.dev/): validation of the JSON data models
- [uv documentation](https://docs.astral.sh/uv/): dependency management
- [MkDocs](https://www.mkdocs.org/) and [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/): the documentation site

### Use of AI

- **Claude** (Anthropic) generated the first MkDocs documentation under
  [docs/](docs/) and co-wrote the working-session plan in [TODO.md](TODO.md),
  according to the git history.
- **GitHub Copilot** (an AI assistant using Copilot SDK in VS Code) wrote this
  README. It ran the project's commands and a local recall@k script on the
  public datasets to produce the performance figures.
- The **Qwen3-0.6B** model is part of the project itself: it generates the answers
  at runtime. No AI is used to build or rank the index.
