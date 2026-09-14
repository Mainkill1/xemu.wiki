# Prepared Audio Voice Controls and Filter Coefficients

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Prepared-state optimization — not a shortcut
>
> **Why:** Raw guest control words are compared at an ownership boundary and decoded routing/coefficient data is reused when unchanged.
>
> **General/reference route:** Repeated physical reads, bitfield extraction, attenuation math, and filter setup.
>
> **Validity basis:** Fresh raw guest-memory words, complete dependency key, dynamic-state separation, and preserved filter history.
>
> **Safety note:** Direct guest-memory writes prevent setter-only invalidation; prepared metadata must be refreshed from authoritative state.
<!-- PERFORMANCE_CLASSIFICATION_END -->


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
