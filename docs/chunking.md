# chunking strategy

A Python file and a Markdown page don't break apart the same way, so the
indexer implements two distinct chunking strategies, both capped at a
configurable `max_chunk_size` (characters).

## Python (`chunk_py`)

The indexer uses textual markers as a heuristic:

- It splits the file around `@` characters and splits the portion before the
  first `@` around `def ` markers.
- Adjacent pieces from the same file are merged when they fit.
- Pieces longer than `max_chunk_size` are split at the character limit.

## Markdown (`chunk_md`)

Markdown and text files are split before lines beginning with `#`. Some
adjacent pieces are merged when they fit, while pieces longer than
`max_chunk_size` are split at the character limit. These textual heuristics
do not guarantee that each chunk is a complete function or section.

## Offsets

Every chunk keeps track of the exact `(file_path, start, end)` character span
it was read from, so retrieval results can be reported as precise character
ranges into the original file, not just "this file somewhere".
