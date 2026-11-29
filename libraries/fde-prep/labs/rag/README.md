# larkdocs: a RAG support assistant for Larkspur (fictional shift-scheduling SaaS)

A complete retrieval-augmented generation (RAG) project, built lab by lab: ingestion of Markdown,
HTML and PDF (with tables), heading-aware chunking, local CPU embeddings (fastembed), a numpy store
and a Qdrant local store, BM25 + hybrid RRF, cross-encoder reranking, cited answers through
`get_llm()`, retrieval and answer evals, ACL filters, dedup/freshness/incremental indexing,
cost/latency measurement and LLM query rewriting.

## Setup (one command)

    uv sync && uv run python scripts/make_pdfs.py && uv run python scripts/questions_src.py

First use downloads ~330 MB of ONNX models into `.models/` (bge-small, arctic-embed-xs, MiniLM,
ms-marco MiniLM cross-encoder). No GPU needed.

## Run

    uv run pytest -q                              # offline tests (no models, no LLM)
    uv run python scripts/check_labels.py         # validate the 60 labelled questions
    uv run python evals/run_retrieval.py          # chunking x embeddings x modes table
    uv run python evals/run_answers.py --acl      # cited answers + LLM judge (cached)
    uv run python evals/run_freshness.py          # dedup, freshness, incremental re-index
    uv run python evals/run_cost.py               # per-stage latency and $ per 1,000 answers
    uv run python evals/run_rewrite.py            # stretch: LLM query rewriting

LLM backend: `get_llm()` in `src/larkdocs/llm_adapter.py` uses ANTHROPIC_API_KEY, an
OpenAI-compatible server (LLM_BASE_URL) or the logged-in Claude CLI. Every call is cached in
`.cache/llm.json`; real spend per run is appended to `.cache/llm_spend.json`.

## Layout

    data/corpus/{help,kb,api,internal,pdf}   49 documents (41 md, 6 html, 2 generated pdf)
    evals/questions.jsonl                    60 questions: 47 single, 7 multi-hop, 5 unanswerable, 1 ACL trap
    src/larkdocs/                            ingest, chunking, embed, store, bm25, rerank, retriever,
                                             generate, acl, freshness, index, pipeline, metrics, llm_cache
