# chuncking strategy

A Python file and a Markdown page don't break apart the same way, so the
indexer implements two distinct chuncking strategies, both capped at a
configurable `max_chunck_size` (characters).

## Python (`chunck_py`)

Code is split at logical boundaries instead of a blind fixed-size window, so
that a chunck stays a coherent unit (a function, with its decorators) rather
than an arbitrary slice that can cut a definition in half:

- A new chunck starts at every top-level `def ` / `async def ` line.
- Decorators (`@property`, `@staticmethod`, ...) immediately preceding a
  `def` are kept attached to the function they decorate, not left dangling
  in the previous chunck.
- Any block that would still exceed `max_chunck_size` (a single very long
  function) falls back to a hard split at the character limit, since the
  grader rejects any source longer than its `max_context_length`.

## Markdown (`chunck_md`)

Docs pages are split at top-level heading boundaries (a line starting with a
single `#`, not `##` or deeper), so a chunck corresponds to one H1 section
rather than a fixed character window or every subsection. The same
`max_chunck_size` fallback applies for sections that are too long on their
own, and the line that triggers the fallback split starts the next chunck
instead of being dropped.

## Offsets

Every chunck keeps track of the exact `(file_path, start, end)` character span
it was read from, so retrieval results can be reported as precise character
ranges into the original file, not just "this file somewhere".
