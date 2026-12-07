# RAG Agent

A Retrieval-Augmented Generation system that answers natural-language questions
about the [vLLM](https://github.com/vllm-project/vllm) codebase.

It indexes the vLLM source tree (Python + Markdown), retrieves the most
relevant snippets for a question using a lexical search engine, and generates
a grounded answer with a small local language model (`Qwen/Qwen3-0.6B`).

## Pipeline at a glance

```
Corpus (vllm-0.10.1) --> chuncking (code | markdown) --> Index (BM25-style)
    --> Retrieve top-k --> Build context --> Generate answer (Qwen3-0.6B)
```

See [Architecture](architecture.md) for the full breakdown, [chuncking
strategy](chuncking.md) for how source files are split, [Retrieval](retrieval.md)
for how search results are ranked, [Usage](usage.md) for the CLI commands, and
[Project status](status.md) for what currently works versus what's still
broken or unimplemented.

!!! note
    This project started as a school assignment (42's RAG curriculum). This
    documentation site covers the engineering decisions in more depth than
    the assignment README, for anyone browsing the code on GitHub.
