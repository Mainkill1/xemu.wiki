# Span-Based Audio Fetch and Prepared Conversion Kernels

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Memory-loop restructuring  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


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

<!-- UNPROVEN_FULL_REFERENCE_START -->
## Full technical reference

> **Primary reference:** This subject page is the design and research reference for **Span-Based Audio Fetch**. Pull requests are implementation/test history only.  
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Mechanism:** Memory-loop restructuring  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579` · **Acceptance class:** intended exact or behavior-preserving for its admitted scope

### 1. Scope

Resolve one bounded contiguous guest-memory span and one conversion kernel, then process many samples/ADPCM words instead of translating and dispatching each element.

This entry remains **Unproven**: the source path and opportunity are concrete, but no accepted xemu runtime result has established that the candidate improves representative workloads. The page defines what must be bypassed, what remains mandatory, and how the hypothesis can be rejected.

### 2. Source seams

| File / function | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | get_data_ptr(), voice_get_samples() and PCM/ADPCM fetch loops |

### 3. Current execution path

```mermaid
flowchart TD
    N0["For each sample or compressed word"]
    N1["Read scatter/gather entry"]
    N0 --> N1
    N2["Resolve physical address"]
    N1 --> N2
    N3["Select format conversion"]
    N2 --> N3
    N4["Load and convert"]
    N3 --> N4
    N5["Repeat"]
    N4 --> N5
```

### 4. Candidate execution path

```mermaid
flowchart TD
    N0["Resolve current address to bounded span"]
    N1["Clamp to page/SGE/segment/loop/end boundary"]
    N0 --> N1
    N2["Select format kernel once"]
    N1 --> N2
    N3["Process all elements in span"]
    N2 --> N3
    N4["Resolve next span"]
    N3 --> N4
```

### 5. Why it may help

The current general address resolver is used at very fine granularity, including inside compressed-block word loops. Batching is useful because mappings and format do not normally change every sample. The first goal is scalar span processing; SIMD is a later independent experiment after address and format dispatch leave the inner loop.

### 6. Work removed

- Repeated scatter/gather entry reads
- Repeated address arithmetic
- Repeated physical-memory access setup
- Repeated sample-format switch dispatch

### 7. Work that remains mandatory

- Boundary checks
- Current guest bytes
- Loop/end/completion behavior
- Format-accurate conversion
- Fallback for MMIO/non-RAM or fragmented spans

### 8. Implementation sketch

```c
while (frames_remaining) {
    AudioSpan span;
    if (!resolve_audio_span(voice, guest_addr, frames_remaining,
                            &span)) {
        return fetch_reference_elementwise(voice, out,
                                           frames_remaining);
    }
    convert_kernel(span.host_ptr, out, span.frames, span.stride);
    guest_addr += span.guest_bytes;
    out += span.output_values;
    frames_remaining -= span.frames;
}
```

The sketch defines the intended boundary; it is not a complete patch and does not replace source review, ownership design, or focused tests.

### 9. Correctness contract

- A span must stop before any mapping, SGE, page, segment, loop, buffer-end, requested-output, stride, or channel-footprint boundary.
- The host pointer is valid only for the admitted mapping lifetime.
- MMIO and dynamically rerouted regions must retain the general path.

### 10. State, ownership, invalidation, and fallback

Span state is short-lived and should not survive the processing call unless a mapping epoch exists. Kernel selection may be cached by voice format, but the address/span must be revalidated at each boundary.

The maintained reference path remains the fallback whenever admission, capability, lifetime, or validation is uncertain. A fast result with an unproven dependency is not acceptable as an exact optimization.

### 11. Advantages

- Removes general work from the innermost sample loop
- Enables compiler or explicit vectorization later
- Keeps a clear elementwise fallback
- Applies to both PCM and compressed fetch paths

### 12. Costs and failure modes

- Boundary bugs can read across mappings or buffers
- Large setup cost may lose on tiny spans
- Incorrect stride/channel assumptions corrupt samples
- Host pointers cannot be retained blindly across remaps or restore

### 13. Evidence counters

Counters must be cheap, subsystem-owned, and snapshotted outside the hot loop. Record at least:

- audio_elements_fetched
- span_resolutions
- frames_per_span
- reference_fallbacks_by_reason
- SGE_reads
- format_dispatches
- fetch_cpu_us
- audio_deadline_misses

A local reduction is not enough. Evidence must connect route reachability and removed work to fixed guest progress, CPU/GPU time where applicable, and p95/p99 behavior.

### 14. Qualification matrix

- Every supported PCM format and channel count
- Page and SGE boundaries
- Odd stride and interleaving
- ADPCM block boundaries
- Loop/end/completion boundaries
- Streaming starvation
- MMIO/non-RAM rejection
- Snapshot/remap between callbacks
- Scalar candidate vs reference output hashes

Correctness runs may use validation layers, detailed comparisons, and fault injection. Performance acceptance must use optimized Release builds with matching symbols and minimal instrumentation.

### 15. Acceptance rule

Promote when spans are large/common, output and completion behavior match, and Release measurements reduce fetch cost without regressions.

### 16. Rejection rule

Reject or restrict if spans are usually tiny, setup dominates, or the mapping contract cannot safely expose bounded host pointers.

### 17. Related architecture and history

[[MCPX-APU-and-Audio|MCPX-APU-and-Audio]] · [[Performance-Unproven|Performance-Unproven]] · [[Hot-Path-Audio-ADPCM-Block-Reuse|Hot-Path-Audio-ADPCM-Block-Reuse]] · [[Memory-and-DMA|Memory-and-DMA]]

PR pages may be linked as supporting evidence, but they are not substitutes for this reference.
<!-- UNPROVEN_FULL_REFERENCE_END -->

<!-- APU_SPAN_AUDIT_ENRICHMENT_START -->
## Investigation starting point from the MCPX recheck

This page should begin from the verified current pattern rather than rediscovering it:

```text
sample or ADPCM word
    → determine voice-relative address
    → load/interpret SGE entry
    → calculate physical address
    → read guest memory
    → convert/decode
    → repeat
```

The intended optimization boundary is the largest safe contiguous span. A span must end at every boundary that can change address, ownership, format, or voice behavior:

```text
guest page
SGE entry
voice buffer end
loop point
streaming segment
ADPCM block (where required)
format/channel-layout transition
```

### Proposed span contract

```c
typedef struct VoiceSpan {
    const uint8_t *host_ptr;
    hwaddr guest_address;
    size_t guest_bytes;
    size_t sample_count;
    unsigned format;
    unsigned channels;
    unsigned segment;
} VoiceSpan;

bool resolve_voice_span(MCPXAPUState *d,
                        const VoiceCursor *cursor,
                        size_t requested_samples,
                        VoiceSpan *span);
```

The resolver must not retain a host pointer beyond the ownership window that proves the guest mapping and voice record remain stable. It must fall back to the reference path on MMIO/non-RAM mappings, unsupported interleave, ambiguous ownership, or a boundary it cannot represent.

### Classification boundary

This is an exact host optimization only if existing voice-lock/ownership semantics prove that the selected range cannot be remapped or modified in a way the current per-sample route would observe during the block.

If the candidate merely assumes that mid-block guest writes do not matter, it becomes an approximation and must be tested/labeled separately.

### Counters to add before implementation

```text
voice blocks
PCM/ADPCM samples requested
physical guest-memory reads
SGE entry reads
SGE resolutions
spans produced
average/p50/p95 span length
span splits by page/SGE/loop/segment/ADPCM/format
fallbacks by reason
sample conversion/decode CPU time
whole VP block time
```

### Negative controls

- Remap an SGE at the next boundary.
- Change guest bytes immediately before and during a block.
- Cross a guest page and SGE entry.
- Roll a streaming segment.
- Hit a loop point.
- Cross an ADPCM block boundary.
- Lock/unlock or stop/reuse a voice.
- Restore a snapshot in the middle of playback.

### Experiment order

1. Add counters to the unchanged reference path.
2. Introduce span resolution but keep the existing scalar converter/decoder.
3. Compare guest-memory reads, SGE reads, samples and output state.
4. Only after span reuse is proven, select a format-specific or SIMD kernel once per span.
5. Test optimized Release performance without diagnostic tracing.

### Acceptance rule

Promote after real workloads show useful span lengths and fewer general memory operations, every declared boundary/negative-control test passes, and whole VP/APU or frame tails improve.

### Rejection rule

Reject or narrow the route if spans are usually one sample/block, if ownership cannot be proven, or if address-resolution work is not a meaningful contributor.

See [APU / DSP Performance Investigations](APU-DSP-Performance-Investigations) for the shared campaign and [Prepared Voice Controls](Hot-Path-Audio-Prepared-Voice-Control) for the separate question of decoding voice record state once per safe block.
<!-- APU_SPAN_AUDIT_ENRICHMENT_END -->
