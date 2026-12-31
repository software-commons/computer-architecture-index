# Can six lines fit in eight slots?

Start with lines **0, 1, 6, 7, 8, 14**. Then swap line **1** for line
**4**. Each layout still has eight slots, arranged in four sets of two
ways. Each line still has two choices. Which layout can hold all six?

Run the [puzzle](placement.py) from the repository root with Python 3.12.

```sh
python -B -m research.cache_example.placement 0 1 6 7 8 14
python -B -m research.cache_example.placement 0 4 6 7 8 14
```

The numbers are line IDs from 0 through 15. Repeat a line as often as
you like. It still needs one slot. You can rearrange all lines freely.
A placement succeeds if every distinct line gets a different slot
among its choices. A slot is a pair **(set, way)**. Even two slots in
the same set are distinct if their ways differ.

## The switch

| Line | Row layout, sets in ways 0 and 1 | Skew layout, sets in ways 0 and 1 |
| --- | --- | --- |
| 0 | 0, 0 | 0, 0 |
| 1 | 1, 1 | 2, 3 |
| 4 | 0, 0 | 3, 2 |
| 6 | 2, 2 | 0, 3 |
| 7 | 3, 3 | 2, 0 |
| 8 | 0, 0 | 1, 3 |
| 14 | 2, 2 | 1, 0 |

With **line 1**, the row layout fits. Sets 0 and 2 each have exactly two
lines. In the skew layout, all six lines share just five possible slots.
Way 0 offers sets 0, 1 and 2. Way 1 offers only sets 0 and 3. Even a free
choice of placement leaves one line out.

With **line 4**, the row layout fails. Lines 0, 4 and 8 all need set 0.
The other three lines cannot help them. The skew layout now fits. Give
lines 0, 4, 7 and 8 the four slots in way 0, in sets 0, 3, 2 and 1
respectively. Give 6 and 14 the slots in way 1 in sets 3 and 0.

Try `0 4`. Both fit in row set 0. Adding `8` is enough to separate the
layouts. Adding a duplicate `4` changes nothing.

## Where do those choices come from?

These are rules for a finite puzzle inspired by the [two provisional
readings](../cache-indexing-02-findings.md). Separate a line number into its
last two bits **x** and the preceding two bits **y**. The row layout
uses x for both ways. The skew layout uses the following two-bit table.

| Input | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| H(input) | 0 | 2 | 3 | 1 |

Take H(x XOR y). XOR that result with y to get the first set and with
x to get the second. This shortcut works because each output bit of H
either copies a bit or combines the two bits with XOR. The
[tests](../../tests/test_cache_placement.py) separately transform each
field and compare all 128 byte addresses at eight bytes per line.

For line 1, x is 1 and y is 0. The common value is 2, giving sets 2
and 3. For line 5, x and y both equal 1 and both ways use set 1.
A way-dependent calculation can still give equal set numbers.

## How often does the switch happen?

```sh
python -B -m research.cache_example.placement --census
```

| Population | Both fit | Row only | Skew only | Neither fits |
| --- | ---: | ---: | ---: | ---: |
| All 8,008 six-line subsets | 4,272 | 48 | 3,688 | 0 |
| All 65,536 subsets, including empty | 13,525 | 1,116 | 20,434 | 30,461 |

The model builds all feasible subsets by visiting one slot at a time. At
each step it can leave that slot unused or add one previously unplaced,
eligible line. The tests also start from every possible subset and eliminate
those containing any group with fewer choices in total than members.
The surviving subsets match the constructive results exactly. The first
row-only cases require six lines. The first skew-only cases require three.

The counts weight every subset once. They say nothing about a workload's
frequency of requests. Even a feasible assignment says nothing about
what a cache currently holds. An empty cache and a cache filled according
to that assignment have identical candidate choices. The [trace
lesson](lesson.md) adds access order and eviction rules. Neither puzzle
reports observations of gem5, a processor or a benchmark.
