# Vulkan Ubershader & Hybrid Specialization
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> **Reviewed:** November 1, 2026 · **Source:** [main `b7140848`](https://github.com/Mainkill1/xemu/commit/b71408480a3a979a9c584663e1d1f400904c8bb7).
> **Release availability:** Hybrid #71, Prewarm default #150 and learned-stage readiness #228 are in [v0.8.136-0-g458730bf5373](https://github.com/Mainkill1/xemu/releases/tag/v0.8.136-0-g458730bf5373) (September 30, 2026). Completion scheduling #335 and future-launch admission #336 are in reviewed main only.

Hybrid rendering is implemented. It reduces the need to block a draw while preparing exact specialized shaders and pipelines when a compatible fallback executable is already ready. It cannot guarantee a hitch-free first launch or eliminate all shader stutter.

The control is **Machine → Settings → Advance**, in the **Vulkan** section as **Vulkan ubershader mode**. Fresh configurations select **Prewarm**; an explicitly saved mode is preserved. The policy is latched at **process startup**: restart xemu to activate a change. Renderer switching alone does not replace the startup policy. See [Using Performance Controls](Using-Performance-Controls).

## Modes

| Mode | Current behavior |
| --- | --- |
| Off | Use exact specialized shaders and pipelines. |
| Fallback | Use an already-ready, compatible fallback while exact specialization is prepared; uncovered draws may still wait. |
| Prewarm (default) | Fallback behavior plus bounded preparation from family history loaded at launch. Missing stages can be compiled asynchronously. |
| Always (diagnostic) | Prefer the admitted interpreter and do not prepare specialized fragment shaders for supported draws. A missing interpreter executable can still be constructed synchronously; unsupported/rejected states use specialization. |

Prewarm's cross-launch preparation also requires **Cache shaders**. The legacy `vk_hybrid_ubershaders` Boolean is not the current mode selector. The current default comes from [`config_spec.yml`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/config_spec.yml), the startup latch from [`ui/xemu-tweaks.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/ui/xemu-tweaks.c), and the choices from [`ui/xui/main-menu.cc`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/ui/xui/main-menu.cc).

## Complete executable readiness

The renderer must have matching shader-binding metadata, compatible resources and an exact complete graphics pipeline before switching a route. SPIR-V or a fragment module alone cannot satisfy a draw.

```mermaid
flowchart TD
    A[Draw requires effective state] --> B{Complete exact pipeline ready?}
    B -->|Yes, normal hybrid mode| C[Use specialization and record family history once]
    B -->|No| D{Mode permits and controls admitted?}
    D -->|No| E[Required specialized construction]
    D -->|Yes| F{Complete compatible fallback ready?}
    F -->|No| E
    F -->|Yes| G[Draw with fallback and current controls]
    G --> H[Queue bounded exact specialization]
    H --> I[Compiler and pipeline workers return owned results]
    I --> J[Renderer validates identity and publishes executable]
    J --> K[Later matching draw may use specialization]
    C --> L[Save newly learned recipe for future launch]
```

Always has a distinct selection policy described above. No mode consumes or omits a required draw because compilation is inconvenient. Unsupported semantics, absent resources or construction failures preserve the accurate required route.

## What changed after the original hybrid landing

[#71](https://github.com/Mainkill1/xemu/pull/71) landed the fallback/specialized/synchronous architecture. [#228](https://github.com/Mainkill1/xemu/pull/228) retained learned families when a vertex, optional geometry or fallback-fragment artifact was missing, requested missing stages asynchronously, and woke matching owners after publication. It added stable `REQUIRED > VISIBLE > PREWARM` queue priority, PFIFO completion wakeups and monotonic retry. Prewarm does not compile a missing stage synchronously on the draw path.

The current scheduling changes are:

```text
BEFORE #335
pending pipeline -> zero-deadline timer -> service pending -> timer again
AFTER #335
pending pipeline -> worker completion wake -> renderer service
failed completion -> retained bounded backoff timer -> retry

BEFORE #336
ready specialized draw -> learn family -> optional live fallback build
new live history -> eligible for speculative prewarm in the same launch
AFTER #336
ready specialized draw -> record family once -> save for future launch
validated history loaded at launch -> bounded prewarm / retry
actual draw demand and Always -> their existing required/selection paths
```

[#335](https://github.com/Mainkill1/xemu/pull/335) removes pending-job polling; it preserves timed retries for queue pressure, shader waits and failed work. [#336](https://github.com/Mainkill1/xemu/pull/336) removes optional fallback admission after already-served specialized draws. Newly observed demand remains useful history for a later launch. The session-only loaded-history flag does not change the disk ABI.

## Runtime controls and admitted semantics

The fragment interpreter is a host realization of NV2A combiner semantics. It uses the explicit **448-byte, 16-byte-aligned `PGRAPHUberControls` ABI**: 16 bytes of header, 128 bytes of eight stage words, 16 bytes of final words and 288 bytes of constants. Static assertions protect layout. It is not a raw emulator structure copied to the GPU.

Admission validates stage count, combiner bits, mux behavior, input/output encodings and final-combiner state. The specialized generator and CPU combiner oracle provide separate semantic checks. Uncertain or unsupported states fail closed to specialization. The interpreter can cost more GPU work than a specialized shader because state is interpreted at runtime.

## Ownership and bounded work

Compiler requests own immutable source and compiler configuration. The required compiler lane is independent from the speculative lane so urgent work does not sit behind queued prewarm shaders. Async compile retention is bounded to **32 jobs / 8 MiB**. Family history is bounded to **1,024 records / 8 MiB**, with at most **32 launch candidates** and a prewarm inflight ceiling of **4**; admission may use a smaller active window.

Workers return results; the renderer validates stage, generation and ticket before publishing live modules, bindings and pipelines. Pipeline work retains its required module/layout lifetime. Cache pressure can defer adoption, so a worker finish is not the same as a usable route. Shutdown stops/joins producers while dependent renderer objects still exist.

The persistent [SPIR-V store, family recipes and driver pipeline cache](Hot-Path-Vulkan-Shader-Caching) save different kinds of work. A warm file in one layer does not imply a ready fallback executable.

## Evidence and retained limits

These are dated observations on their named candidates, not measurements of every later main revision:

- **#71, September:** focused/XISO correctness and route exercise supported landing. Retail performance coverage was incomplete and warm observations were mixed; earlier diagnostic heads included adverse PGR2 cold tails. See the [integration record](PR-0071-feature-add-optional-Vulkan-ubershader) and [historical design](PR-0071-Historical-Design-and-Investigation).
- **#228, September 25:** candidate `5270e8d649` reduced warm synchronous pipeline creates from 10 to 0 in the controlled workload. Total visible work was 0.42% faster cold and 0.34% slower warm; p99 worsened 0.440 / 0.377 ms. This proves a targeted blocking reduction, not a general FPS/tail win. The [readiness record](Vulkan-Learned-Fallback-Readiness) retains exact tests and negative controls.
- **#335, October 7:** balanced Deck PGR2 route data improved cadence, CPU and tails. The accepted **2.40% texture-control p95/max increase**, Windows cache-ineligible timings and missing readiness oracles remain disclosed in the PR.
- **#336, October 7:** parent `ecd776d45227` versus candidate `458e000d1e`, Deck Vulkan ABBA/BAAB (four runs each), improved median guest cadence 9.505→14.974/s, process CPU 364.131→276.695% and guest p99 interval 199.448→102.395 ms. These are route/guest measurements, not host-presented FPS or equal simulation progress. A **separate seeded-history candidate produced black images and stopped flips while its seeded parent passed**. A later candidate pass did not repair or erase that intermittent unresolved observation; the owner explicitly accepted proceeding with that risk. Synthetic results were mixed/inconclusive, Windows cache qualification and readiness oracles remained missing, and full raw evidence is private.

Learning needs both prior history and lead time. Empty-history controls remain uncovered on first demand. Compilation contention, interpreter GPU cost, driver behavior, route bookkeeping and resource pressure can outweigh the saved current-draw work.

## Current source map

| File | Responsibility |
| --- | --- |
| [`vk/shaders.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/shaders.c) | Stage requests, controls, module adoption and binding selection |
| [`vk/draw.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/draw.c) | Exact pipeline selection, worker completion, prewarm service and draw |
| [`vk/hybrid-family.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-family.c) | Retained families, once-only history and failure handling |
| [`vk/hybrid-ready.h`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-ready.h) | Generation-safe readiness, bounded service and retry |
| [`vk/hybrid-compiler.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-compiler.c) / [`hybrid-pipeline-builder.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-pipeline-builder.c) | Owned worker queues and pipeline construction |
| [`vk/hybrid-family-history.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-family-history.c) / [`hybrid-prewarm.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/hybrid-prewarm.c) | Bounded recipes, launch eligibility and prewarm policy |
| [`vk/ubershader-controls.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/vk/ubershader-controls.c) / [`glsl/psh-uber.c`](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/hw/xbox/nv2a/pgraph/glsl/psh-uber.c) | Fail-closed packet and runtime combiner |

See [Vulkan Renderer](Vulkan-Renderer), [Shader Binding & Compilation](Vulkan-Shader-Binding-and-Compilation), [Hybrid Cold Trace](PR-0071-Hybrid-Cold-Trace-Reference) and [Vertex Uploads](Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime).
