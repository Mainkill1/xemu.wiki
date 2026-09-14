# Audio Attenuation Lookup Table

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Exact finite-domain precomputation — not a shortcut
>
> **Why:** All 4,096 possible 12-bit attenuation results are prepared from the unchanged reference formula.
>
> **General/reference route:** Evaluate the current `powf()` expression for each call.
>
> **Validity basis:** Exhaustive bit/value comparison under supported floating-point settings, including the mute sentinel.
>
> **Safety note:** An exact table may become the normal implementation after proof; it need not remain a user-facing bypass.
<!-- PERFORMANCE_CLASSIFICATION_END -->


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
