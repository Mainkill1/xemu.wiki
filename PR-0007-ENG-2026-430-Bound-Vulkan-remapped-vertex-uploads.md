# PR #7 — ENG-2026-430: Bound Vulkan remapped vertex uploads

[PR #7](https://github.com/Mainkill1/xemu/pull/7)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Negative result
- **Current head at review:** `2c292414a8eac2f147deb997b12ff8bd1a6b3685` (`feature/eng-2026-430-s-pr06-vertex-ranges-ud8087b2e`)
- **Reviewed head:** `2c292414a8eac2f147deb997b12ff8bd1a6b3685`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `integration/eng-2026-430-s-pr06-reviewed-parent` at `c07094a5cfd2f72527cd7232be16356e34a467c6`
- **Subsystem:** Vulkan vertex uploads

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** ENG-2026-430: Bound Vulkan remapped vertex uploads
- **Why it was attempted:** Observed problem: The historical Vulkan path copied all remapped vertices even when a draw read only a subset, and repeated small dynamic-size copies in common strides added per-vertex overhead. Profiling evidence: Historical source-scoped measurements are retained below. They are not measurements of current main and do not support a new integration decision. Suspected cause: The old implementation asserted start vertex == 0 , copied the complete range, a…
- **Current/final result:** Closed historical/negative branch: bounded upload logic was explored, but the new limiting path and current-main performance were not established.
- **Lesson:** Remapped vertex uploads must be bounded to the exact valid guest/source range before performance work; correctness and current-main profiling are separate gates.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/vk/draw.c` | +43/-11 | Vulkan draw preparation/recording and the PR hot-path decision. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest vertex bytes change] --> B[Resolve source/freshness] --> C[Upload/storage ordering] --> D[Draw]
    end
    subgraph PR_7[PR #7]
        E[Guest vertex bytes change] --> F[PR #7 lifetime/bounds rule] --> G[Qualified fast path or safe fallback] --> H[Draw]
    end
```

## What changed

No new code change is proposed or merged from this branch. - Historical original: 3a44957 , authored by jessedye , common-stride specialization; current-main equivalent 4a7a9eb , stable patch ID d84bdfab0502999b34774a83ab9667807e97e39b . - Historical original: 2c292414 , authored by jessedye , required-range copy; current-main equivalent 95e5c1f , stable patch ID 2d9b580f2e1f7ba586c9d2bee3cd534c1f02446f . Main code path: hw/xbox/nv2a/pgraph/vk/draw.c ; current-main blob 726d4a7a04fe66cfe53007b59871ae150ca04f3c Commits: historical PR commits and the equivalent current-main commits above

## Result

Closed historical/negative branch: bounded upload logic was explored, but the new limiting path and current-main performance were not established.

## Lesson learned

Remapped vertex uploads must be bounded to the exact valid guest/source range before performance work; correctness and current-main profiling are separate gates.

## Avoid repeating

Do not optimize a remapped upload path before proving its bounds or inherit historical performance assumptions without a current-main profile.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu/blob/db0905eabd5a1fd0ee1a8e8eb81585db104e256e/evidence/wiki-xiso-per-test/PERFORMANCE_PR_TEMPLATE.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/bdd9effed6dc4cc30677c3d88d09b27e7b5b597c/docs/pr-metrics-20260909/data/xemu-7.json
- https://raw.githubusercontent.com/Mainkill1/xemu/586de4f32c11001c0abe072c3530236f1571b372/evidence/wiki-xiso-per-test/eng-2026-518-active-lru.csv
- `evidence/pr06-vertex-ranges`
- `evidence/active-lru-visitation/full-xiso-comparison.json`

## Related architecture

- [[Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
- [[Vulkan Renderer|Vulkan-Renderer]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #59](https://github.com/Mainkill1/xemu/pull/59)
