# Cache indexing · research record 1

**Provisional.** This record accompanies [the original brief](cache-indexing-01.md).
Discovery closed at 2026-12-31T05:47:11Z. The sole proposed subject
[`bab062c69c2c45578f3f769a6e8ad64a`](../registry/candidates/bab062c69c2c45578f3f769a6e8ad64a.json)
has two research findings.

| Question | Claim revision | Research assessment |
| --- | --- | --- |
| Which set does the policy select? | [gem5-set-index 1](../sces/records/claim/gem5-set-index--1.json) | [Address expression, units and dimensions](../sces/records/verification/gem5-set-index-research--1.json) |
| Which ways enter the candidate list? | [gem5-set-ways 1](../sces/records/claim/gem5-set-ways--1.json) | [Row width and candidate scope](../sces/records/verification/gem5-set-ways-research--1.json) |

The planned population had one subject and one scope challenge. Both were
inspected. A second comparison surfaced during inspection and stays outside
that denominator. All three leads remain open. No entity, operation or
selection depends on these revisions at this stage. No assertion about index
coverage follows from this directed search.

## Access log

Times are UTC on 2026-12-31. The execution was
`01a2ca9f-c237-71a0-83ed-67b9aaa5de07`. Use the
[inspection receipts](../sces/artifacts/cache-indexing-01/research.jsonl)
and the tool events in that execution to audit the bindings.

* **05:45:07** · Opened the developer [indexing guide](https://www.gem5.org/documentation/general_docs/memory_system/indexing_policies/)
  and [release entry](https://github.com/gem5/gem5/releases/tag/v24.1.0.0)
  via web inspection. The guide lacks an exact edition. It guided discovery
  only. The release entry displayed the tag and abbreviated commit despite
  errors in the comparison widget.
* **05:45:11–05:45:34** · Resolved the tag through GitHub to
  [63d25922a2db14643f132c0f62a224c7f7991c49](https://github.com/gem5/gem5/commit/63d25922a2db14643f132c0f62a224c7f7991c49).
  The full commit matched the release prefix. Inspected the policy,
  base, declaration, parameter definitions and skewed comparison in
  `src/mem/cache/tags/indexing_policies/` at that commit.
* **05:46:00–05:46:15** · Traced the intended caller and build declarations.
  [SConscript lines 30–34](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/SConscript#L30-L34)
  gave a build lead only. Checked the [integer helpers](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/base/intmath.hh#L57-L103)
  while challenging exceptional inputs. No upstream software was run.
* **05:46:24 and 05:46:32** · The web reader could not open
  [raw text](https://raw.githubusercontent.com/gem5/gem5/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.cc)
  or the [GitHub file view](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.cc).
  These failed paths supply no evidence.
* **05:47:10–05:47:11** · Reopened the four supporting files with GitHub
  `fetch_file` at the full commit. Each object identifier matched its first
  inspection. Hashed the complete connector-returned UTF-8 text in memory,
  including its final newline, without normalization. Checked the cited lines.
  No upstream copy is included. The two assessments share these four inspections
  and one origin. No independent corroboration is claimed.

## Challenges and rejected readings

The [planned skewed comparison](../registry/candidates/d62a62977da04d4d965188c51bdc4a00.json)
led to [way-specific extraction](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L195-L222).
That alternative defeats a generalization to every indexing policy.
The [incidental tagged lead](../registry/candidates/b47a7e3baf324594aa04b116d6b0cf6a.json)
came from checking whether the generic class could be attributed to
[BaseTags](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/Tags.py#L96-L99).
The [separate keyed class](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/tagged_entry.hh#L64-L95)
and [caller filtering](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/base_set_assoc.hh#L170-L186)
make that attribution and a guaranteed victim choice unwarranted.

The one-set and one-way boundaries were checked against the declarations.
Zero divisors and unrepresentable counts remain excluded. Equality of live
lines and ways, equal line counts with different placements, capacity versus
conflict eviction, and actual residency require separate premises. No such
outcomes were tested. Forwarding and target-specific dependencies are
inapplicable to these definition questions.

## Corrections and remaining gaps

* **05:45:34–05:45:43** · Searched gem5/gem5 issues for
  `"indexing" "SetAssociative"` (limit 20) and `"indexing" "cache" "fix"`
  (limit 25). Searched commits since 2024-12-07 for `indexing cache`,
  `SetAssociative` and `IndexingPolicy` (20 each). Empty searches do not
  establish absence.
* **05:45:58–05:45:59** · Checked [issue 2955](https://github.com/gem5/gem5/issues/2955)
  and the [block-move correction](https://github.com/gem5/gem5/commit/374e7ace051ea5836faa6feda74b43b121995a83).
  The concern reaches the chosen edition but concerns tags during moves.
  A [Ruby L1 correction](https://github.com/gem5/gem5/commit/f3a4bc8e11a5d02924e8b312820d0e153c106fcb)
  concerns different configuration paths. Neither changed the reading of
  the generic indexing methods. Keep both as recheck leads.
* **05:45:43–05:46:43** · Read [hotfix notes](https://github.com/gem5/gem5/releases/tag/v24.1.0.1),
  resolved [the hotfix commit](https://github.com/gem5/gem5/commit/c9625ce9cc5b5a90a38327de5ac0e1870974af5e)
  and compared the same four paths. The returned Git blob IDs matched.
  No claim extends to this later release.
* **05:46:44** · Web queries `site:gem5.org "v24.1.0.0" set associative cache indexing corrections errata`
  and `site:github.com/gem5/gem5 "SetAssociative" "extractSet" index changes cache`
  supplied no controlling correction in the results examined. Search snippets
  and third-party tutorials were excluded.

No unresolved contradiction was identified within these two definitions.
Additional corrections remain possible. Recheck the exact source closure
and tool history independently. Keep both claims provisional pending separate
review and authorized decisions.
