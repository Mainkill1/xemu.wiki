# PR #14 — NV2A: fix compressed cubemap face stride and bordered mips

[PR #14](https://github.com/Mainkill1/xemu/pull/14)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `a1645a8612b6222437e2da17915258412a9beee0` (`fix/eng-2026-523-cumulative-s-native-gl-s3tc-border-mips-u393db700`)
- **Reviewed head:** `a1645a8612b6222437e2da17915258412a9beee0`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `main` at `f738796284d374f1cf22b05a6f5f643268fc8ab0`
- **Subsystem:** NV2A texture / layout

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** NV2A: fix compressed cubemap face stride and bordered mips
- **Why it was attempted:** Observed problem: Cubemap physical layout was being interpreted through multiple arithmetic paths. Tiny compressed 1x1 and 2x2 faces could collapse to a zero-byte face stride, bordered mip crop was not derived per mip, and the sampled LOD clamp could also reduce the physical storage-level count used for cubemap layout. Profiling evidence: This patch began from a correctness oracle rather than a performance hot path. Previous-main OpenGL reproduced the tin…
- **Current/final result:** Closed/HOLD historical texture-layout repair with correctness evidence and a required effectively-neutral performance result.
- **Lesson:** Compressed cubemap face stride and bordered mip layout require exact shared texture-layout math; correctness fixes should meet a neutral performance gate rather than being justified by speed.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/pgraph/gl/texture.c` | +13/-38 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture-layout.h` | +157/-0 | Shared texture byte-span, mip, and face-layout calculations. |
| `hw/xbox/nv2a/pgraph/texture.c` | +13/-7 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/texture.h` | +1/-20 | Texture source identity, cache, upload, binding, or freshness path. |
| `hw/xbox/nv2a/pgraph/vk/texture.c` | +4/-27 | Texture source identity, cache, upload, binding, or freshness path. |
| `tests/unit/meson.build` | +1/-0 | Focused/regression validation for the implementation contract. |
| `tests/unit/test-xbox-pgraph-texture-layout.c` | +203/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest texture state] --> B[Compute source/layout] --> C[Upload/cache decision] --> D[Draw]
    end
    subgraph PR_14[PR #14]
        E[Guest texture state] --> F[PR #14 layout/identity rule] --> G[Validated reuse/copy/fallback] --> H[Draw]
    end
```

## What changed

Add shared checked cubemap face-stride and bordered-mip crop helpers. - Preserve storage levels before applying the sampling LOD clamp. - Route common texture length, OpenGL face addressing, and Vulkan layer sizing through the shared face-stride calculation. - Add focused layout tests covering small BC faces, borders, LOD-clamped storage, format sizing, invalid inputs, and overflow. Main code path: hw/xbox/nv2a/pgraph/texture-layout.h , texture.c , gl/texture.c , vk/texture.c , and tests/unit/test-xbox-pgraph-texture-layout.c Commits: https://github.com/Mainkill1/xemu/commit/a1645a8612b6222437e2da17915258412a9beee0

## Result

Closed/HOLD historical texture-layout repair with correctness evidence and a required effectively-neutral performance result.

## Lesson learned

Compressed cubemap face stride and bordered mip layout require exact shared texture-layout math; correctness fixes should meet a neutral performance gate rather than being justified by speed.

## Avoid repeating

Do not duplicate layout formulas per backend or accept a layout repair that regresses unaffected paths beyond the established gate.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- https://github.com/Mainkill1/xemu-perf-tests/blob/e36fea6dff0a9598e2bdb796235f152555bcc120/docs/evidence/pr14-current-main-20260910/retail/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/e36fea6dff0a9598e2bdb796235f152555bcc120/docs/evidence/pr14-current-main-20260910/retail/metrics.csv
- https://github.com/Mainkill1/xemu-perf-tests/blob/1f5cc9d8629df9a9157d676c39545595e799a37a/docs/evidence/baseline-campaign-20260909/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/e36fea6dff0a9598e2bdb796235f152555bcc120/docs/evidence/pr14-current-main-20260910/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/blob/7d575a781644110f32fc40a0403ab96bf7fda36b/docs/evidence/pr14-current-main-20260910/retail/pipeline-prepare/REPORT.md
- https://github.com/Mainkill1/xemu-perf-tests/pull/23
- https://github.com/Mainkill1/xemu/blob/main/evidence/wiki-xiso-per-test/PERFORMANCE_PR_TEMPLATE.md
- `docs/evidence/pr14-current-main-20260910/retail/REPORT.md`
- `docs/evidence/pr14-current-main-20260910/retail/metrics.csv`
- `docs/evidence/baseline-campaign-20260909/REPORT.md`
- `docs/evidence/pr14-current-main-20260910/REPORT.md`
- `docs/evidence/pr14-current-main-20260910/retail/pipeline-prepare/REPORT.md`

## Related architecture

- [[NV2A-Graphics-Architecture]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]

**Related PRs referenced by this PR:**
- [PR #67](https://github.com/Mainkill1/xemu/pull/67)
