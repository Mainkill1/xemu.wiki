# Mono Voice Resampling

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Alternate specialized execution candidate — not yet a qualified shortcut
>
> **Why:** A proven mono source could use one-channel resampling before duplication at the correct stereo boundary.
>
> **General/reference route:** Current persistent two-channel resampler fed with duplicated mono samples.
>
> **Validity basis:** Channel-mode stability, persistent phase/history, downstream stereo boundary, loops, reset, pause, and snapshot state.
>
> **Safety note:** Remain HOLD until exact transition and snapshot semantics are proven; do not conflate it with replacing sinc interpolation.
<!-- PERFORMANCE_CLASSIFICATION_END -->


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
