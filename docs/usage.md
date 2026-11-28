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
| `search_dataset` | in progress | Run search over a whole dataset of questions |
| `answer_dataset` | in progress | Generate answers for a whole dataset |
| `evaluate` | in progress | Compute recall@k against a ground-truth dataset |

### Example

```bash
uv run python -m src index --max_chunck_size 2000
uv run python -m src search "What activation formats does the fused batched MoE layer return?" --k 5
uv run python -m src answer "What activation formats does the fused batched MoE layer return?" --k 5
```

## Building this documentation site

```bash
uv run --group docs mkdocs serve   # live preview at http://127.0.0.1:8000
uv run --group docs mkdocs build   # static site in site/
```
