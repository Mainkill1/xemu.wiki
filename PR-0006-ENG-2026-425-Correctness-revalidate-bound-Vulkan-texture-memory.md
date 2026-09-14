# PR #6 — ENG-2026-425 Correctness: revalidate bound Vulkan texture memory on S

[PR #6](https://github.com/Mainkill1/xemu/pull/6)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `c1462ad7d88a1d9d20c42ee70ed3661276039aba` (`feature/eng-2026-425-s-pr03-texture-coherence-u1b7aa862`)
- **Reviewed head:** `c1462ad7d88a1d9d20c42ee70ed3661276039aba`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-425-s-pr03-reviewed-parent` at `46c4ed6647a4d72cff4f85a42a8d6bef897a5061`
- **Subsystem:** Vulkan texture / failure handling

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-425 Correctness: revalidate bound Vulkan texture memory on S
- **Why it was attempted:** Observed problem: Vulkan texture memory can change without a texture-state command. The historical S branch found that successful revalidation left possibly dirty set, so later unchanged draws repeatedly rehashed and rebound the texture. Profiling evidence: The historical production probe on c146 recorded 439,138 to 19,680 texture hashes, 348,785 to 1,354 bound-dirty gates, and 438,850 to zero successful completions retaining a dirty hint. The probe write…
- **Current/final result:** Closed historical branch blocked on the broader error-propagation contract later established by PR #11.
- **Lesson:** Bounding Vulkan texture memory is only safe when preparation can return failure to callers without losing retry state; the error-capable contract is part of the correctness fix.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/texture-state.h` | +35/-0 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +55/-10 | Texture source identity, cache, upload, binding, or freshness path. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-vk-texture-state.c` | +86/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest texture state] --> B[Compute source/layout] --> C[Upload/cache decision] --> D[Draw]
    end
    subgraph PR_6[PR #6]
        E[Guest texture state] --> F[PR #6 layout/identity rule] --> G[Validated reuse/copy/fallback] --> H[Draw]
    end
```

## What changed

Current main already includes 72a870176 bound-memory revalidation and 1733d165 successful hint retirement. - Historical c146 adds a state helper, five helper tests, boolean upload outcome, and retry propagation; those files are absent from db0905. - No source change is proposed in this PR while the prerequisite contract is unresolved. Main code path: hw/xbox/nv2a/pgraph/vk/texture.c ; historical-only texture-state.h and tests/unit/test-xbox-vk-texture-state.c Commits: historical head c1462ad7 · current scan 72a87017 · current retirement 1733d165 · archive head

## Result

Closed historical branch blocked on the broader error-propagation contract later established by PR #11.

## Lesson learned

Bounding Vulkan texture memory is only safe when preparation can return failure to callers without losing retry state; the error-capable contract is part of the correctness fix.

## Avoid repeating

Do not add bounds checks that fail internally while callers continue as if preparation succeeded or clear the dirty state needed for retry.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/production-path-summary.json
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/xiso-per-test.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/REPORT.md
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/retail-results.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/QUALIFICATION-SUMMARY.json
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/xiso-expanded-per-test.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/xiso-expanded-group-summary.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/xiso-results.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/xiso-group-summary.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/production-path-xiso-records.csv
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/verify-texture-revalidation-probe.py
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/RUN-MANIFEST.json
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/known-parent-failures.json
- https://github.com/Mainkill1/xemu/blob/258e201cab493d519e30244e78ac9a3cfcf52da3/evidence/eng-2026-425-pr6-texture-dirty-hint/SHA256SUMS

## Related architecture

- [[Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #11](https://github.com/Mainkill1/xemu/pull/11)
