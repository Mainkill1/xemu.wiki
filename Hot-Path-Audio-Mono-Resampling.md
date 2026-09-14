# Mono Voice Resampling

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Specialized execution  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-backed channel-specialization candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** MCPX APU mono sample fetching and persistent libsamplerate state.

Current sample fetching duplicates mono input into left and right channels before resampling. The persistent resampler is created for two channels, so two identical streams pass through the resampling algorithm.

The source already records the intended optimization:

```c
// FIXME: Don't do 2ch resampling if this is a mono voice
```

## Why this is applicable

`voice_get_samples()` represents mono source data in the current two-channel intermediate form, and `voice_resample()` creates a persistent libsamplerate callback resampler with a channel count of two. The source FIXME confirms that the implementation knows this duplicates channel work for mono voices.

No existing shortcut page covers audio-channel specialization or persistent resampler state. This is therefore a new candidate, not a variation of graphics upload or caching controls.

## Why it may help

For mono voices, the current route can duplicate work in:

- resampler input buffering;
- sinc interpolation;
- per-channel history/state;
- output writes and memory bandwidth.

The candidate processes one mono stream through the same resampling quality, then duplicates the resampled value only where the downstream stereo representation requires it.

This is not a proposal to replace sinc resampling with linear interpolation. That would be a separate fidelity and quality decision.

## Current flow

```mermaid
flowchart TD
    A[Fetch mono source sample] --> B[Duplicate source into left and right]
    B --> C[Persistent two-channel resampler]
    C --> D[Calculate two identical resampled channels]
    D --> E[Filtering, HRTF and mixing]
```

## Candidate flow

```mermaid
flowchart TD
    A[Resolve voice channel mode] --> B{Mono?}
    B -->|No| C[Use existing two-channel resampler]
    B -->|Yes| D[Fetch one source channel]
    D --> E[Persistent one-channel resampler]
    E --> F[Duplicate resampled value at defined stereo boundary]
    F --> G[Existing filtering, HRTF and mixing]
    C --> G
```

## The difficult part: persistent state transitions

The resampler retains phase and buffered/history state. A voice cannot simply destroy a two-channel resampler and create a one-channel object whenever the channel flag changes without defining what happens to that state.

A valid design must choose and prove one of these policies:

1. channel mode is latched for the active lifetime of a voice and a change forces the same reset behavior as current voice reinitialization;
2. separate mono/stereo state can be migrated exactly;
3. the optimized route is admitted only when channel mode is stable from voice start through completion;
4. channel changes fall back to a maintained reference route before any incompatible state is consumed.

The first implementation should prefer a narrow admission rule rather than inventing approximate state conversion.

## Emulation boundary

The guest-visible requirements are:

- identical resampled values at the downstream stereo boundary;
- identical pitch and resampler phase progression;
- identical loop and completion behavior;
- identical filtering, HRTF and mix-bin inputs;
- identical reset, pause and snapshot semantics.

The guest does not observe whether xemu performed the mathematically identical mono interpolation once or twice.

## Seen in the wild

**Direct library precedent:** libsamplerate instances are created with a channel count. Using one channel for mono material is the ordinary API shape; multi-channel state is used when channels carry independent streams.

**General audio-engine precedent:** mono sources are commonly processed as mono until a stage actually requires stereo spatialization or routing. The xemu-specific challenge is preserving its existing persistent callback/resampler lifecycle.

## Code and ownership map

| Area | Role |
| --- | --- |
| `voice_get_samples()` | Current mono duplication and source progression |
| `voice_resample()` | Persistent resampler creation and processing |
| `voice_resample_callback()` | Supplies source frames to libsamplerate |
| Per-voice filter state | Owns resampler pointer/history and voice identity |
| Downstream filter/HRTF/mix path | Defines where stereo duplication is semantically required |

## Evidence and counters

```text
resampler_voice_frames
resampler_mono_frames
resampler_stereo_frames
mono_reference_frames
mono_specialized_frames
mono_specialized_fallbacks
input_channel_samples_processed
resampler_cpu_ns
output_sample_mismatches
```

Expected local signature:

```text
mono workload
    -> specialized route reached
    -> input channel work roughly halves
    -> output samples remain equal
```

Whole-emulator benefit depends on the number of active mono voices and the share of audio time spent in resampling.

## Risks

- Losing or shifting resampler phase during channel-mode transition.
- Duplicating after a stage that expects two independent filter histories.
- Resetting history more often than current behavior.
- Sharing a mono resampler between voice lifetimes.
- Snapshot state lacking the selected route/channel-count identity.
- Small floating-point differences caused by different library code paths.
- Reduced local CPU with no useful total effect.

## Qualification

1. Create a differential mono oracle that records source, resampled and final mixed samples.
2. Compare one-channel candidate output with both channels of the two-channel reference.
3. Test constant and changing pitch ratios.
4. Test loop boundaries, source completion, pause/resume and voice reset.
5. Test mono-to-stereo and stereo-to-mono guest changes; require an explicit fallback/reset contract.
6. Test snapshot save/restore with active resampler history.
7. Exercise filtering, HRTF, multipass and monitor paths after duplication.
8. Measure audio-worker CPU and callback p95/p99 under mono-heavy and mixed workloads.
9. Keep any interpolation-algorithm change out of this experiment.

## Disposition

**Applicable, with substantial local potential and nontrivial state risk.** It should remain a diagnostic/HOLD candidate until transition and snapshot semantics are directly proven.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]]
- [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]]
- [[MCPX APU & Audio|MCPX-APU-and-Audio]]

<!-- UNPROVEN_FULL_REFERENCE_START -->
## Full technical reference

> **Primary reference:** This subject page is the design and research reference for **Mono Voice Resampling**. Pull requests are implementation/test history only.  
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Mechanism:** Channel-specialized exact-path candidate  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579` · **Acceptance class:** intended exact or behavior-preserving for its admitted scope

### 1. Scope

Resample a mono source as one channel and duplicate only after interpolation, instead of feeding two identical channels through a two-channel converter.

This entry remains **Unproven**: the source path and opportunity are concrete, but no accepted xemu runtime result has established that the candidate improves representative workloads. The page defines what must be bypassed, what remains mandatory, and how the hypothesis can be rejected.

### 2. Source seams

| File / function | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | voice_get_samples(), mono duplication, voice_resample() and downstream processing |

### 3. Current execution path

```mermaid
flowchart TD
    N0["Fetch mono sample"]
    N1["Duplicate sample into L/R source frames"]
    N0 --> N1
    N2["Two-channel persistent resampler"]
    N1 --> N2
    N3["Downstream stereo filter/HRTF/mix"]
    N2 --> N3
```

### 4. Candidate execution path

```mermaid
flowchart TD
    N0["Fetch mono sample"]
    N1["One-channel persistent resampler"]
    N0 --> N1
    N2["Duplicate resampled result at defined boundary"]
    N1 --> N2
    N3["Downstream stereo filter/HRTF/mix"]
    N2 --> N3
```

### 5. Why it may help

The source path duplicates mono input before the resampler while the converter is created for two channels. When both channels receive identical input and the converter is channel-independent, performing interpolation once may remove nearly half of the resampling arithmetic for mono voices. The difficult part is persistent state and identifying the exact boundary where stereo divergence begins.

### 6. Work removed

- Duplicate interpolation of identical mono input
- Duplicate converter history storage/work for the second channel

### 7. Work that remains mandatory

- Sample fetch/decode
- Pitch ratio and callback behavior
- Downstream per-channel filter state
- HRTF and routing
- Voice completion/loop logic

### 8. Implementation sketch

```c
if (voice_is_mono && mono_resampler_valid) {
    float mono_out[MAX_FRAMES];
    resample_one_channel(voice, mono_out, frames);
    for (size_t i = 0; i < frames; i++) {
        stereo[i][0] = mono_out[i];
        stereo[i][1] = mono_out[i];
    }
} else {
    resample_reference_stereo(voice, stereo, frames);
}
```

The sketch defines the intended boundary; it is not a complete patch and does not replace source review, ownership design, or focused tests.

### 9. Correctness contract

- The one-channel converter must produce the same mono sequence as either channel of the current two-channel converter for identical input and policy.
- Duplication must occur before the first operation that intentionally differs by channel.
- Mono/stereo mode transitions cannot lose resampler phase or buffered input.

### 10. State, ownership, invalidation, and fallback

The resampler history belongs to the active voice. A first implementation should latch the channel mode for the voice lifetime and fall back on any mode change. Snapshot state must include whichever converter state is active or rebuild it at a safe boundary.

The maintained reference path remains the fallback whenever admission, capability, lifetime, or validation is uncertain. A fast result with an unproven dependency is not acceptable as an exact optimization.

### 11. Advantages

- Potentially substantial savings in mono-heavy workloads
- Preserves the selected interpolation algorithm
- Clear differential oracle against one reference channel
- Independent from linear-vs-sinc quality policy

### 12. Costs and failure modes

- Persistent converter-state migration is complex
- Downstream code may assume two-channel callback layout
- Benefit is limited when voices are predominantly stereo
- Incorrect duplication boundary can alter filtering/spatialization

### 13. Evidence counters

Counters must be cheap, subsystem-owned, and snapshotted outside the hot loop. Record at least:

- mono_voice_frames
- stereo_voice_frames
- mono_specialized_frames
- reference_fallbacks_by_reason
- resampler_cpu_us
- active_mono_voice_count
- audio_deadline_misses

A local reduction is not enough. Evidence must connect route reachability and removed work to fixed guest progress, CPU/GPU time where applicable, and p95/p99 behavior.

### 14. Qualification matrix

- Bit-compare candidate mono output with each reference channel
- Pitch changes and non-integer ratios
- Loop boundaries and starvation
- Mono-to-stereo metadata changes
- Per-channel filters and HRTF enabled
- Snapshot save/load mid-phase
- Many simultaneous mono voices

Correctness runs may use validation layers, detailed comparisons, and fault injection. Performance acceptance must use optimized Release builds with matching symbols and minimal instrumentation.

### 15. Acceptance rule

Promote when output equivalence is established for admitted voices and mono-heavy Release workloads show repeatable worker-cost reduction.

### 16. Rejection rule

Reject or restrict if channel mode changes cannot be handled safely, the converter is not channel-independent, or downstream stereo state diverges before the proposed duplication point.

### 17. Related architecture and history

[[MCPX-APU-and-Audio|MCPX-APU-and-Audio]] · [[Performance-Unproven|Performance-Unproven]] · [[Hot-Path-Audio-Linear-Resampling|Hot-Path-Audio-Linear-Resampling]]

PR pages may be linked as supporting evidence, but they are not substitutes for this reference.
<!-- UNPROVEN_FULL_REFERENCE_END -->
