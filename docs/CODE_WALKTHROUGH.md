# Code walkthrough

Read this alongside the actual files. The explanation follows function names
rather than brittle line numbers, so small formatting changes do not invalidate it.

## `models.py`: enforce contracts before doing work

`MinimalSource` contains the exact path and two nonnegative offsets.
`check_span()` runs after parsing and rejects a reversed range. It intentionally
does not impose the retrieved-source 2000-character limit: reference sources can
be wider. `Chunk.check_text()` imposes that limit on indexed evidence and checks
that the text length equals the span width.

`UnansweredQuestion` generates a UUID only if the input has no question ID.
`AnsweredQuestion` adds reference sources and an answer. `RagDataset` accepts
either form. The answered type appears first in the union; a full answered row
retains its extra fields through Pydantic validation.

`MinimalSearchResults` and `MinimalAnswer` describe a single query result.
Their two `Student...` envelopes add the requested k around a list of results.
`Chunk.source()` explicitly constructs only source fields, keeping internal
text/context metadata out of the evaluator output.

`IndexedFile` stores one hash and its chunks. `IndexData` stores the version,
chunking configuration, ordered file mapping, lengths and postings.
`QuestionRecall` makes failures inspectable; `EvaluationReport` aggregates them.

## `io_utils.py`: small resource-management helpers

`read_text()` uses a context manager and `newline=""`. Python normally translates
CRLF in text reads; disabling translation preserves the exact original offsets.

`read_model()` passes the JSON string to the requested Pydantic model. It is
generic: a caller specifying `RagDataset` gets a statically typed `RagDataset`.

`write_json()` accepts either a Pydantic model or plain JSON-compatible data.
It creates the destination parent, writes a temporary sibling, closes the file,
and replaces the destination. A `finally` block removes a leftover temporary
file if an error prevented replacement. This protects against publishing a
half-written output, though it is not a multi-file database transaction.

`within_project()` resolves a source path and ensures it remains under the
project root after following any symlinks. `check_k()` rejects negative k and
booleans; k=0 is intentionally valid.

## `chunking.py`: preserve content while choosing boundaries

`_windows()` receives an original text plus a `[start,end)` region. It proposes
a stop at the character limit. For a long region it prefers a newline in the
second half of that window. It records non-whitespace spans, then starts the
next window before the previous end to create overlap. `max(start+1,...)`
guarantees progress, even with a tiny configured limit.

`_python_sections()` builds an array of cumulative line lengths. It parses the
AST and walks declarations. For a decorated declaration it chooses the earliest
decorator line. It adds starts and ends to a set, then sorts the boundaries.
Nested methods are included. Invalid syntax falls back to the full-file region.
The labels provide nearby declaration names for ranking only.

`_text_sections()` walks lines while tracking backtick/tilde fences. A heading
