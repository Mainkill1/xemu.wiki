# PR #17 — ENG-2026-523: Publish repair-series qualification evidence

[PR #17](https://github.com/Mainkill1/xemu/pull/17)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `fa496900e156abd893168c351cc8cbfd8a5e3755` (`evidence/eng-2026-523-pr15-cubemap`)
- **Reviewed head:** `fa496900e156abd893168c351cc8cbfd8a5e3755`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `586de4f32c11001c0abe072c3530236f1571b372`
- **Subsystem:** Testing / evidence

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-523: Publish repair-series qualification evidence
- **Why it was attempted:** This branch publishes compact, sanitized qualification evidence for the repair series. Every packet records exact source and artifact identities, recipes, grouped and per-test XISO results, Morrowind/PGR2 cadence and frame tails, resource measurements, known failures, cleanup, limitations, and SHA-256 manifests.
- **Current/final result:** Closed evidence-only branch that published the repair-series qualification artifacts without changing emulator behavior.
- **Lesson:** Qualification evidence should be compact, sanitized, and separate from emulator code so reviewers can audit results without changing the tested binary.

## Code impact

No implementation-bearing source/header/test/build/config/UI files were reported. This PR is documentation/evidence-only; use the Docs / evidence section for its working-material location.

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Development/performance evidence] --> B[Ambiguous or moving reference] --> C[Review decision] --> D[Future work]
    end
    subgraph PR_17[PR #17]
        E[Development/performance evidence] --> F[PR #17 workflow rule] --> G[Stable/interpretable record] --> H[Future work]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “ENG-2026-523: Publish repair-series qualification evidence”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed evidence-only branch that published the repair-series qualification artifacts without changing emulator behavior.

## Lesson learned

Qualification evidence should be compact, sanitized, and separate from emulator code so reviewers can audit results without changing the tested binary.

## Avoid repeating

Do not mix evidence-only publication with runtime fixes or duplicate every raw result into the PR body.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `evidence/eng-2026-425-pr6-texture-dirty-hint/`
- `evidence/eng-2026-432-pr9-fence-fastpath-baseline-v2/`
- `evidence/eng-2026-489-pr11-vulkan-failure-propagation/`
- `evidence/eng-2026-523-pr14-small-cubemap-stride/`
- `evidence/eng-2026-523-pr15-cubemap/`
- `evidence/eng-2026-523-pr18-linear-span/`
- `evidence/wiki-xiso-per-test/`

## Related architecture

- [[Performance-Methodology]]

**Related PRs referenced by this PR:**
- [PR #6](https://github.com/Mainkill1/xemu/pull/6)
- [PR #11](https://github.com/Mainkill1/xemu/pull/11)
- [PR #14](https://github.com/Mainkill1/xemu/pull/14)
- [PR #15](https://github.com/Mainkill1/xemu/pull/15)
- [PR #18](https://github.com/Mainkill1/xemu/pull/18)
