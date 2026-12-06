# Project status & known issues

This page tracks the gap between what the pipeline is designed to do (see
[Architecture](architecture.md)) and what's left before the mandatory part of
the project is fully validated. The full, up-to-date checklist lives in
[`TODO.md`](https://github.com/SWDeppe/RAG_Agent/blob/main/TODO.md) at the
repo root — this page is a short summary for anyone browsing the docs site.

## Working today

All six CLI commands except `evaluate` run end to end:

- `index` — walks `data/raw/`, chunks `.py` and `.md` files, builds the
  term-frequency index, and persists it (via `pickle`) under
  `data/processed/`.
- `search` — loads the persisted index, scores chunks against a query, and
  returns a validated `MinimalSearchResults` object.
- `answer` — runs `search`, rebuilds the context from the retrieved source
  spans, and generates a grounded answer with `Qwen/Qwen3-0.6B`.
- `search_dataset` / `answer_dataset` — the same two steps, batched over a
  whole `RagDataset` / `StudentSearchResults` JSON file.

## Still missing or rough

- **`evaluate`** is a stub (`NotImplementedError`) — no local recall@k yet,
  so iterating on retrieval quality still requires the real grading
  moulinette.
- **`README.md`** and **`Makefile`** are empty, both required by the 42
  subject.
- `pydantic`, `numpy` and `tqdm` are imported directly in the code but not
  declared in `pyproject.toml`'s dependencies — they only resolve today as
  transitive dependencies of `transformers`.
- `IO.Oindex` persists the index as `pickle` under a file named
  `index.json`, which is misleading (not JSON, not diffable, not portable
  across Python/pickle versions).
- `Index.index` divides by the number of chunks to compute the corpus
  average length; an empty corpus (no `.py`/`.md` files found) raises a
  `ZeroDivisionError` instead of a clear error.
- `IO.getUnansweredQuestions` is dead code (dataset loading now goes through
  each pydantic model's `from_json` classmethod) and still carries an
  inverted validation condition from an earlier version — safe as long as it
  stays unused, but should be deleted or fixed.

## Why this page exists

The docs describe the intended design; this page exists so the two don't
drift silently. When an item above is resolved, remove it here and from
`TODO.md` at the same time.
