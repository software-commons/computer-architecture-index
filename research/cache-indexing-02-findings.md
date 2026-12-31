# A set for each way

**Provisional research.** The [skewed lead](../registry/candidates/d62a62977da04d4d965188c51bdc4a00.json)
now has a [candidate definition](../sces/records/claim/gem5-skew-pair--1.json)
and [research assessment](../sces/records/verification/gem5-skew-pair-research--1.json).
The [brief](cache-indexing-02.md) limits this inquiry to one comparison.
All three discovery leads remain open. There is no admission, selection
or qualification.

## A question to check by hand

Consider only the concrete address-keyed definitions at gem5 v24.1.0.0.
Assume successful construction with 64 bytes, eight bytes per entry and
two ways. Take byte addresses 0 through 127 after entry registration and
before caller filtering or replacement. The question concerns possible
entries. It does not assume that any cache was built with these parameters.

* In [study 01](cache-indexing-01-review.md), the conventional policy
  returned a single row. Its [forward lookup](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.cc#L54-L76)
  would take addresses 8 and 15 to row 1.
* The skewed [candidate loop](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L210-L222)
  uses the way in the [forward extractor](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L195-L199).
  Read the [first two branches](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L90-L109)
  after removing the three byte-offset bits. Call the low two bits x and
  the next two y. Each branch combines H(x) and H(y) by XOR. The first
  also mixes in y and the second mixes in x. The [transform](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L63-L73)
  copies the old high bit into the low position and places the XOR of both
  bits in the high position.

For addresses 8 and 15 the fields are x = 1, y = 0. The transform gives
2 and 0 respectively. The set numbers are therefore 2 in way 0 and 3 in
way 1. Address 0 gives set 0 in both ways. These two checks defeat both
a mandatory shared row and a promise of distinct set numbers. The
[header's example](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.hh#L47-L81)
uses illustrative coordinates. Neither its four-way drawing nor the
reverse address operation supplies the result. The [constructor guard](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L44-L61)
also prevents extending this reading to a two-set example.

Try the separate [placement puzzle](cache_example/placement.md). It adds
a free choice of assignment to *invented* lines. Its answers establish
nothing about actual residency, a particular caller, eviction, timing or
hardware. No upstream software was executed.

## Inspection and remaining uncertainty

Execution `01a2cb38-7d92-7bf3-bb51-b8abbf61683d` used the public GitHub
connector. Times are UTC on 2026-12-31. Discovery closed at 08:34:08.

* At 08:33:15, resolving the project tag and the full [commit](https://github.com/gem5/gem5/commit/63d25922a2db14643f132c0f62a224c7f7991c49)
  returned the same revision. No independent signature check was made.
* From 08:33:27 to 08:34:08, inspected the implementation, declaration,
  common base, configuration and integer and bitfield helpers. Repeated
  reads matched the six supporting blobs and full UTF-8 digests. The
  conventional comparison and shared files also matched all four source
  identities from study 01. The [build declaration](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/SConscript#L30-L34)
  served as a reachability lead only. The tagged key stayed outside scope.
* At 08:33:48–08:33:56, searched project issues for
  `"SkewedAssociative"` and `"skewed" "indexing"`, then commits for
  `SkewedAssociative` and `skewed indexing`, with at most 20 hits each.
  Only the last search returned a hit. Its [commit message](https://github.com/gem5/gem5/commit/f32882d4fc78af3747f81375dfd1ec3e37596c2b)
  concerns separating indexing from tags. This bounded search surfaced
  no decisive correction. Other terms, editions and errata remain open.

The [tool receipts](../sces/artifacts/cache-indexing-02/research.jsonl) and
[passage hashes](../sces/artifacts/cache-indexing-02/passages.json) record
the final inspection of each supporting file. Reopen these files at the
pinned commit and compare raw UTF-8 bytes without newline conversion. No
source content is retained. The files have a single upstream origin.
Independent inspection, review of tool history and a separate authorized
decision are required before use.
