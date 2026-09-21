# Upstream Work

This hub tracks open [xemu-project/xemu](https://github.com/xemu-project/xemu) pull requests that overlap or interact with work already implemented or tested in this fork. It exists to turn downstream experience into accurate, bounded upstream contributions.

> **Audit snapshot:** 2026-09-21. Upstream had **104 open pull requests**. Fork `main` was `82d04d84bdb3de956f20c3537e1da2cece0e8da2`; reviewed upstream base was `f9b14039e5bb56ae2d8f028e31e7cc19f13f7e12`. This is source review and test-planning material, not proof that any branch merges cleanly or passes native qualification. Check each linked PR before posting.

## How to use these pages

Each upstream PR has a dedicated page containing:

- the refreshed upstream state and exact reviewed head;
- the corresponding fork work;
- which mechanism is equivalent, partial, alternative, or merely adjacent;
- transferable tests and implementation lessons;
- evidence limits and claims to avoid;
- a suggested handoff that can be adapted into an upstream review comment.

No comment should be copied blindly. Refresh the upstream head, read new discussion, verify the referenced fork code still exists, and post only evidence that can be shared publicly.

## Relationship vocabulary

| Label | Meaning |
| --- | --- |
| Exact mechanism | The same core mechanism exists downstream; offer validation and edge cases rather than duplicate code. |
| Substantial overlap | Most responsibilities exist downstream, but lifecycle, API, or ownership differs. |
| Partial overlap | The fork covers only part of the upstream PR. State the uncovered portion explicitly. |
| Alternative strategy | Both changes address the same hazard with different ownership or data structures; tests transfer more safely than code. |
| Adjacent hazard | The changes concern the same subsystem but protect different directions or lifetimes. |
| Complementary | Downstream work supplies integration tests or constraints but not the proposed feature. |

## Upstream PR index

| Upstream PR | State at audit | Fork relationship | Fork references | Priority |
| --- | --- | --- | --- | --- |
| [#2993 — Persist pipeline and SPIR-V caches to disk](Upstream-PR-2993-Persistent-Caches) | Open | Substantial downstream implementation overlap | #70, #139, #147 | Highest |
| [#2998 — Derive uniform dirtiness during copying](Upstream-PR-2998-Uniform-Copy-Dirtiness) | Open | Core mechanism already present downstream; companion fixes available | #138, #148 and current `vk/glsl.h` | Highest |
| [#2994 — Visit active LRU nodes without scanning every bin](Upstream-PR-2994-LRU-Active-Visit) | Open | Exact mechanism already present downstream | Current `include/qemu/lru.h`; #47 is separate | High |
| [#2930 — Consume INLINE_ARRAY vertex data in bulk](Upstream-PR-2930-Bulk-Inline-Array) | Open | Bulk path present downstream with stronger packet validation | #10, #123 | Highest |
| [#2988 — Guard vertex RAM writes on what draws read](Upstream-PR-2988-Referenced-Vertex-RAM) | Open | Same lifetime problem; alternative downstream strategy | #85, #89 | Highest |
| [#2956 — Finish only when vertex RAM updates affect pending draws](Upstream-PR-2956-Precise-Vertex-RAM-Finish) | Open | Same lifetime problem; more precise upstream range strategy | #85, #89 | High |
| [#2984 — OpenGL render-to-vertex-buffer support](Upstream-PR-2984-OpenGL-Render-to-Vertex) | Open | Partial overlap | #125 | Highest |
| [#2999 — Enable required Vulkan features and buffer usage](Upstream-PR-2999-Required-Vulkan-Features) | Open | One direct overlap plus separate feature-negotiation work | #104 | High |
| [#3000 — Compile SPIR-V for the supported device version](Upstream-PR-3000-Device-SPIRV-Target) | Open | Related target-selection and persistent-identity work | #70, #75 | High |
| [#2965 — Flush when reusing Vulkan surface memory](Upstream-PR-2965-Surface-Memory-Reuse-Flush) | Open | Adjacent coherence hazard, not duplicate | #119, #158 | High |
| [#3010 — Native S3TC uploads and GL texture recycling](Upstream-PR-3010-OpenGL-S3TC-Recycling) | Open draft | Complementary compressed-layout tests | #127 and existing OpenGL texture work | Medium |
| [#2997 — Speed up remapped vertex copies](Upstream-PR-2997-Vertex-Remap-Copy) | Open | Complementary to bounded vertex lifetime work | #85, #89 | Medium |
| [#3002 — Convert vertex attributes the device cannot consume](Upstream-PR-3002-Unsupported-Vertex-Conversion) | Open | Complementary feature; no equivalent downstream conversion claimed | Vertex lifetime work and prewarm format admission | Medium |
| [#3006 — Convert unsupported inline vertex formats](Upstream-PR-3006-Inline-Vertex-Conversion) | Open draft | Third step in upstream vertex-conversion series | #10, #123 plus vertex-range work | Medium |
| [#2996 — Size Vulkan storage buffers from device limits](Upstream-PR-2996-Device-Sized-Buffers) | Open | Complementary allocation work | Related transient-buffer growth/failure-handling work | Medium |
| [#3004 — Retry a smaller Vulkan buffer after allocation failure](Upstream-PR-3004-Smaller-Buffer-Retry) | Open | Complementary allocation fallback | Related transient-buffer growth/failure-handling work | Medium |
| [#3001 — Prefer standard Vulkan border colors](Upstream-PR-3001-Standard-Border-Colors) | Open | Focused complementary sampler optimization | No direct downstream equivalent claimed | Medium |
| [#3014 — Cached host input outside the BQL](Upstream-PR-3014-Cached-XID-Input) | Open draft | Complementary to virtual-controller presence repair | #160 | Medium |
| [#2929 — Defer PGRAPH IRQ delivery from PFIFO](Upstream-PR-2929-Deferred-PGRAPH-IRQ) | Open | Related lock-order work, distinct path | #132 | Medium |
| [#3047 — DSP core and DMA performance/accuracy overhaul](Upstream-PR-3047-DSP-Core-DMA-Overhaul) | Open draft | Complementary snapshot lifecycle requirement | #53 | Medium |
| [#3058 — TCG plugin and monitor interaction](Upstream-PR-3058-TCG-Plugin-Monitor) | Open | Supports downstream profiling workflow | Diagnostic counters and bounded performance protocol | Medium |
| [#3051 — Guest-visible xemu identification and version](Upstream-PR-3051-Guest-Xemu-Identification) | Open | Useful for test identity; not a replacement for artifact hashes | Release/version identity workflow | Medium |
| [#819 — Move snapshot surface download into savevm hook](Upstream-PR-819-Paused-Snapshot-Surface-Download) | Open | Older lifecycle overlap requiring hook-level comparison | #50, #53, #119, #158 | High |

## Best first contributions

1. **#2993:** cache lifecycle, identity, bounded loading, worker quiescence, and renderer-recreation coverage from #70/#139/#147.
2. **#2998:** deterministic fragment-uniform construction from #138, while acknowledging upstream binding-switch handling; #148 remains a separate dirty-row optimization.
3. **#2984:** exact vertex fetch spans, quick-upload invalidation after surface download, and the #125 production-linked test.
4. **#2930:** whole-packet validation before bulk/scalar/traced path selection from #10/#123.
5. **#2988/#2956:** three-generation vertex lifetime and rollover coverage from #85/#89.

These offer a narrow condition, a concrete regression, and implementation evidence. Exact matches such as #2994 should receive downstream validation rather than duplicate code. Partial overlaps such as #2984 and #2965 must name what the fork does not cover.

## Downstream reference commits

These are the merged fork PR identities observed during this audit. Refresh them if a PR is reverted or superseded.

| Fork PR | Merged commit | Responsibility used by this audit |
| --- | --- | --- |
| [#10](https://github.com/Mainkill1/xemu/pull/10) | `c5a598a0ea42` | Atomic oversized inline-packet rejection |
| [#47](https://github.com/Mainkill1/xemu/pull/47) | `bac2cae991a2` | Separate full-cache free-node scan optimization |
| [#50](https://github.com/Mainkill1/xemu/pull/50) | `5151c3887a3f` | Paused snapshot save/failure cleanup |
| [#53](https://github.com/Mainkill1/xemu/pull/53) | `bd1fecb93353` | DSP quiescence before snapshot load |
| [#70](https://github.com/Mainkill1/xemu/pull/70) | `fc8c5dec9c1a` | Persistent exact-source SPIR-V identity/reuse |
| [#75](https://github.com/Mainkill1/xemu/pull/75) | `7c6a1a51fe84` | Explicit selected-GPU identity/reporting |
| [#85](https://github.com/Mainkill1/xemu/pull/85) | `ade1c546e338` | Surface/vertex source freshness |
| [#89](https://github.com/Mainkill1/xemu/pull/89) | `003b88475584` | Bounded immutable vertex versions |
| [#104](https://github.com/Mainkill1/xemu/pull/104) | `ef09f061d766` | Transfer usage and depth/BC copy repair |
| [#119](https://github.com/Mainkill1/xemu/pull/119) | `a179d9842046` | Preserve guest writes over cached surfaces |
| [#123](https://github.com/Mainkill1/xemu/pull/123) | `1fcf4434e933` | Validate packets before bulk/scalar selection |
| [#125](https://github.com/Mainkill1/xemu/pull/125) | `dcd0fa349b95` | OpenGL surface reconciliation before vertex fetch |
| [#127](https://github.com/Mainkill1/xemu/pull/127) | `08844c897bca` | Checked compressed cubemap face stride |
| [#132](https://github.com/Mainkill1/xemu/pull/132) | `3cb55dffdd46` | Renderer-switch lock/progress phase repair |
| [#138](https://github.com/Mainkill1/xemu/pull/138) | `43f84505c295` | Deterministic unused bump uniforms |
| [#139](https://github.com/Mainkill1/xemu/pull/139) | `f929fe5a8bb1` | Persistent SPIR-V in fallback preparation |
| [#147](https://github.com/Mainkill1/xemu/pull/147) | `1b582a35b04e` | Persistent Vulkan driver pipeline cache |
| [#148](https://github.com/Mainkill1/xemu/pull/148) | `ef1a7fc4b62b` | Aggregate VSH dirty-row state |
| [#158](https://github.com/Mainkill1/xemu/pull/158) | `9c529ab612dd` | Stale surface-readback veto |
| [#160](https://github.com/Mainkill1/xemu/pull/160) | `9f756c9ba036` | Virtual controller without host provider |

## Upstream handoff workflow

1. **Refresh identity.** Record upstream PR state/head, upstream base, fork main, and referenced fork PR merge commits.
2. **Recheck discussion.** A new comment may already address the concern or invalidate the suggested path.
3. **Inspect the exact boundary.** Compare ownership, lifecycle, cache key, state transition, or packet admission—not just similar filenames.
4. **Run the smallest transferable regression.** Prefer production-linked unit/guest tests over unrelated gameplay volume.
5. **Separate claims.** Label source review, controlled reproduction, native result, and unmeasured risk distinctly.
6. **Prepare a concise comment.** Lead with the exact condition and test; link the fork PR or commit; state what the evidence does not prove.
7. **Do not post without maintainer authorization.** This wiki prepares collaboration material; it does not authorize contacting upstream.
8. **Record the result.** Update the dedicated page with posted-comment URL, upstream response, revised head, and disposition.

## Comment template

```text
I compared this head with downstream work at <fork commit>.

Relevant overlap:
- <exact mechanism or boundary>

Focused condition worth testing:
- <minimal sequence>
- expected: <invariant>

Downstream reference:
- <PR/test/commit link>

Scope limit:
- This establishes <specific result>.
- It does not establish <uncovered behavior or performance claim>.
```

## Evidence rules

- Never call a partial overlap “already implemented.”
- Do not present one fork’s hardware result as a prediction for upstream users.
- A source-level concern is not a reproduced native failure.
- Keep historical performance results attached to the exact head they tested.
- Alternative implementations transfer regression cases more reliably than patches.
- Persistent cache identity must describe the complete compilation/driver compatibility request.
- “Uploaded this batch” and “referenced by this batch” are different vertex-memory facts.
- Surface coherence is directional: protecting pending GPU consumers differs from preventing stale GPU data from overwriting newer guest writes.
- Guest-visible version strings supplement rather than replace host-side executable hashes.

## Maintenance checklist

Update this hub when an upstream PR changes state, is rebased materially, splits, merges, or closes. On each dedicated page, update:

```text
last checked date
upstream state and exact head
fork main and referenced merge commits
posted-comment/review URL, if any
upstream response and required follow-up
native or focused validation status
final disposition
```

## Related pages

- [[Development]]
- [[Upstream Work In Need|Upstream-Work-In-Need]] — candidate mechanisms that need a fork-specific rework before implementation
- [[Pull Request Lessons|Pull-Request-Lessons]]
- [[Performance Methodology|Performance-Methodology]]
- [[Debugging Tools and Commands|Debugging-Tools-and-Commands]]
