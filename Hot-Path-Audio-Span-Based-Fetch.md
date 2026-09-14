# Span-Based Audio Fetch and Prepared Conversion Kernels

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Loop and memory-access restructuring — not a shortcut
>
> **Why:** Address translation and format dispatch move outside the innermost sample/word loop for a bounded valid span.
>
> **General/reference route:** Resolve each sample/word through the current general fetch path.
>
> **Validity basis:** Page, SGE, segment, loop, buffer-end, channel-footprint, source-stride, and ordinary-RAM mapping boundaries.
>
> **Safety note:** The span must stop before any dependency changes; MMIO or rerouted memory cannot be treated as a retained RAM pointer.
<!-- PERFORMANCE_CLASSIFICATION_END -->


> **Status:** Source-backed data-access restructuring candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** MCPX APU scatter/gather translation and PCM/ADPCM source fetching in `voice_get_samples()`.

Current non-streaming audio fetching can resolve guest audio addresses at a much finer granularity than the work being consumed. This candidate resolves a bounded contiguous span once, chooses a format-specific conversion route once, and processes all samples or compressed words that remain valid within that span.

## Why this is applicable

`get_data_ptr()` reads a scatter/gather entry to translate an audio address. Current source uses it while fetching non-streaming PCM data and inside the loop that reads individual words of an ADPCM block.

The conversion path also makes format/channel decisions close to the inner sample loop. These decisions and address translations often remain constant for multiple adjacent samples.

This candidate is not the same as direct RAM pointer use everywhere. QEMU physical address spaces may contain RAM, MMIO, aliases or dynamically rerouted regions. A fast span must be proven to be ordinary mapped RAM with a bounded lifetime.

## Why it may help

Potentially avoided work includes:

- scatter/gather entry reads per sample or per four-byte ADPCM word;
- repeated physical-address translation;
- repeated format/channel dispatch;
- repeated source-stride calculation;
- small per-sample helper calls;
- barriers to compiler vectorization caused by general-purpose control flow.

The expected primary metric is:

```text
address translations per decoded sample
```

Only after that structural overhead is removed does scalar versus auto-vectorized versus explicit SIMD conversion become a useful comparison.

## Current flow

```mermaid
flowchart TD
    A[Need next sample or ADPCM word] --> B[Calculate guest audio address]
    B --> C[Read scatter/gather entry]
    C --> D[Resolve physical address]
    D --> E[Read source bytes/word]
    E --> F[Inspect format and channel mode]
    F --> G[Convert/decode contribution]
    G --> H{More requested data?}
    H -->|Yes| A
    H -->|No| I[Return samples and update position]
```

## Candidate flow

```mermaid
flowchart TD
    A[Current address, format and requested output] --> B[Resolve scatter/gather entry once]
    B --> C[Calculate safe contiguous source span]
    C --> D[Clamp at page/SGE, segment, loop, buffer and output boundaries]
    D --> E[Select conversion/fetch kernel once]
    E --> F[Process eligible samples or words in span]
    F --> G[Advance source and output positions]
    G --> H{Request complete?}
    H -->|No| A
    H -->|Yes| I[Publish position/completion/notification state]
```

## Safe span definition

The span must stop at every boundary that can change translation or semantics:

- scatter/gather page or entry boundary;
- stream segment boundary;
- source buffer end;
- loop start/end transition;
- ADPCM block boundary where required;
- requested output capacity;
- source stride/channel footprint;
- guest range or physical mapping limit;
- any point where notifier/completion behavior changes.

A span based only on byte contiguity is insufficient if one logical sample crosses the boundary or if the next sample changes loop/segment state.

## Prepared conversion kernels

A compact plan can select routes such as:

```text
unsigned 8-bit mono
signed 16-bit mono
signed 16-bit stereo
ADPCM block-word copy
stream-backed versus SGE-backed source
```

The selected kernel receives already validated source and output bounds. It must not own loop, completion or notification policy; those remain in the caller.

## Emulation boundary

The guest observes audio content, playback position, looping and notifications. It does not observe whether xemu translated each word independently or processed a validated RAM span.

Equivalent behavior requires:

- identical sample conversion and ordering;
- identical address wrapping and segment transitions;
- identical current-buffer offset updates;
- identical voice completion and notification timing at processing boundaries;
- no reading beyond validated guest memory.

## Seen in the wild

**Direct QEMU precedent:** QEMU's memory APIs distinguish RAM mappings from generic address-space access. High-throughput devices commonly process bounded mapped spans when the region is safe, while retaining generic access/fallback behavior at boundaries or for non-RAM regions.

**General codec precedent:** decoders normally select a sample-format/channel conversion loop outside the innermost sample iteration rather than redispatching the same format for each value.

These precedents support the shape of the optimization, not a raw pointer shortcut without QEMU mapping and lifetime checks.

## Code and ownership map

| Area | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c::get_data_ptr()` | Current SGE translation |
| `voice_get_samples()` | Fetch, conversion, loop and completion policy |
| APU voice worker | Owns processing and current playback state |
| Guest physical memory / SGE table | Source mapping that must remain live and bounded |

A first implementation can keep generic physical reads at every span boundary and process only the interior with a direct bounded pointer.

## Evidence and counters

```text
audio_source_bytes
samples_decoded
sge_translation_calls
resolved_spans
span_samples
span_boundary_page
span_boundary_loop
span_boundary_segment
span_fallback_non_ram
kernel_unsigned8_mono
kernel_signed16_mono
kernel_signed16_stereo
fetch_cpu_ns
```

Useful ratios:

```text
translations per sample
average samples per span
fallback percentage
```

## Risks

- Crossing an SGE/page boundary with a stale pointer.
- Assuming stereo/tightly packed data where source stride differs.
- Reading past a loop or segment boundary before publishing completion state.
- Caching a mapping across guest remap or snapshot restoration.
- Treating MMIO/alias regions as ordinary RAM.
- Changing sample conversion rounding or sign extension while specializing kernels.
- Vectorizing before semantics are isolated, making failures harder to attribute.

## Qualification

1. Add focused tests for spans ending one byte/sample before and at every boundary.
2. Exercise SGE entries that are contiguous in guest address but noncontiguous physically.
3. Exercise mono/stereo and every supported PCM format.
4. Exercise ADPCM blocks split across SGE boundaries.
5. Exercise stream segments, looping, voice completion and notifications.
6. Exercise snapshot save/restore and voice reset while a plan exists.
7. Compare exact output samples/hashes with the reference path.
8. Measure translations per sample and audio-worker CPU before considering SIMD.
9. Retain a generic per-access fallback for unsupported mappings.

## Disposition

**Applicable and potentially high value, but structurally invasive.** Implement after smaller audio candidates establish reliable output and lifecycle oracles.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Prepared Voice Controls|Hot-Path-Audio-Prepared-Voice-Control]]
- [[ADPCM Block Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]]
- [[Mono Resampling|Hot-Path-Audio-Mono-Resampling]]
- [[Memory & DMA|Memory-and-DMA]]
- [[MCPX APU & Audio|MCPX-APU-and-Audio]]
