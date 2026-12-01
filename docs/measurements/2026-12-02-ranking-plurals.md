# The code graph's ranking, with plurals folded: no gain

Measured on 2 December 2026, offline: no model is called. The question came from checking how adk-spec uses
codegraph. The ranking (`workspace/graph.py`, `ranked`) matches the words of a request with the words of the names
the code defines. codegraph's `words_of` keeps a plural as it is, so "base" does not match `capture_bases`. For
"rebase drops a base", `lifecycle.py` was not in the first five files. Would folding plurals rank better?

## How it was measured

- **The requests.** Each commit that is not a merge, and whose subject has four words or more once its prefix is
  dropped (`fix: phase 36 goals 1-6:`). The subject is the request.
- **The answer.** The Python files of the code that the commit changed and that are still there, from one to four,
  tests left out: the files a reading should rank first.
- **The graph.** It is built from each repository's Python files at the commit measured, as `codegraph.build` builds
  it, with no file withheld.
- **The scores, over the first 12 files ranked** (`RANKED_SHOWN`):
  - any-hit: the share of requests with one answer file ranked;
  - recall: the share of answer files ranked;
  - MRR: the mean of 1 over the place of the first answer file ranked.
- **The fold, on both sides of the match, the common words too:**
  - `ies` becomes `y` (`policies`, `policy`);
  - `sses`, `ches`, `shes`, `xes` and `zes` lose `es` (`classes`, `class`);
  - any other final `s` goes (`bases`, `base`), except in a word of three letters or fewer, or one ending in `ss`,
    `us` or `is`.

## What it gave

| Repository, commit | Requests | Files | any-hit | recall | MRR |
|---|---|---|---|---|---|
| adk-spec `636b166`, as it is | 178 | 159 | 0.888 | 0.669 | 0.566 |
| adk-spec `636b166`, plurals folded | 178 | 159 | 0.899 | 0.672 | 0.559 |
| codegraph `f624328`, as it is | 18 | 17 | 0.889 | 0.889 | 0.778 |
| codegraph `f624328`, plurals folded | 18 | 17 | 0.889 | 0.889 | 0.769 |

On adk-spec two requests of 178 gain an answer file in the first 12, and the first answer file stands lower on
average. On codegraph the fold only loses places. Both differences are within what two requests move.

## Decided

The ranking keeps the words as codegraph gives them. A fold would change what every request ranks, for no gain
measured. Measure a change to the ranking this way first: the same requests, the same files, and the four scores
for the ranking as it is and as changed.
