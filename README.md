# Computer Architecture Index

Explain how processor and memory mechanisms affect the execution of software.

The [adoption proposal](ADOPTION.md) includes executable, synthetic examples for overfill-set, require-stall, resolve-lower-level, admit-throughput-sample. The charter below describes intended coverage. Research, protected adoption, qualification and distribution remain open.

## Intended coverage

Cache organization, memory hierarchy, instruction execution, hardware scheduling and conditional performance characteristics.

Platform and instruction set identifiers, runtime contracts and benchmark results are outside scope.

## Illustrative questions

- When can two accesses compete for one cache set?
- Which instruction dependencies limit overlap in a pipeline?

## Evidence and limitations

Processor manuals, design papers and errata should distinguish specified mechanisms from implementation assumptions. A mechanism alone cannot establish throughput on a particular system.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)
