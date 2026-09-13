# Benchmarking with the official attachments

## What is still required

The school's exact vLLM corpus, answered/unanswered question datasets and target
machine are needed to establish the mandatory thresholds. The supplied PDF
contains requirements and illustrative examples, not measurable ground truth.

Before comparing scores, confirm corpus path prefixes match references exactly.
Never copy official reference answers into retrieval rules, tune on private test
answers, or make the application import/call the official evaluator.

## Baseline commands

```bash
uv run python -m src index --max_chunk_size 2000
uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 5 --save_directory data/output/search_results/UnansweredQuestions
uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json \
  --k 5 --output_path data/output/recall_docs.json
```

Repeat with the exact code dataset filename provided by the school. The local
metric aids debugging. Run the school's evaluation tool yourself using the
instructions in the subject; that independent result is authoritative.

## Chunk-size experiment

Use independent directories so you can compare identical datasets against
several indices. On bash:

```bash
for size in 500 1000 1500 2000; do
  uv run python -m src index \
    --max_chunk_size "$size" \
    --index_directory "data/processed/chunks_$size" \
    --incremental=False
