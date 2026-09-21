# Upstream Work In Need

[[← Development|Development]] · [[Upstream Work|Upstream-Work]]

This is the fork's shortlist of upstream ideas worth **reworking**, rather
than importing verbatim. Every item has a bounded missing mechanism, an
identified integration risk, and a focused proof plan.

> **Audit snapshot:** 2026-09-21. The comparison used fork `main` at
> `82d04d84bdb3de956f20c3537e1da2cece0e8da2`. It is source review and
> experiment planning, not a native reproduction, a mergeability result, or
> a performance claim. Refresh upstream heads and discussion before work.

## Priorities

| Priority | Upstream proposal | Rework target | Why it belongs here |
| --- | --- | --- | --- |
| 1 | [[#2995 — pass-preserving occlusion queries|Upstream-PR-2995-Occlusion-Queries]] | Keep query reset out of render passes while preserving report semantics | The inspected fork still breaks passes to reset queries. |
| 2 | [[#3010 — OpenGL texture recycling|Upstream-PR-3010-OpenGL-S3TC-Recycling]] | Replacement-aware GL texture recycler | Native S3TC already exists; recycling is the missing, separable mechanism. |
| 3 | [[#3014 — cached host input|Upstream-PR-3014-Cached-XID-Input]] | Provider-safe sampling outside the BQL | Fits the virtual-controller work but needs explicit lifetime and freshness rules. |
| 4 | [[#3004 — allocation recovery|Upstream-PR-3004-Smaller-Buffer-Retry]] | Requirement-aware Vulkan buffer fallback | The useful recovery idea is unsafe when generic shrinking changes a fixed buffer's address-space contract. |
| 5 | [[#2929 — deferred PGRAPH IRQ|Upstream-PR-2929-Deferred-PGRAPH-IRQ]] | Fully synchronized deferred IRQ delivery | It addresses a real lock cycle, but publication and teardown need a defined contract. |
| 6 | [[#2984 — OpenGL render-to-vertex|Upstream-PR-2984-OpenGL-Render-to-Vertex]] | Per-surface native scale for data surfaces | It complements existing checked readback work and has a correctable history-policy defect. |

Two smaller candidates remain useful after the first six: [[#3028 — precise
same-page TB invalidation|Upstream-PR-3028-Precise-TB-Invalidation]] and
[[#2977 — compute workgroup selection|Upstream-PR-2977-Compute-Workgroups]].

## 1. #2995 — retain render passes around occlusion queries

The useful idea is to reset query pools during command-buffer preparation
when possible, so query begin/end commands can stay inside an active render
pass. The author reported substantially fewer render passes and GPU time in a
query-heavy scene on a Raspberry Pi 5. Those numbers motivate the experiment;
they do not predict the result on another GPU.

The rework must integrate with the fork's report lifecycle:

- A query segment ends in the scope where it began.
- A guest-visible report split across passes accumulates the same final value.
- Capacity exhaustion uses controlled retirement or another bounded policy;
  it must not abort merely because the pool is full.
- Every pass-ending path is covered: clears, target changes, vertex staging
  rollover, and buffer growth.

Measure render-pass breaks, resets, query segments, submissions, GPU duration,
and guest-progress intervals. Accept only identical reports and output with
fewer avoidable pass breaks and no repeatable tail regression.

## 2. #3010 — make GL texture recycling adapt to scene changes

The fork already has native S3TC upload support. The independent candidate is
recycling compatible GL texture objects instead of deleting each object at the
last reference.

The upstream fixed pool is not sufficient as written: once full of layouts
from an earlier scene, newly useful layouts cannot displace them. Rework it as
a bounded replacement policy with both object-count and estimated retained
storage limits. A retiring object should be owned by the renderer and drained
through renderer-switch cleanup.

Reused objects must receive all required image and sampler state explicitly;
new-object defaults are not a contract for an object with prior contents.

Compare recycling Off and On with native S3TC enabled in both roles. Record
pool hits, misses, replacements, retained storage, texture creates/deletes,
and streaming-frame tails. Include a transition that fills the pool with one
layout set and then switches to another. Do not attribute an upstream combined
S3TC-plus-recycling result to recycling alone.

## 3. #3014 — sample host input without holding the BQL

The target design has three explicit stages:

```text
host provider → timestamped sampled state → guest controller report
```

Sampling SDL devices outside the BQL may remove input-related lock contention,
but it needs provider lifetime protection during the unlocked interval. A
commit-time identity check is useful but does not itself prove that a sampled
handle stayed valid. Provider detach or reassignment must invalidate stale
samples while retaining a connected virtual Xbox controller that produces a
neutral report when no host provider exists.

Use reusable batch storage rather than allocate an empty or short-lived batch
at every poll. Measure BQL hold time and sample age when the guest consumes a
report, including slow rendering, minimization, focus loss, hotplug,
reassignment, keyboard mapping, no-provider operation, and snapshot restore.
The success condition is lower contention without older guest-visible input.

## 4. #3004 — recover allocations without shrinking required address spaces

Retrying a smaller allocation is useful only when the resulting buffer still
satisfies its operation's capacity contract. A full guest-VRAM vertex mirror,
for example, cannot silently become a smaller mirror while guest offsets are
unchanged. Likewise, independently shrinking staging/device pairs can leave
different usable capacities behind a shared requested-size assumption.

Model each allocation request as:

```text
required capacity + preferred capacity + supported recovery action
```

Fixed address-space mirrors must fail cleanly below required capacity. A
transient ring may choose a smaller preferred size only when reservation,
rollover, and transfer bounds remain valid. Paired buffers need a common
usable capacity or each operation must be bounded against both successful
allocations.

Use failure injection for first-request failure, one-side pair failure, growth
failure, and failure at minimum required capacity. The result must be correct
operation or controlled failure with intact ownership.

## 5. #2929 — defer PGRAPH IRQ delivery with a complete state contract

The upstream direction removes a PFIFO-to-main-lock dependency that can form a
deadlock during graphics progress. The fork's renderer-switch repair addresses
a different lock path, so it does not make this work redundant.

The rework needs one synchronization policy for publishing, consuming,
acknowledging, resetting, enabling, and disabling pending interrupt state.
Scheduling a bottom half orders that callback; it is not automatically a
complete race policy for all readers and writers. The callback must also have
explicit reset and teardown cancellation/drain behavior.

Build a deterministic fixture for the reported lock dependency, then test
acknowledgement before callback execution, enable/disable transitions,
repeated notifications, and reset with pending work. Count a hang prevention
as reliability evidence; measure any pacing benefit separately.

## 6. #2984 — preserve native resolution for surfaces used as vertex data

The worthwhile addition is per-surface native scale when a render target is
later consumed as data, while ordinary scene rendering stays at the selected
scale. This is complementary to the fork's checked fetch-range and surface
readback work.

The proposed fixed address history requires a real replacement cursor. A
scheme that writes `count % 16` while capping `count` at 16 replaces only slot
zero after it fills. More fundamentally, the policy must account for a guest
address being reused for a different resource or binding lifetime.

Retain the current exact fetch/readback checks. Add explicit invalidation for
binding replacement and memory repurposing, then test more than sixteen
alternating data surfaces, first-use detection, same-address reuse, depth-only
targets, mixed color/depth scaling, and scale transitions. Validate vertex
bytes consumed by the draw as well as final pixels.

## Smaller, focused candidates

### #3028 — precise same-page translation-block invalidation

The fork still takes the whole-page invalidation path. Upstream's fallback to
precise overlap checks when the executing translation block occupies the
written page is a bounded CPU experiment. Test unrelated same-page stores,
actual self-modifying code, two-page blocks, and no-current-CPU writes. Count
invalidations, retranslations, and guest progress before deciding whether it
needs rework.

### #2977 — valid compute workgroup selection

The inspected selection loop can bypass its only decrement when an initial
workgroup exceeds a device dimension limit. This is a compact compatibility
repair: add table-driven limits/divisibility tests and renderer-init coverage
for dimension and total-invocation constraints. It does not need a broad
performance campaign.

## Sequencing and evidence rules

For a performance-focused cycle, start with #2995 and then texture recycling.
Treat #3004 and #2977 as independent robustness work. Input and deferred IRQ
changes belong on separate branches because their acceptance depends on
latency and progress tests, not the renderer benchmark.

- Keep native S3TC separate from recycling attribution.
- Keep existing `pack_remapped_attributes()` work out of a #2997 plan; it is
  already present in the fork.
- Do not claim a source-level concern is a reproduced game failure.
- Tie every benchmark to an exact head and environment.
- Add one focused regression before expanding to retail gameplay.
- Refresh each upstream PR before creating a fork branch or posting upstream.

## Related pages

- [[Upstream Work|Upstream-Work]]
- [[Performance Methodology|Performance-Methodology]]
- [[OpenGL Renderer|OpenGL-Renderer]]
- [[Vulkan Performance|Vulkan-Performance]]
- [[USB OHCI and XID Input|USB-OHCI-and-XID-Input]]
