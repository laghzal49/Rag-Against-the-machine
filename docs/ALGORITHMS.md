# Algorithms with worked examples

## BM25 arithmetic

Suppose the index contains two chunks, with lengths 2 and 8 after tokenization.
Their average length is 5. Both contain `cache`; chunk 0 contains it twice and
chunk 1 once. Use k1=1.5 and b=0.75.

```text
N = 2, df(cache) = 2
IDF = ln(1 + (2 - 2 + 0.5)/(2 + 0.5))
    = ln(1.2) ≈ 0.182322

Chunk 0:
normalization = 0.25 + 0.75*(2/5) = 0.55
TF factor = 2*2.5 / (2 + 1.5*0.55) = 5/2.825 ≈ 1.769912
score ≈ 0.322693

Chunk 1:
normalization = 0.25 + 0.75*(8/5) = 1.45
TF factor = 1*2.5 / (1 + 1.5*1.45) = 2.5/3.175 ≈ 0.787402
score ≈ 0.143560
```

The short chunk with two occurrences ranks first. For a multi-term query, add
each distinct query term's contribution. Repeating the query word does not
multiply its weight in this implementation. IDF uses `log1p` for stable arithmetic.

An inverted index for this example is `{'cache': [(0, 2), (1, 1)]}`. It stores
frequency, not a TF-IDF/BM25 score, because final normalization depends on corpus
