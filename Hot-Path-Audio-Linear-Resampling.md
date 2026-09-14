# Linear Audio Resampling

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Approximate shortcut  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Applicable approximation candidate; not implemented, not benchmarked, and not a hardware-accuracy claim.
>
> **Mechanism class:** Approximate shortcut / cheaper interpolation algorithm.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Subsystem:** MCPX APU voice processing.

## Summary

Current xemu creates a persistent two-channel libsamplerate callback converter using `SRC_SINC_FASTEST`. The proposed shortcut creates selected voice resamplers with `SRC_LINEAR` instead, leaving the callback, channel count, source progression, and surrounding voice logic unchanged for the first experiment.

This bypasses the more expensive bandlimited sinc interpolation algorithm. It also deliberately changes output samples and frequency response. The correct acceptance model is an optional audio-quality tradeoff, not output equivalence.

## Current flow

```mermaid
flowchart TD
    A[Voice needs pitch conversion] --> B[Create persistent callback resampler]
    B --> C[SRC_SINC_FASTEST, 2 channels]
    C --> D[Fetch source frames through callback]
    D --> E[Bandlimited sinc interpolation]
    E --> F[Filtering, HRTF, routing and mix bins]
```

The source comment notes that the hardware’s real interpolation may be simpler, but xemu currently retains sinc because its quality is good. That comment does not establish what the Xbox hardware did.

## Candidate flow

```mermaid
flowchart TD
    A[Voice/session policy resolved] --> B{Linear approximation selected?}
    B -->|No| C[Create SRC_SINC_FASTEST converter]
    B -->|Yes| D[Create SRC_LINEAR converter]
    C --> E[Use existing callback and voice flow]
    D --> E
    E --> F[Filtering, HRTF, routing and mix bins]
```

## What disappears

The shortcut removes sinc-filter computation from admitted voices and substitutes linear interpolation. It does **not** remove:

- source fetching;
- resampler callback and persistent state;
- pitch-ratio handling;
- loop and completion processing;
- filtering, HRTF, routing, or mixing;
- the current two-channel representation.

Mono specialization is a separate proposal documented at [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]]. Combining the two would make attribution and quality analysis much harder.

## Apply boundary

The converter type is selected when `src_callback_new()` creates persistent state. A safe first implementation should therefore be:

- startup-latched; or
- latched when a new voice resampler is created; or
- applied only after a defined voice reset that already discards current resampler history.

Changing converter type live by destroying an active `SRC_STATE` can alter buffered input, phase, output latency, and completion timing. A menu toggle that claims immediate application without defining that transition is misleading.

## Emulation boundary

The guest can observe:

- produced audio samples;
- source consumption and playback progression;
- completion/loop timing;
- buffer state and notifications;
- underruns or missed audio deadlines.

The host algorithm is not itself guest-visible, but its numerical and buffering consequences are. Therefore the shortcut is approximate even when gameplay remains functional.

## Why it may help

The opportunity is largest when:

- many active voices require resampling;
- pitch ratios vary over time;
- audio-worker CPU is material;
- the worker approaches its real-time deadline;
- the cheaper converter reduces callback time enough to prevent queue starvation.

The official libsamplerate converter set explicitly trades quality for computation cost. `SRC_LINEAR` is described as very fast but poor quality and non-bandlimited, while `SRC_SINC_FASTEST` remains a bandlimited sinc converter.

## Source and ownership map

| Area | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | `voice_resample()`, callback creation, source fetching, persistent per-voice state |
| Per-voice filter state | Owns the `SRC_STATE` and resample buffer |
| Voice reset/off paths | Reset or retire persistent converter state |
| APU worker | Executes resampling and downstream processing |
| Snapshot/lifecycle code | Must preserve or explicitly rebuild selected converter state |

## Signal tests

Different output is expected, so a simple hash comparison is insufficient. Required material includes:

- silence and DC;
- impulse response;
- low-, mid-, and high-frequency tones;
- logarithmic frequency sweep;
- white/pink noise;
- speech and music;
- fixed ratios such as 0.5, 1.0, and 2.0;
- continuously changing pitch ratios.

Measure:

- frequency response and alias products;
- sample discontinuities;
- output latency;
- frames consumed/generated;
- peak and RMS error relative to the current route;
- underruns and callback tails.

## Playback-state tests

Exercise:

- loop boundaries;
- stream starvation and recovery;
- voice stop/start and pause/resume;
- pitch changes during active playback;
- completion notifications;
- snapshot save/restore with active converter history;
- renderer/audio device teardown and restart.

A converter that produces acceptable sound but changes guest-visible source progression or completion timing has not preserved the current playback contract.

## Seen in xemu

The source-confirmed opportunity is the unconditional creation of a two-channel `SRC_SINC_FASTEST` converter for resampled voices. No current profile establishes that sinc interpolation is a top APU cost or that linear conversion improves whole-emulator performance.

The first diagnostic must measure voice-resampling time separately from fetching, filters, HRTF, DSP work, and SDL queue pacing.

## Counters and evidence

```text
resampler_instances_sinc
resampler_instances_linear
resampler_frames_requested
resampler_input_frames_consumed
resampler_output_frames_generated
resampler_cpu_ns
resampler_callback_p95_p99
apu_deadline_misses
audio_queue_underruns
voice_completion_delta
quality_metric_summary
```

Use the same executable where possible, but treat converter selection as restart/voice-lifetime state. Record the effective route rather than only the requested setting.

## Risks

- Audible aliasing, especially when downsampling.
- Harsh high-frequency content or unstable pitch transitions.
- Different internal buffering and source-consumption timing.
- Loop or completion timing changes.
- Snapshot state that does not record/recreate the selected converter.
- Lower local CPU without meaningful whole-system benefit.
- Incorrectly describing the result as more Xbox-accurate without hardware evidence.

## Qualification

1. Add a non-persistent diagnostic selection first.
2. Run signal and playback-state tests before retail performance tests.
3. Capture APU-worker Release profiles and bounded counters.
4. Run representative audio-heavy titles and compare guest progress, frame tails, APU CPU, queue health, and listening samples.
5. Use level-matched randomized listening comparisons.
6. Define an acceptable quality/error budget before interpreting results.
7. Keep `SRC_SINC_FASTEST` as the maintained exact-current-behavior route.
8. Expose a user option only if the tradeoff is repeatable and understandable.

## Disposition

**Applicable as an explicit optional approximation.** It should not be merged as an invisible optimization and should not be bundled with mono-channel specialization.

## Related pages

- [[MCPX APU & Audio|MCPX-APU-and-Audio]]
- [[Mono Voice Resampling|Hot-Path-Audio-Mono-Resampling]]
- [[Assumption-Based Shortcut Validation|Assumption-Based-Shortcut-Validation]]
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
