# Computer Architecture Index

Explain how processor and memory mechanisms affect the execution of software.

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for overfill-set, require-stall, resolve-lower-level, admit-throughput-sample. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

## Why did line 0 miss?

Try the [cache lesson](research/cache_example/lesson.md) with Python 3.12.
Swap the first two accesses. The final miss changes from conflict to capacity
even though the set mapping and the five distinct lines stay the same.

~~~sh
python -B -m research.cache_example.model trace 4 2 1 0 2 3 4 0
python -B -m research.cache_example.model trace 4 2 0 1 2 3 4 0
~~~

The lesson defines its own mapping and eviction rules. It uses invented
lines and makes no hardware prediction.

## How does one simulator choose candidate slots?

Read the [research question](research/cache-indexing-01.md),
[findings](research/cache-indexing-01-findings.md) and
[review](research/cache-indexing-01-review.md). This separate study
examines two definitions in one gem5 revision. Both claims are provisional.
The [coverage snapshot](registry/coverage/snapshots/cache-indexing-01.json)
records three open leads and no admitted entities.

## Can six lines fit in eight slots?

Try the [placement puzzle](research/cache_example/placement.md). Changing
one line reverses which layout can fit all six. Both layouts allow two
choices per line. The commands show either a legal assignment or the
subset that runs out of slots.

~~~sh
python -B -m research.cache_example.placement 0 1 6 7 8 14
python -B -m research.cache_example.placement 0 4 6 7 8 14
~~~

The [follow-up question](research/cache-indexing-02.md) and
[provisional finding](research/cache-indexing-02-findings.md) examine
the skewed policy at the same gem5 revision. The puzzle adds its own
placement rule. No simulator was run. The [second snapshot](registry/coverage/snapshots/cache-indexing-02.json)
keeps all three leads open.

The [independent review](research/cache-indexing-02-review.md) checks the
six source bindings and shows why counting all available slots can miss
a conflict within a smaller group of lines. The finding remains provisional.

## Does choosing a row determine a match?

Replay the [provisional tagged lookup](sces/records/claim/gem5-tagged-lookup--1.json)
with Python 3.12 from the repository root. Only local files are needed.

~~~sh
python -B tools/replay_cache_indexing_03.py
~~~

In the [review examples](sces/artifacts/cache-indexing-03/review-calculations.json),
byte 88 selects row 3 and tag 2. Both ways hold that tag. Switching the query
flag changes which way matches while leaving the row unchanged.

The replay checks 65,536 ordered key pairs and 74,752 queries with one
designated row. The [independent review](sces/records/verification/gem5-tagged-lookup-review--1.json)
also tests 102,400 queries allowing duplicate matches and stale labels.
The first way wins a tie, so the duplicate count is part of the first-way total.

These checks cover fixed entries in the stated configuration only. They
do not run gem5, establish reachable states, predict hardware behavior,
replay separate transfer or sector controls, or authenticate the source
inspections. The replay confers no qualification.

## Intended coverage

Cache organization, memory hierarchy, instruction execution, hardware scheduling and conditional performance characteristics.

Platform and instruction set identifiers, runtime contracts and benchmark results are outside scope.

## Illustrative questions

- When can two accesses compete for one cache set?
- Which instruction dependencies limit overlap in a pipeline?

## Evidence and limitations

Processor manuals, design papers and errata should distinguish specified mechanisms from implementation assumptions. A mechanism alone cannot establish throughput on a particular system.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Computer Architecture Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
