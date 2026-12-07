# Retrieval

Search is a lexical ranking model in the BM25 family: term frequency (TF),
normalized by chunck length against the corpus average, combined with inverse
document frequency (IDF) so rare, discriminating terms count for more than
common ones.

## Tokenization

Both indexing and querying share the same tokenizer: lowercase, then split on
`[a-z0-9]+`. This matters more than it sounds — a naive whitespace split
would index `activation_formats` as a single token, while a natural-language
question tokenizes it as two separate words (`activation`, `formats`). The
shared regex tokenizer keeps indexing and querying consistent, and
snake_case identifiers (very common in source code) match the way a human
would phrase a question about them.

## Filename signal (field boosting)

For source code, the file name is often the most reliable one-line summary
of what a file is about — more reliable, in practice, than raw term
frequency in a codebase where the same domain vocabulary repeats across many
files. Each chunck's indexed terms include the tokens from its file name, with
an inflated synthetic frequency, so a chunck from `fused_batched_moe.py` gets
a real edge on a query mentioning "fused batched MoE" even if those exact
words aren't dense in the chunck's own text.

This is a simplified approximation of **BM25F** (the standard multi-field
extension of BM25, used in real search engines to weight a document's title
differently from its body) — rather than a true per-field BM25F computation,
the file name is folded into the same term-frequency count with a higher
weight.

## Ranking

For a query, only the terms that appear in the query are looked up (not the
whole vocabulary): for each, the chuncks containing it get
`score += TF(term, chunck) * IDF(term)`. chuncks are then sorted by total score
and the top-k are returned.
