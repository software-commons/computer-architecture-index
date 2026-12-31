# Why did line 0 miss?

This **synthetic, unqualified** lesson uses invented line numbers. It makes
no prediction about hardware or timing. Run the examples from the repository
root with Python 3.12. The model uses only the standard library.

## Can all the lines fit at once?

The first two numbers give the total slots and the ways (slots per set).
Divide slots by ways to get the set count. A line goes to the set given by
its number modulo that count. With four slots and two ways, even lines go
to set 0 and odd lines to set 1.

```sh
python -B -m research.cache_example.model active 4 2 0 2 4 1
python -B -m research.cache_example.model active 4 2 0 0 2 1 3
```

`active` takes a snapshot of simultaneous demand. The first group needs
three slots in set 0. The spare slot in set 1 cannot help. In the second
group, line 0 counts once and both sets fit exactly. To check demand,
compare each set's distinct count with its ways. This says nothing about
which line was evicted or whether it will be requested again.

## What happens in order?

`trace` treats each number as a successive access. Both caches start empty.
Each miss inserts the line, evicting the least recently used (LRU) line if
the set is full. Hits refresh recency. The fully associative reference
uses one LRU set with the same total slots. A dash means no eviction.

```sh
python -B -m research.cache_example.model trace 4 2 1 0 2 3 4 0
python -B -m research.cache_example.model trace 4 2 0 1 2 3 4 0
python -B -m research.cache_example.model trace 4 2 0 2 1 3 5 0
```

Predict the last access before running each command. A first access is a
**compulsory** miss, even if it evicts another line. For later accesses,
check the partitioned cache first. Classify a miss using the reference
outcome on that same access.

| Sequence | When the fifth line arrives | Last access to 0 |
| --- | --- | --- |
| `1 0 2 3 4 0` | Set 0 evicts 0. The reference evicts 1. | **Conflict** miss. The reference still has 0. |
| `0 1 2 3 4 0` | Both evict 0. | **Capacity** miss. The reference misses too. |
| `0 2 1 3 5 0` | Set 1 evicts 1. The reference evicts 0. | **Hit**. Set 0 still has 0. |

The first two traces use the same five lines. Swapping the first two
accesses changes which line the reference drops. The third trace shows
why subtracting total miss counts can hide conflicts. A reference miss
can coincide with a partitioned hit.

Try `trace 4 1 0 4 0`, then change only the ways to 2 and 4. The last
access changes from a conflict miss to a hit in both wider configurations.
Total capacity stays at four slots.

## Limits and checks

Choose 1–64 slots and a positive divisor for ways. Supply up to 64 line
numbers from 0 to 255. With no lines, demand is zero and the trace has
no steps. These bounds keep the lesson small.

With the [pinned reader](../../ADOPTION.md#records-and-replay) on
`PYTHONPATH`, run `python -B -m unittest discover -s tests -v`.
The tests compare each four-way set separately with the
[`overfill-set` fixture](../../fixtures/overfill-set/knowledge.json).
Its disputed record returns no decision. The LRU and miss classification
rules belong only to this example.
