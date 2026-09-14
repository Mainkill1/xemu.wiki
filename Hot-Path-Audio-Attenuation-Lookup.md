# Audio Attenuation Lookup Table

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Finite-domain precomputation  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-backed finite-domain optimization candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** MCPX APU voice-volume preparation in `hw/xbox/mcpx/apu/vp/vp.c`.

This is the smallest and most mechanically testable candidate in the additional audit. xemu currently evaluates a power function for a 12-bit input whose complete domain contains only 4,096 values.

## Why this is applicable

Current code uses:

```c
static float attenuate(uint16_t vol)
{
    vol &= 0xFFF;
    return (vol == 0xFFF) ? 0.0 :
           powf(10.0f, vol / (64.0 * -20.0f));
}
```

Voice processing calls this calculation while preparing gains for multiple mix-bin routes. The monitor/debug route can request additional attenuation calculations.

No existing hot-path page covers MCPX APU finite-domain preparation. This is therefore a new audio candidate rather than an extension of the graphics shortcut controls.

## Why it may help

A table generated once with the existing reference expression can replace repeated `powf()` calls with:

```text
mask 12-bit value
    -> indexed load
    -> gain
```

The complete table is 4,096 floats, or 16 KiB with 32-bit `float` entries.

The likely benefit scales with:

```text
active voices
× routed mix bins per voice
× audio processing callbacks
× attenuation evaluations per callback
```

This is primarily an audio-thread CPU optimization. It is not expected to alter GPU work or rendering frame construction, though reducing an overloaded audio worker could affect whole-emulator scheduling.

## Current flow

```mermaid
flowchart TD
    A[Read 12-bit attenuation field] --> B[Mask to 0xFFF]
    B --> C{Mute sentinel 0xFFF?}
    C -->|Yes| D[Return 0.0]
    C -->|No| E[Evaluate division and powf]
    E --> F[Return linear gain]
    F --> G[Apply route/monitor gain]
    D --> G
```

## Candidate flow

```mermaid
flowchart TD
    A[APU initialization before voice workers] --> B[For all values 0 through 4095]
    B --> C[Evaluate unchanged reference attenuation]
    C --> D[Store float in immutable table]
    E[Voice processing] --> F[Mask volume to 12 bits]
    F --> G[Load attenuation_table index]
    G --> H[Apply route/monitor gain]
```

The table should initially be generated at runtime from the unchanged expression. That avoids hand-generated constants and keeps the active host math implementation aligned with the reference.

## Correctness contract

The optimization must preserve:

- the `0xFFF` mute sentinel;
- every 12-bit input result under supported build/FPU settings;
- the current expression's intermediate precision and conversion behavior;
- gain application order and channel routing;
- NaN/finite behavior if toolchain or floating-point mode changes.

Rewriting division as multiplication by a reciprocal is a separate numerical change and should not be bundled with table introduction.

## Ownership and publication

The table is immutable after initialization. It must be fully initialized before the APU voice worker can call the lookup helper.

Good implementation options include:

- initialization during APU/voice-processor setup;
- a thread-safe one-time initializer before worker creation;
- a compile-time generated table only after exact cross-toolchain equivalence is established.

There is no reason for a per-call lock, atomic lookup or user-facing setting in the final product if exhaustive equivalence is proven. A temporary diagnostic switch may still be useful during qualification.

## Seen in the wild

**General DSP precedent:** finite-domain nonlinear transfer functions are frequently represented by lookup tables when the domain is small and fixed. The important xemu-specific advantage is unusually strong: every possible 12-bit input can be exhaustively compared to the maintained reference calculation.

This page does not claim the physical MCPX uses the same table. The optimization changes only how xemu computes its existing approximation.

## Evidence and counters

Useful temporary counters/timers:

```text
attenuation_requests
attenuation_reference_calls
attenuation_table_lookups
active_voice_frames
route_gain_preparation_ns
voice_process_cpu_ns
```

The route counter proves whether attenuation math is frequent enough to matter. A microbenchmark alone is insufficient if real workloads rarely call the helper.

## Risks

- Table initialized after a worker begins reading it.
- Reference and table generated under different floating-point modes.
- Accidental reciprocal rewrite changes rounding.
- Mute sentinel handled through the generic formula instead of preserving zero.
- Benchmark instrumentation costs more than the removed lookup work.
- Faster local math produces no measurable whole-audio or whole-emulator effect.

## Qualification

1. Exhaustively compare all 4,096 entries against the original helper.
2. Verify bitwise equality where the supported platform/toolchain permits it; otherwise document exact tolerance and why bitwise equality is unavailable.
3. Test `0`, representative midpoints, `0xFFE`, `0xFFF` and masked values above 12 bits.
4. Run voice-routing, monitor and mute oracles.
5. Compare audio output hashes/samples across PCM and ADPCM workloads.
6. Profile Release builds with counters disabled for acceptance timing.
7. Measure audio-thread CPU, underruns, callback duration tails and whole-emulator guest progress.

## Disposition

**Applicable and worth a focused experiment.** Because the domain is exhaustive and the final route can be immutable, this candidate should not automatically become a permanent Advanced toggle.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
- [[MCPX APU & Audio|MCPX-APU-and-Audio]]

<!-- UNPROVEN_FULL_REFERENCE_START -->
## Full technical reference

> **Primary reference:** This subject page is the design and research reference for **Audio Attenuation Lookup**. Pull requests are implementation/test history only.  
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Mechanism:** Finite-domain exact precomputation  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579` · **Acceptance class:** intended exact or behavior-preserving for its admitted scope

### 1. Scope

Replace repeated 12-bit attenuation powf calculations with an exhaustively verified 4,096-entry lookup table.

This entry remains **Unproven**: the source path and opportunity are concrete, but no accepted xemu runtime result has established that the candidate improves representative workloads. The page defines what must be bypassed, what remains mandatory, and how the hypothesis can be rejected.

### 2. Source seams

| File / function | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | attenuate() and voice_process() mix-bin gain preparation |

### 3. Current execution path

```mermaid
flowchart TD
    N0["Read 12-bit volume field"]
    N1["Handle 0xFFF mute sentinel"]
    N0 --> N1
    N2["Evaluate powf expression"]
    N1 --> N2
    N3["Apply result to mix-bin/monitor gain"]
    N2 --> N3
    N4["Repeat for active routes"]
    N3 --> N4
```

### 4. Candidate execution path

```mermaid
flowchart TD
    N0["Read 12-bit volume field"]
    N1["Index immutable 4096-entry table"]
    N0 --> N1
    N2["Apply precomputed gain"]
    N1 --> N2
    N3["Use unchanged mixing path"]
    N2 --> N3
```

### 5. Why it may help

The complete input domain is only 4,096 values. The current expression can run repeatedly for up to eight mix-bin routes and additional monitor paths across active voices. Unlike an approximate polynomial, a table generated from the unchanged reference expression can preserve the current implementation's values exactly for the supported host floating-point environment.

### 6. Work removed

- Repeated powf() evaluation
- Repeated division/exponent preparation
- Repeated mute-branch work if the table includes the sentinel

### 7. Work that remains mandatory

- Voice-control reads
- Mix-bin routing
- Sample multiplication and accumulation
- Envelope/filter progression
- Any desired future change to the attenuation law

### 8. Implementation sketch

```c
static float attenuation_table[1u << 12];

static void init_attenuation_table(void)
{
    for (unsigned value = 0; value < 4096; value++) {
        attenuation_table[value] = attenuate_reference(value);
    }
}

static inline float attenuate_cached(uint16_t volume)
{
    return attenuation_table[volume & 0x0fff];
}
```

The sketch defines the intended boundary; it is not a complete patch and does not replace source review, ownership design, or focused tests.

### 9. Correctness contract

- Every table entry must match the current reference result bit-for-bit under the supported build/runtime floating-point policy.
- The 0xFFF mute sentinel must remain exactly zero.
- Table initialization must complete before voice workers can read it.

### 10. State, ownership, invalidation, and fallback

The table is immutable after initialization and can be shared by all voices without locking. Runtime generation is preferable for the first patch because it preserves the exact expression/compiler/libm environment rather than embedding rounded decimal constants.

The maintained reference path remains the fallback whenever admission, capability, lifetime, or validation is uncertain. A fast result with an unproven dependency is not acceptable as an exact optimization.

### 11. Advantages

- Tiny 16 KiB table
- Exhaustive correctness test over the full domain
- No per-voice invalidation state
- Potentially removes an expensive library/math path

### 12. Costs and failure modes

- Cache locality may be worse than arithmetic if calls are very rare
- Cross-platform libm differences affect a build-generated table if serialized
- Changing the reference formula requires regenerating/retesting the table
- May produce no measurable whole-workload gain

### 13. Evidence counters

Counters must be cheap, subsystem-owned, and snapshotted outside the hot loop. Record at least:

- attenuate_calls
- attenuation_table_hits
- powf_calls_avoided
- active_voice_count
- voice_worker_cpu_us
- audio_deadline_misses

A local reduction is not enough. Evidence must connect route reachability and removed work to fixed guest progress, CPU/GPU time where applicable, and p95/p99 behavior.

### 14. Qualification matrix

- Compare all 4096 entries against attenuate_reference()
- Test the mute sentinel and nearby values
- Run with zero, one, and many active voices
- Exercise all eight mix bins and monitor routing
- Compare output hashes for fixed audio fixtures
- Measure an uninstrumented Release build

Correctness runs may use validation layers, detailed comparisons, and fault injection. Performance acceptance must use optimized Release builds with matching symbols and minimal instrumentation.

### 15. Acceptance rule

Promote when exhaustive equality passes on supported platforms and representative audio workloads show repeatable local or whole-thread savings above noise.

### 16. Rejection rule

Reject as a performance project if attenuation calls are too infrequent or table lookup does not reduce measured cost; retain only if the simplification is still worthwhile and tested.

### 17. Related architecture and history

[[MCPX-APU-and-Audio|MCPX-APU-and-Audio]] · [[Performance-Unproven|Performance-Unproven]] · [[Hot-Path-Audio-Prepared-Voice-Control|Hot-Path-Audio-Prepared-Voice-Control]]

PR pages may be linked as supporting evidence, but they are not substitutes for this reference.
<!-- UNPROVEN_FULL_REFERENCE_END -->
