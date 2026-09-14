# PR #1 — ENG-2026-523 Fix: restore bounded PCI report completions for retail games

[PR #1](https://github.com/Mainkill1/xemu/pull/1)

## Status

- **GitHub state:** Closed unmerged
- **Disposition at review:** Historical / not merged
- **Current head at review:** `495a645cf93458242c447f8bd24ecd82d0e4ac7a` (`fix/eng-2026-523-issue51-game-transition-freeze-u45768198`)
- **Reviewed head:** `495a645cf93458242c447f8bd24ecd82d0e4ac7a`
- **Last reviewed:** 2026-09-14 UTC
- **Base:** `Full-Speed` at `e7bf825d9cf073b38c52f7fba73efd08509913af`
- **Subsystem:** NV2A reports / DMA

**Review freshness:** this page records the final/known PR head at review time. If the PR is reopened or rewritten, re-review before relying on implementation details.

## At a glance

- **What it changes:** restore bounded PCI report completions for retail games
- **Why it was attempted:** Halo freezes at its main menu and Morrowind freezes when skipping the new-game cinematic on Full-Speed because the report-DMA whitelist rejects their IN MEMORY PCI-target descriptor. Both renderers return without writing the completion record. Accept PCI destinations through the same bounded unified-RAM mapping as NVM; retain class, address, DMA-limit, RAM-end, and report-size checks. Addresses Forgejo issue 51 and the compatibility regression in Forgejo…
- **Current/final result:** Closed unmerged after targeted causality validation: Halo/Morrowind transitions were repaired in both renderers, but integration/release gates remained pending and no performance claim was made.
- **Lesson:** Valid IN_MEMORY PCI report destinations must be accepted through the same bounded unified-RAM mapping as NVM; preserve class, address, DMA-limit, RAM-end, and report-size validation rather than rejecting a valid target class.

## Code impact

| Implementation file | Δ | Why it matters |
| --- | ---: | --- |
| `hw/xbox/nv2a/dma.c` | +12/-1 | Guest DMA object mapping, class/target validation, or bounded memory access. |
| `tests/unit/test-xbox-nv2a-dma.c` | +40/-0 | Focused/regression validation for the implementation contract. |

## Flow

```mermaid
flowchart LR
    subgraph Before
        A[Guest report / DMA request] --> B[Map and validate target] --> C[Queue/write completion] --> D[Guest observes result]
    end
    subgraph PR_1[PR #1]
        E[Guest report / DMA request] --> F[PR #1 bounded rule] --> G[Valid path or explicit reject] --> H[Guest observes result]
    end
```

## What changed

This PR changes the implementation paths listed in Code impact to implement or test “restore bounded PCI report completions for retail games”. The file table is the quick source map; use the linked PR diff for line-level mechanics.

## Result

Closed unmerged after targeted causality validation: Halo/Morrowind transitions were repaired in both renderers, but integration/release gates remained pending and no performance claim was made.

## Lesson learned

Valid IN_MEMORY PCI report destinations must be accepted through the same bounded unified-RAM mapping as NVM; preserve class, address, DMA-limit, RAM-end, and report-size validation rather than rejecting a valid target class.

## Avoid repeating

Do not fix report hangs by broadly relaxing DMA bounds or by treating every non-NVM target as invalid. Keep the bounded mapping checks that made the compatibility fix causal and safe.

## Docs / evidence

Pointers only; the detailed evidence remains in its original location.
- `active/evidence/issue51-pci-validation-20260905/validation.md`
- `active/evidence/issue51-halo-menu-hang-20260905`

## Related architecture

- [[Memory-and-DMA]]
- [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
