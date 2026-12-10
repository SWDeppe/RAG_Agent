# Usage

## Install

The project uses [`uv`](https://docs.astral.sh/uv/) for dependency management.

```bash
uv sync
```

## CLI

Every command is run through the `src` module, built with
[Python Fire](https://github.com/google/python-fire):

```bash
uv run python -m src <command> [options]
```

| Command | Status | Description |
|---|---|---|
| `index` | done | Ingest `data/raw/` and build the index |
| `search` | done | Return the top-k sources for a single query |
| `answer` | done | Answer a single query using the retrieved context |
| `search_dataset` | done | Run search over a whole dataset of questions, write a `StudentSearchResults` JSON |
| `answer_dataset` | done | Generate answers for a whole dataset, write a `StudentSearchResultsAndAnswer` JSON |
| `evaluate` | done | Estimate recall@k against an answered ground-truth dataset |

See [Project status](status.md) for what's left before the mandatory part is
fully validated.

### Example

```bash
uv run python -m src index --max_chunk_size 2000
uv run python -m src search "What activation formats does the fused batched MoE layer return?" --k 5
uv run python -m src answer "What activation formats does the fused batched MoE layer return?" --k 5
```

### Dataset evaluation

```bash
uv run python -m src search_dataset --dataset_path data/datasets_public/public/UnansweredQuestions/dataset_docs_public.json --k 5 --save_directory results/
uv run python -m src evaluate --student_search_results_path results/dataset_docs_public.json --dataset_path data/datasets_public/public/AnsweredQuestions/dataset_docs_public.json
uv run python -m src answer_dataset --student_search_results_path results/dataset_docs_public.json --save_directory answers/
```

Adjust the dataset paths to their location on your machine. `evaluate` is a
local diagnostic, not the official moulinette: it compares against the first
reference source using an IoU threshold of 0.05. It expects at least one
retrieved source per question and warns about k values it cannot test; the
`0.0` placeholders for those values are not measured scores.

## Building this documentation site

```bash
uv run --group docs mkdocs serve   # live preview at http://127.0.0.1:8000
uv run --group docs mkdocs build   # static site in site/
```
