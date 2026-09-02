# Architecture and implementation map

## Read the project in this order

| File | Responsibility | Key functions/classes |
| --- | --- | --- |
| `src/models.py` | Stage contracts and validation | `Chunk`, all required models |
| `src/io_utils.py` | Exact reads, atomic JSON writes, source confinement | `read_text`, `write_json`, `within_project` |
| `src/chunking.py` | Python AST/text segmentation | `chunk_file`, `_windows` |
| `src/lexical.py` | Tokenization, postings, BM25 arithmetic | `tokenize`, `build_postings`, `BM25` |
| `src/indexing.py` | Scan, fingerprint, reuse, persist | `create_index` |
| `src/retrieval.py` | Load, search, cache | `Retriever` |
| `src/generation.py` | Verify sources, budget context, call Qwen | `Generator` |
| `src/evaluation.py` | Interval matching and macro recall | `span_iou`, `evaluate_results` |
| `src/cli.py` | Public command orchestration | `CLI` |
| `src/__main__.py` | Fire routing and final error boundary | `main` |
| `src/semantic.py` | Optional vectors and rank fusion | `build_semantic`, `SemanticIndex` |
| `src/http_api.py` | Reusable local service | `serve`, `make_handler` |

## Data flow

`data/raw` -> exact text -> `Chunk` -> term postings -> `IndexData` JSON.

`RagDataset` -> BM25 -> `MinimalSearchResults` -> `StudentSearchResults` JSON.

`MinimalSearchResults` -> verified evidence -> Qwen -> `MinimalAnswer` ->
`StudentSearchResultsAndAnswer` JSON.

`StudentSearchResults` + answered `RagDataset` -> `EvaluationReport` JSON.

The default lexical path does not import the language model at retrieval time.
The generation service can consume source spans from a previous search run;
it checks file membership, hash, and bounds before using them.

## Persistence
