# Data models and JSON contracts

The authoritative definitions live in `src/models.py`. Every external envelope
uses Pydantic v2 validation before processing or saving.

## Models required by the subject

| Model | Fields | Purpose |
| --- | --- | --- |
| `MinimalSource` | `file_path: str`, `first_character_index: int`, `last_character_index: int` | Exact source location |
| `UnansweredQuestion` | `question_id: str` with UUID default, `question: str` | One input question |
| `AnsweredQuestion` | Unanswered fields plus `sources: list[MinimalSource]`, `answer: str` | Reference question |
| `RagDataset` | `rag_questions: list[AnsweredQuestion \| UnansweredQuestion]` | Input dataset envelope |
| `MinimalSearchResults` | `question_id`, `question`, `retrieved_sources: list[MinimalSource]` | One search result |
| `MinimalAnswer` | Search-result fields plus `answer: str` | One generated answer |
| `StudentSearchResults` | `search_results: list[MinimalSearchResults]`, `k: int` | Search output envelope |
| `StudentSearchResultsAndAnswer` | `search_results: list[MinimalAnswer]`, `k: int` | Answer output envelope |

Do not interchange the reference field `sources` and output field
`retrieved_sources`. `question_id` joins predictions to references: preserving it
matters more than dataset order. Single questions receive fresh UUIDs. If an
unanswered dataset has no IDs, generating IDs independently in two separate
files cannot provide a reliable evaluation join; official references should
supply shared IDs.

## Unanswered and answered input examples

```json
{
  "rag_questions": [
    {"question_id": "q1", "question": "How is caching enabled?"}
  ]
}
```

```json
{
  "rag_questions": [
    {
      "question_id": "q1",
      "question": "How is caching enabled?",
      "sources": [
        {
          "file_path": "data/raw/demo/cache.md",
          "first_character_index": 0,
