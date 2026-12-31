# Independent review of skewed cache indexing · study 02

**Provisional.** The [independent assessment](../sces/records/verification/gem5-skew-pair-review--1.json)
supports the [ordered pair in revision 1](../sces/records/claim/gem5-skew-pair--1.json)
under the stated conditions. The two candidate slots can be in different
sets or in the same set. Their way numbers always distinguish the slots.
The [research assessment](../sces/records/verification/gem5-skew-pair-research--1.json)
and [discovery snapshot](../registry/coverage/snapshots/cache-indexing-02.json)
retain their original contents. All three leads remain open.

## Which readings survive?

Assume successful setup and registration of the concrete address-keyed
class at [the fixed gem5 revision](https://github.com/gem5/gem5/commit/63d25922a2db14643f132c0f62a224c7f7991c49)
with 64 bytes, eight bytes per entry, four sets and two ways. Consider
byte addresses 0 through 127 before any caller filters the candidates.

- The [forward lookup](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L210-L222)
  visits the ways in order. The [first two branches](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L90-L109)
  use different fields after removing the byte offset. Reversing those
  fields swaps the answer at address 8. The correct order is 2 then 3.
  Address 15 gives the same result. The conventional [comparison class](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.cc#L54-L76)
  gives row 1 for both addresses.
- The common transformed terms cancel when the two set numbers are
  XORed. The remaining XOR is zero exactly when the two input fields
  agree. This occurs on lines 0, 5, 10 and 15. The [header diagram](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.hh#L47-L81)
  illustrates one possibility. It cannot guarantee distinct rows.
- The [constructor](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L44-L61)
  excludes two sets. Neither way reaches an extra skew round. Address
  reconstruction runs along a separate path. Actual occupancy, victim
  choice, misses, timing and hardware behavior remain untested.

## Why counting slots can fail

Try the [placement puzzle](cache_example/placement.md) with seven lines.

~~~sh
python -B -m research.cache_example.placement 0 2 3 4 5 10 12
~~~

Together the seven lines can reach seven slots in the skew layout.
But line 0 is the only line that can use either slot in set 0. The other
six lines compete for just five slots, in sets 1, 2 and 3 in way 0 and
sets 1 and 2 in way 1. No rearrangement can fit them all.

The [independent calculation](../sces/artifacts/cache-indexing-02/review-calculations.json)
found 720 skew failures with enough slots in the full union but too few
for a smaller group. Each distinct line needs one slot, and every line
can move freely among its choices. Across all 65,536 subsets, both layouts
fit 13,525, the row layout alone fits 1,116, the skew layout alone fits
20,434, and neither fits 30,461. The counts include the empty subset.
These are mathematical properties of this puzzle. No simulator ran.

## Inspection and reconciliation

All times are UTC on 2026-12-31. The research execution ended at 08:36:04.
The independent Codex execution **01a2cb3e-5fb1-7352-b8d9-5dd30365ee15**
used a fresh context for the claim, its six bindings and their sources.
Both executions used GPT-6 and inspected one gem5 project lineage.

| Interval | Work |
| --- | --- |
| 08:37:53–08:40:52 | Timed independent review. The assessment and calculation were fixed before reading the research rationale or comparing the puzzle code. |
| 08:38:27–08:38:35 | The GitHub connector returned all six supporting files. The locators, reported Git blobs and full UTF-8 SHA-256 digests matched. The [original receipts](../sces/artifacts/cache-indexing-02/review.jsonl) identify the execution, tool, blob and retrieval time. |
| 08:38:35–08:39:06 | The conventional implementation, address type, build file, release notes and version definition served as checks. A proposed version header returned 404. The [version definition](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/base/version.cc#L35) gave 24.1.0.0. A search of the pinned release notes for skewed and indexing policy references found no applicable correction. |
| 08:42:02–08:42:04 | After the assessment, six fresh reads matched all 16 [recorded ranges](../sces/artifacts/cache-indexing-02/passages.json), including their byte offsets and hashes. These later reads are separate from the original receipt interval. |
| By 08:44:49.573245 | A separate matching algorithm using augmenting paths agreed with the candidate on all 131,072 layout and subset combinations. The [comparison metadata](../sces/artifacts/cache-indexing-02/review-context.json) identifies the reviewed tree and the earlier discovery snapshot. |

The same tree subsequently landed in [the study 02 merge](https://github.com/software-commons/computer-architecture-index/commit/acee72248aa2b5beb8a9dd18c7a4a49d7a632854).
The [brief](cache-indexing-02.md) sets the access and revalidation limits.
No upstream text is retained. The review checked a fixed revision and
made no independent signature check or exhaustive search of later errata.
An authorized audit of the actual tool events remains open. This record
makes no disposition, admission, scientific approval or release decision.

## Replaying the arithmetic

Run from the repository root with Python 3.12.

~~~sh
python -I -B tests/cache_indexing_02/recompute.py --check sces/artifacts/cache-indexing-02/review-calculations.json
python -B -m unittest discover -s tests -p test_skew_review.py -v
~~~

The [independent script](../tests/cache_indexing_02/recompute.py) compares
bit equations and a truth table for all 128 byte addresses. It counts
assignments in both slot orders and checks every subset for a group
with too few slots. The [tests](../tests/test_skew_review.py) check the
receipt bindings, chronology and comparison with the puzzle. Offline
replay cannot authenticate a tool event or recheck remote file bytes.
