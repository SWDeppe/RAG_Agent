# Project status & known issues

This page tracks the gap between what the pipeline is designed to do (see
[Architecture](architecture.md)) and what's left before the mandatory part of
the project is fully validated. The full, up-to-date checklist lives in
[`TODO.md`](https://github.com/SWDeppe/RAG_Agent/blob/main/TODO.md) at the
repo root — this page is a short summary for anyone browsing the docs site.

## Working today

The CLI provides all six pipeline and evaluation commands:

- `index` — walks `data/raw/`, chunks `.py` and `.md` files, builds the
  term-frequency index, and persists it (via `pickle`) under
  `data/processed/`.
- `search` — loads the persisted index, scores chunks against a query, and
  returns a validated `MinimalSearchResults` object.
- `answer` — runs `search`, rebuilds the context from the retrieved source
  spans, and generates a grounded answer with `Qwen/Qwen3-0.6B`.
- `search_dataset` / `answer_dataset` — the same two steps, batched over a
  whole `RagDataset` / `StudentSearchResults` JSON file.
- `evaluate` — estimates recall against the first reference source of each
  answered question, using a same-file match and an IoU threshold of 0.05.

## Still missing or rough

- **`evaluate`** is a local diagnostic rather than the official moulinette.
  It expects at least one retrieved result per question, considers only the
  first reference source, and warns about untested k values. Its printed
  `0.0` placeholders for those values are not measured recall.
- `numpy` and `tqdm` are imported directly in the code but not declared
  directly in `pyproject.toml`'s dependencies.
- `IO.Oindex` persists the index as `pickle` under a file named
  `index.json`, which is misleading (not JSON, not diffable, not portable
  across Python/pickle versions).
- Answer generation runs on CPU and can take hours for a full dataset.

## Why this page exists

The docs describe the intended design; this page exists so the two don't
drift silently. When an item above is resolved, remove it here and from
`TODO.md` at the same time.
