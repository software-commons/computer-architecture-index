# Independent review of cache indexing · study 01

**Provisional.** Both definitions in [the research brief](cache-indexing-01.md)
have support within the recorded limits. This review makes no disposition,
admission or release decision. An authorized reviewer still needs to audit the
underlying tool events. The two separate Codex executions used GPT-6 and
inspected one gem5 implementation lineage.

| Review | What the definition establishes | What stays open |
| --- | --- | --- |
| [Set index, revision 1](../sces/records/verification/gem5-set-index-review--1.json) | The byte parameters, address shift, set count and mask in the concrete class | Actual configuration, invalid inputs, overrides and other policies |
| [Candidate ways, revision 1](../sces/records/verification/gem5-set-ways-review--1.json) | A single candidate row with a slot for each way | Occupancy, partition eligibility, replacement and eviction |

## Inspection record

Execution `01a2caa5-5c84-7ec3-afbd-9ce12aa349fa` began its timed review
at 05:49:31 UTC on 2026-12-31. All times below use that date and zone.
The initial evidence set comprised two claims, four sources and six dependencies.
The [calculation record](../sces/artifacts/cache-indexing-01/review-calculations.json)
identifies their exact bytes. The first assessment was fixed by 05:54:10,
before consulting the research findings, verification records or research trace.

* At 05:51:12 the GitHub connector resolved the [release tag](https://github.com/gem5/gem5/releases/tag/v24.1.0.0)
  and [full commit](https://github.com/gem5/gem5/commit/63d25922a2db14643f132c0f62a224c7f7991c49)
  to the same revision. The release page confirmed the commit prefix.
* At 05:51:22–05:51:25 GitHub `fetch_file` returned all four full UTF-8 files
  at that commit. Each contained only ASCII and ended in LF. I recalculated
  SHA-256 over the unchanged bytes and the Git object ID including the blob
  header. All eight values matched. The [safe receipts](../sces/artifacts/cache-indexing-01/review.jsonl)
  bind the tool, execution, UTC response time, Git blob, locator and digest.
  No source copies are included. No independent signature check was performed.
* Through 05:52:46 I checked the [project guide](https://www.gem5.org/documentation/general_docs/memory_system/indexing_policies/)
  and hotfix notes for [24.1.0.1](https://github.com/gem5/gem5/releases/tag/v24.1.0.1),
  [24.1.0.2](https://github.com/gem5/gem5/releases/tag/v24.1.0.2)
  and [24.1.0.3](https://github.com/gem5/gem5/releases/tag/v24.1.0.3).
  The guide lacks an exact edition. These materials served as challenge leads.
  GitHub searches used up to 25 results per query. The review records name
  the terms. No applicable correction emerged from this sample.

### Contrary readings

The [declaration at line 89](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.hh#L82-L91)
mentions a way. Its signature accepts the address alone, the class diagram
places all ways in the same set, and the [method](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/set_associative.cc#L59-L76)
returns one row. The method takes precedence over that ambiguous comment.

[Other key types](https://github.com/gem5/gem5/pull/1446),
[base parameters](https://github.com/gem5/gem5/pull/1557),
[partitioning](https://github.com/gem5/gem5/pull/765) and
[address reconstruction](https://github.com/gem5/gem5/pull/3731) challenge
broader interpretations. Neither the [store-set granularity report](https://github.com/gem5/gem5/issues/3705)
nor the [SimpleBTB report](https://github.com/gem5/gem5/issues/3188) gives
a contrary definition at this revision. These reports were read only as leads.

### Follow-up after comparison

The following checks used fresh GitHub `fetch_file` calls at the same
commit. They test boundaries and add no supporting dependencies.
The skewed route can use a way in extraction. A tagged lookup has another
key type and a caller can filter entries before choosing a victim.
The integer helpers and build declarations supplied context only.
No build or simulator was run.

| UTC | Context inspected | Git blob | Complete UTF-8 SHA-256 |
| --- | --- | --- | --- |
| 05:54:27 | [skewed_associative.cc 193–222](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/skewed_associative.cc#L193-L222) | `bef191adf06732dbcc3bc6aaa17baddad8a487e1` | `b110b676086dafa22ddbc063ef8738c9b3cb90cff2df57ac21b61bbcb197aaa1` |
| 05:54:28 | [Tags.py 92–105](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/Tags.py#L92-L105) | `9102f4b065258bb8478ccde87769c399d489b458` | `e2ebc6d6265fe804097c75fe455eb63173282c54974971e4d6122d8f46a026b8` |
| 05:54:28 | [tagged_entry.hh 64–98](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/tagged_entry.hh#L64-L98) | `41a780f279968a3e4ba20327854dc7e2a59fb9da` | `1b8b6204b421d5b1e7025c5e2fef919e9e47a9c8fd4a8061f1ac908871bcf586` |
| 05:54:28 | [base_set_assoc.hh 165–190](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/base_set_assoc.hh#L165-L190) | `fbc525f9e65490cd91863bd7126f756e11aceab6` | `0d3993cc1e8f663eab121e0f35132ad7835b59b20f433f002505579c22038393` |
| 05:54:29 | [intmath.hh 57–103](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/base/intmath.hh#L57-L103) | `566fe2dd4624133ce594031065d4b865a86be662` | `4fa714293b4d67fbb8eee20da0385cd3c8dbf4c6a5277e29a52338affbd78ec2` |
| 05:54:29 | [SConscript 28–34](https://github.com/gem5/gem5/blob/63d25922a2db14643f132c0f62a224c7f7991c49/src/mem/cache/tags/indexing_policies/SConscript#L28-L34) | `eadf6152c774b43070bdb4155b523f844f365dcd` | `774b0fedfe6ce844f1bc51bb88965b2f19ffb6fe71cae3376ec4512b6509e92b` |

At 05:54:38–05:54:39 I revisited [issue 2955](https://github.com/gem5/gem5/issues/2955),
the [block-move fix](https://github.com/gem5/gem5/commit/374e7ace051ea5836faa6feda74b43b121995a83)
and the [Ruby L1 fix](https://github.com/gem5/gem5/commit/f3a4bc8e11a5d02924e8b312820d0e153c106fcb).
They concern tag handling during a move and configuration of another model.
Neither changes the two scoped findings. This follow-up closes the review
search. New evidence or any trigger in the claim records requires rechecking.

## Arithmetic replay

From the combined repository root, use Python 3.12 with no extra packages.

```sh
python -I -B tools/replay_cache_indexing_01.py
```

The [read-only replay](../tools/replay_cache_indexing_01.py) checks the
saved input digests and compares position and address streams with the
retained results. Across 125 integer configurations, 33,295 addresses and
2,635 registered slots, the two calculation methods agreed. One-set and
one-way cases were included. Extra examples held 12 entries constant and
changed the number of ways. The controls deliberately violated a power-of-two
condition and gave different arithmetic results. No invalid constructor was
invoked. A count equal to the number of ways gives no evidence of actual
residency. Capacity and conflict evictions, timing, forwarding, target-specific
behavior and qualification remain outside this review.
