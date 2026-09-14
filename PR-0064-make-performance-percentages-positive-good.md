# PR #64 — docs: make performance percentages positive-good

[PR #64](https://github.com/Mainkill1/xemu/pull/64)

## Status

- **GitHub state:** Merged
- **Disposition at review:** Merged
- **Current head at review:** `0fcc09552af87fcfd26f41659cdb37d2a32b9fdb` (`docs/improvement-percent-reporting`)
- **Reviewed head:** `0fcc09552af87fcfd26f41659cdb37d2a32b9fdb`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `137a0b9c22df6906c351c06cf5797d9104546598`
- **Subsystem:** Testing / performance reporting

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** make performance percentages positive-good
- **Why it was attempted:** Post-merge policy update (2026-09-10): This PR's positive-good Improvement % convention remains current. Its earlier removal of Mermaid prompts has since been superseded: PERFORMANCE PR TEMPLATE.md now requires separate Current / Before and Candidate / After Mermaid processing-flow diagrams when a patch changes how work or data moves through the system.
- **Current/final result:** Merged documentation/reporting convention; no emulator runtime behavior changed.
- **Lesson:** Performance percentages need one reader-facing sign convention: positive means favorable and negative means unfavorable, with the formula selected by whether higher or lower raw values are better.

## Code impact

No implementation-bearing source/header/test/build/config/UI files were reported. This PR is documentation/evidence-only; use the Docs / evidence section for its working-material location.

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_64[PR #64]
        E[Development/performance evidence] --> F[PR #64 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “make performance percentages positive-good”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Merged documentation/reporting convention; no emulator runtime behavior changed.

## Lesson learned

Performance percentages need one reader-facing sign convention: positive means favorable and negative means unfavorable, with the formula selected by whether higher or lower raw values are better.

## Avoid repeating

Do not publish raw percentage deltas where “positive” means improvement for throughput but regression for latency.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `evidence/wiki-xiso-per-test/`

## Related architecture

- [[Performance-Methodology]]
