# Prepared Audio Voice Controls and Filter Coefficients

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Prepared-state optimization  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-backed preparation-cache candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** MCPX APU voice control words, routing, attenuation inputs, pitch preparation and state-variable-filter coefficients.

The voice processor repeatedly decodes guest-memory control words and recomputes values that often remain unchanged across many audio frames. This candidate prepares immutable or slowly changing control data while leaving dynamic envelopes, filter history, sample positions and notifications live.

## Why this is applicable

`voice_get_mask()` performs a physical-memory read and extracts one field. During voice processing, several fields are read independently even when they occupy the same underlying control words. Routing destinations, volume values, format state and filter inputs are repeatedly decoded.

Low-pass setup also recalculates coefficient inputs and calls `setup_svf()`, which computes `sqrt()` and repoints the filter output member. The running filter state (`h`, `b`, `l`, `p`, `n`) is separate from those coefficients.

This is not already covered by the attenuation-table candidate. The table removes one finite-domain calculation; this page addresses repeated **control decoding and coefficient preparation**.

## Why it may help

Potentially avoided work includes:

- repeated `ldl_le_phys()` reads of the same guest control words;
- repeated mask/shift extraction;
- repeated mix-bin destination decoding;
- repeated attenuation lookups/calculations for unchanged volume words;
- repeated `pow()`/cutoff preparation;
- repeated `sqrt()` in `setup_svf()`;
- repeated filter-output selection;
- repeated format and channel classification.

The benefit should scale with active voices whose configuration changes much less frequently than samples are processed.

## Current flow

```mermaid
flowchart TD
    A[Process active voice] --> B[Read individual guest-memory fields]
    B --> C[Decode format and routing]
    C --> D[Decode multiple volume fields]
    D --> E[Calculate pitch/filter inputs]
    E --> F[setup_svf recalculates coefficients and output pointer]
    F --> G[Process samples]
    G --> H[Advance envelopes, filter history, positions and notifications]
    H --> I[Next audio frame repeats preparation]
```

## Candidate flow

```mermaid
flowchart TD
    A[Voice processing boundary] --> B[Read a bounded set of raw control words]
    B --> C{Raw preparation key unchanged?}
    C -->|No| D[Decode routing, format, static gains and coefficient inputs]
    D --> E[Publish PreparedVoiceControl]
    C -->|Yes| F[Reuse prepared control]
    E --> F
    F --> G[Read dynamic state that must remain live]
    G --> H[Process samples]
    H --> I[Advance envelopes, filter history, positions and notifications]
```

The key is based on freshly read raw control words, not merely front-end method calls.

## Direct guest-memory writes matter

Voice configuration resides in guest memory. It is unsafe to invalidate the plan only when xemu's method handler writes a field, because guest code may update memory through another valid path.

A conservative first implementation should:

1. read the relevant raw words once at a well-defined voice-processing boundary;
2. compare them with the previous raw key;
3. rebuild only when the raw key changes.

This still saves repeated field extraction and coefficient work within and across processing calls without requiring a new guest-memory invalidation system.

## What may be prepared

A `PreparedVoiceControl` can contain:

- decoded mono/stereo and sample-format classification;
- decoded mix-bin destinations;
- static route gains or attenuation-table indices;
- source stride/channel footprint;
- filter enable/type and coefficient inputs;
- pitch fields whose dependencies are static for the selected guarded case;
- selected sample-conversion kernel identifier.

It must not absorb state that evolves each frame/sample:

- current envelope values and counts;
- filter history;
- resampler phase/history;
- current buffer offset and loop state;
- notifier/completion state;
- multipass scheduling state.

## Filter-coefficient ownership

Cache coefficients, not a shallow copy of the entire `sv_filter` object. `sv_filter.op` points into the particular filter structure. Copying it would leave an internal pointer aimed at the wrong instance.

A safe split is:

```text
prepared coefficient values and output enum
    +
per-voice filter history object
    -> apply coefficient changes in place only when key changes
```

Every sample continues to advance history normally.

## Pitch special case

When pitch-envelope scaling is zero, the rate expression no longer depends on the changing filter-envelope value. That can permit reuse of the pitch-to-rate preparation while the envelope continues to advance for any other effect.

This must be a narrowly guarded dependency proof, not a general pitch cache.

## Seen in the wild

**General audio-engine precedent:** audio systems commonly split slowly changing voice parameters from sample-by-sample state, updating coefficients or routing plans only when controls change. Persistent filter objects retain history while coefficient updates are applied separately.

The physical MCPX may have its own internal control latching. This proposal does not claim to model that microarchitecture; it only avoids repeatedly decoding xemu's existing guest-visible control representation.

## Evidence and counters

```text
voice_frames_processed
voice_control_word_reads
voice_plan_key_checks
voice_plan_rebuilds
voice_plan_hits
filter_coefficient_rebuilds
filter_coefficient_reuses
pitch_rate_rebuilds
voice_prepare_cpu_ns
voice_sample_cpu_ns
```

Key ratios:

```text
plan reuse ratio = plan_hits / plan_key_checks
coefficient reuse ratio = coefficient_reuses / active filter frames
```

If the plan rebuild count is close to the voice-frame count, the cache may not be worthwhile.

## Risks

- Missing a direct guest-memory update.
- Including dynamic fields in the prepared key or prepared object.
- Failing to reset prepared state on voice reset, snapshot restore or voice reuse.
- Copying `sv_filter.op` incorrectly.
- Applying new coefficients while preserving history when the existing behavior should reset history—or resetting history when it should be preserved.
- Combining routing and coefficient changes into one oversized plan that rebuilds too often.
- Moving physical reads rather than reducing them.

## Qualification

1. Build a pure helper that decodes captured raw control words.
2. Differentially compare prepared versus current decoding for all supported field combinations used by focused tests.
3. Test direct guest-memory modification between callbacks.
4. Test voice lock/unlock, voice on/off/reuse, pause, loop, multipass and snapshot restore.
5. Test coefficient changes with history preservation and voice reset with history clearing.
6. Compare output samples/hashes for PCM, ADPCM, mono, stereo, filtered and unfiltered voices.
7. Measure plan reuse, physical-read reduction, audio-thread CPU and callback tails.
8. Keep attenuation lookup and span-based fetching as separate experiments.

## Disposition

**Applicable, but higher-risk than the attenuation table.** Start with raw-word comparison and filter-coefficient reuse before attempting broader lifetime-based invalidation.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Audio Attenuation Lookup|Hot-Path-Audio-Attenuation-Lookup]]
- [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]]
- [[MCPX APU & Audio|MCPX-APU-and-Audio]]

<!-- UNPROVEN_FULL_REFERENCE_START -->
## Full technical reference

> **Primary reference:** This subject page is the design and research reference for **Prepared Voice Controls**. Pull requests are implementation/test history only.  
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Mechanism:** Prepared-state optimization  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579` · **Acceptance class:** intended exact or behavior-preserving for its admitted scope

### 1. Scope

Decode voice routing, attenuation, format, and static filter inputs once per validated control-word version instead of repeatedly reading and transforming the same guest data.

This entry remains **Unproven**: the source path and opportunity are concrete, but no accepted xemu runtime result has established that the candidate improves representative workloads. The page defines what must be bypassed, what remains mandatory, and how the hypothesis can be rejected.

### 2. Source seams

| File / function | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | voice_process(), voice_get_mask() and guest-memory control reads |
| `hw/xbox/mcpx/apu/vp/svf.h` | setup_svf() coefficient and output selection |

### 3. Current execution path

```mermaid
flowchart TD
    N0["Read guest control word for each field"]
    N1["Extract routing/volume/format repeatedly"]
    N0 --> N1
    N2["Recompute attenuation and filter setup"]
    N1 --> N2
    N3["Process samples"]
    N2 --> N3
    N4["Repeat next processing slice"]
    N3 --> N4
```

### 4. Candidate execution path

```mermaid
flowchart TD
    N0["Read bounded raw control words at ownership boundary"]
    N1["Compare raw control key"]
    N0 --> N1
    N2["Reuse decoded control plan when equal"]
    N1 --> N2
    N3["Rebuild plan only on change"]
    N2 --> N3
    N4["Advance dynamic sample/filter history normally"]
    N3 --> N4
```

### 5. Why it may help

Several fields are extracted from the same underlying guest words, and filter coefficients can involve pow/sqrt work. The useful separation is between static/prepared control information and dynamic sample history. Because the controls reside in guest memory, a front-end method write is not a complete invalidation source; the plan must compare authoritative raw words at a safe processing boundary.

### 6. Work removed

- Repeated physical reads of identical control words
- Repeated bitfield extraction
- Repeated attenuation conversion
- Repeated static filter-coefficient setup
- Repeated routing interpretation

### 7. Work that remains mandatory

- Fresh raw control-word observation
- Envelope progression
- Filter history
- Buffer position and notifications
- Per-sample mixing and HRTF
- Rebuild when any plan input changes

### 8. Implementation sketch

```c
VoiceControlKey key = read_voice_control_key(voice);
if (!voice->plan_valid || memcmp(&key, &voice->plan_key,
                                 sizeof(key)) != 0) {
    decode_voice_control_plan(&key, &voice->plan);
    voice->plan_key = key;
    voice->plan_valid = true;
    stats.voice_plan_rebuilds++;
} else {
    stats.voice_plan_hits++;
}
process_samples_with_plan(voice, &voice->plan);
```

The sketch defines the intended boundary; it is not a complete patch and does not replace source review, ownership design, or focused tests.

### 9. Correctness contract

- The raw key must cover every input used to build the plan.
- Dynamic filter history and envelopes must never be copied as if they were static coefficients.
- Direct guest-memory writes must be observed at the defined boundary.
- The plan may store coefficient values and an operation enum, but not self-referential pointers copied from another filter object.

### 10. State, ownership, invalidation, and fallback

The plan is owned by the voice worker and invalidated on raw-key change, voice reuse, format/routing reset, snapshot restore, and APU reset. Coefficient publication is local to that owner, avoiding cross-thread locking in the sample loop.

The maintained reference path remains the fallback whenever admission, capability, lifetime, or validation is uncertain. A fast result with an unproven dependency is not acceptable as an exact optimization.

### 11. Advantages

- Moves repeated interpretation out of the processing loop
- Can eliminate expensive pow/sqrt work
- Produces explicit counters for plan stability
- Preserves current sample algorithm

### 12. Costs and failure modes

- Incomplete key produces stale routing or coefficients
- Raw key read may still dominate if plans change frequently
- Extra state and snapshot/reset work
- Over-caching dynamic values can corrupt audio progression

### 13. Evidence counters

Counters must be cheap, subsystem-owned, and snapshotted outside the hot loop. Record at least:

- voice_plan_checks
- voice_plan_hits
- voice_plan_rebuilds
- control_words_read
- attenuation_recomputes
- filter_coefficient_recomputes
- voice_worker_cpu_us

A local reduction is not enough. Evidence must connect route reachability and removed work to fixed guest progress, CPU/GPU time where applicable, and p95/p99 behavior.

### 14. Qualification matrix

- Change one control field at a time
- Directly rewrite guest control memory
- Exercise all mix-bin routes
- Filter type/cutoff/resonance changes
- Zero pitch-envelope scaling
- Voice reuse and stop/start
- Snapshot restore without a normal setter call
- Compare output and guest notifications

Correctness runs may use validation layers, detailed comparisons, and fault injection. Performance acceptance must use optimized Release builds with matching symbols and minimal instrumentation.

### 15. Acceptance rule

Promote when key completeness is proven by mutation tests, route hits are common, and Release profiling shows reduced control/preparation cost without output differences.

### 16. Rejection rule

Reject or narrow if controls change almost every slice, direct writes bypass the key, or the plan accidentally captures dynamic history/pointers.

### 17. Related architecture and history

[[MCPX-APU-and-Audio|MCPX-APU-and-Audio]] · [[Performance-Unproven|Performance-Unproven]] · [[Hot-Path-Audio-Attenuation-Lookup|Hot-Path-Audio-Attenuation-Lookup]] · [[Hot-Path-Audio-Span-Based-Fetch|Hot-Path-Audio-Span-Based-Fetch]]

PR pages may be linked as supporting evidence, but they are not substitutes for this reference.
<!-- UNPROVEN_FULL_REFERENCE_END -->

<!-- APU_VOICE_CONTROL_AUDIT_ENRICHMENT_START -->
## Investigation starting point from the MCPX recheck

The current VP route repeatedly extracts control, routing, volume, filter, envelope, pitch, format, and address fields from guest voice records. A prepared block snapshot can remove repeated physical loads and bitfield decoding only if guest-memory authority remains explicit.

```mermaid
flowchart LR
    A[Read authoritative guest voice record] --> B[Decode 32-sample block control]
    B --> C[Process samples/filter/HRTF/mix]
    C --> D[Commit only guest-visible state that changed]
```

### Proposed control split

```c
typedef struct PreparedVoiceControl {
    uint16_t voice;
    uint32_t source_epoch;
    uint32_t format;
    uint32_t channels;
    uint32_t route_bins[8];
    float gains[8];
    bool use_lpf;
    bool use_hrtf;
    VoiceAddressState address;
    VoiceEnvelopeState envelope;
    VoiceFilterCoefficients filter_coefficients;
} PreparedVoiceControl;
```

Keep persistent mutable runtime objects outside this value snapshot. In particular, do not copy a complete `sv_filter` or another structure whose members point back into the object’s own storage. Copy scalar coefficients/parameters, then operate on the authoritative per-voice filter history.

### Source authority and invalidation

A prepared control is valid only for the ownership window that proves the guest record cannot change in a way the current implementation would observe. Required invalidations include:

```text
voice lock/unlock or record write
voice start/stop/reuse
format/channel/address change
routing/volume/headroom change
filter/HRTF target change
loop/streaming-segment transition
reset/snapshot restore
engine or monitor configuration change where it affects processing
```

A single global “voice clean” bit is insufficient. State is per voice and some fields change independently.

### Exact and approximate variants

- **Exact-oriented:** snapshot at the established 32-sample processing boundary under proven ownership/locking, then commit current offsets/envelopes/notifiers exactly.
- **Approximate:** assume mid-block guest writes become visible only at the next block. This needs an explicit policy and a negative-control test; it must not be presented as ordinary prepared state.

### Counters to add

```text
voice record word reads
voice field decodes by group
prepared-control builds
prepared-control hits/reuses
invalidations by reason
mid-block source changes detected
commit writes by field group
control preparation CPU time
voice processing and whole VP block time
```

### Negative controls

- Change one route bin, volume, filter coefficient, format, or address field immediately before processing.
- Modify a field during the block under a laboratory writer.
- Switch program A/voice state to B and back to A-like values without reusing the old voice lifetime.
- Reset/reuse the same voice handle.
- Save/restore during active envelope/filter/HRTF state.
- Force a failed or partial voice update and verify retry/authority behavior.

### Experiment order

1. Inventory and group all guest-record reads in `voice_process()` and helpers.
2. Add block-level counters without caching.
3. Snapshot only immutable routing/format groups first.
4. Preserve live address, envelope, notifier and filter history until separately proven.
5. Compare guest-visible voice state and output after every block.
6. Expand one group at a time.

### Acceptance rule

Promote when prepared controls materially reduce guest-memory/bitfield work, all writer and lifecycle invalidations are covered, and Release measurements improve VP/APU cost without stale state.

### Rejection rule

Reject or reduce the cached groups when guest writes are frequent, ownership cannot be established, or maintaining epochs/invalidation costs as much as decoding the fields.

See [APU / DSP Performance Investigations](APU-DSP-Performance-Investigations) and [Span-Based Audio Fetch](Hot-Path-Audio-Span-Based-Fetch). The two ideas may cooperate but must remain separately measurable.
<!-- APU_VOICE_CONTROL_AUDIT_ENRICHMENT_END -->
