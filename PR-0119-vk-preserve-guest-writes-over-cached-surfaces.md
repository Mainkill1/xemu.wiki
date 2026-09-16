# PR #119 — Preserve Guest Writes Over Cached Surfaces

> **Role of this page:** Implementation and validation history for [PR #119](https://github.com/Mainkill1/xemu/pull/119).
> **Canonical technical reference:** [PGR2 Race-to-Menu Corruption — Lessons Learned](PGR2-Race-to-Menu-Corruption-Lessons)
> **Tooling reference:** [Graphics Transition Debugging Tools](Graphics-Transition-Debugging-Tools)

## Summary

PR #119 repairs the surface/guest-memory authority defect identified in [issue #106](https://github.com/Mainkill1/xemu/issues/106). A stale cached Vulkan surface could remain draw-dirty after a newer overlapping guest-memory write, then later download its older contents over the newer guest bytes. A texture consumer subsequently uploaded those corrupted bytes normally.

The repair introduces an independent `DIRTY_MEMORY_NV2A_SURFACE` client, marks it on relevant CPU/PGRAPH writes, consumes it for overlapping surface resolution under TCG as well as accelerated execution, and makes guest memory authoritative when that client reports a newer write.

## Processing change

```mermaid
flowchart LR
    A[Newer guest/PGRAPH write] --> B[Mark surface dirty client]
    B --> C[Later overlapping surface check]
    C --> D{Guest range changed?}
    D -->|No| E[Normal dirty-surface download]
    D -->|Yes| F[Cancel stale download]
    F --> G[Clear draw-dirty authority]
    G --> H[Require surface upload before reuse]
```

## Files touched

| File | Reason |
| --- | --- |
| `include/exec/ramlist.h` | Add the independent surface dirty client |
| `system/memory.c` | Allow that client on Xbox memory regions |
| `system/physmem.c` | Mark/query/clear the client through RAM dirty plumbing |
| `hw/xbox/nv2a/nv2a.c` | Enable surface dirty logging on VRAM |
| `hw/xbox/nv2a/pgraph/gl/blit.c` | Mark PGRAPH blit destination writes for surface consumers |
| `hw/xbox/nv2a/pgraph/vk/blit.c` | Mark Vulkan PGRAPH blit destination writes |
| `hw/xbox/nv2a/pgraph/vk/surface-coherence.h` | Encode the guest-memory-authoritative state transition |
| `hw/xbox/nv2a/pgraph/vk/surface.c` | Resolve overlapping newer guest writes before stale readback; remove TCG exclusion |
| Focused surface-coherence unit | Cover unchanged and guest-authoritative transitions |

General documentation, evidence, and temporary diagnostic files are intentionally excluded from this code-impact table.

## Protected behavior

The patch does not make guest memory permanently authoritative. When no newer overlapping guest write exists, a draw-dirty surface can still follow the normal download path.

The rule is ordered:

```text
newer cached surface contents
    → surface may download to guest memory

newer guest/PGRAPH write
    → cached surface may not overwrite it
    → surface must reload before reuse
```

## Validation recorded by the PR

```text
PR head:
  66155384801c66c49550c0f3c217ef32b30392ae

Tested runtime tree:
  fda7a6e29b12fc1edf3f90e5445caaed04a45f4a

Win64 executable SHA-256:
  7a0c69bb37034333915f98d6b7ef00f9f16413d69579df7f57aa3a2451fb5491

Focused unit:
  3 / 3 pass

Retail transition:
  two consecutive fresh-boot PGR2 race-to-menu runs clean
  Vulkan 4×
  Hybrid On
  shader shortcut On
  persistent shader cache Off
  first and late menu checkpoints clean
```

Earlier shared-client candidates passed once and corrupted on the second identical run. That failure is the relevant negative control for the dedicated client.

## Review checklist

```text
[ ] Every guest/PGRAPH writer that can invalidate a cached surface marks the client.
[ ] Surface consumers—not texture consumers—clear the surface client.
[ ] TCG and accelerated execution both perform the authority check.
[ ] Overlap length is nonzero and range arithmetic cannot overflow.
[ ] A stale surface does not download after a newer overlapping write.
[ ] The stale surface becomes upload-pending before reuse.
[ ] Non-overlapping surfaces retain the reference path.
[ ] Reset/snapshot initialization keeps dirty-client state coherent.
[ ] Unit tests cover no-change and newer-guest-write cases.
[ ] Retail validation crosses the original race-to-menu transition twice.
```

## Lessons retained

- Dirty clients are consumable per-consumer notification streams.
- The reproducer's accelerator belongs in the correctness matrix.
- One clean race-sensitive run is not proof.
- The canonical lesson belongs on the subject page, not in this PR history.

<!-- ISSUE106_PR119_REFERENCE_START -->
## Canonical issue #106 references

This PR page records implementation history. The reusable technical references are:

- [PGR2 Race-to-Menu Corruption — Lessons Learned](PGR2-Race-to-Menu-Corruption-Lessons)
- [Graphics Transition Debugging Tools](Graphics-Transition-Debugging-Tools)

The subject page—not the PR—is the primary reference for surface/guest-memory authority, dirty-client ordering, transition oracles, and resource-writer attribution.
<!-- ISSUE106_PR119_REFERENCE_END -->

## Related

- [PGR2 Race-to-Menu Corruption — Lessons Learned](PGR2-Race-to-Menu-Corruption-Lessons)
- [Graphics Transition Debugging Tools](Graphics-Transition-Debugging-Tools)
- [Memory & DMA](Memory-and-DMA)
- [Vulkan Renderer](Vulkan-Renderer)
- [Pull Request Lessons](Pull-Request-Lessons)
