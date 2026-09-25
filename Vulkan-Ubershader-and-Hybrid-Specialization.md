# Vulkan ubershader and hybrid specialization — current implementation

This page contains the project's earlier architecture discussion below. PR #71 merged into `main` at `322986f4c5502b3fa887a9605ac8cd88e9b2c579`. The accepted implementation uses **complete executable readiness**: a specialized fragment module alone cannot trigger a route change. A ready route requires matching shader-binding metadata and an exact ready graphics pipeline. When neither route is ready, the draw constructs only the normal specialization and queues preparation of a reusable fallback family afterward. When a compatible fallback is ready, its 448-byte admitted combiner controls supply the draw while background compilation and pipeline construction prepare the exact specialization. Publication stays on the renderer thread, and resource rollover does not turn a valid fallback into an unsupported route.

See [[PR #71 current integration record|PR-0071-feature-add-optional-Vulkan-ubershader]] for exact source and test identities, [[historical design|PR-0071-Historical-Design-and-Investigation]] for the original proposal, [[hybrid cold-trace reference|PR-0071-Hybrid-Cold-Trace-Reference]] for diagnostic event meanings, and [[learned fallback readiness|Vulkan-Learned-Fallback-Readiness]] for the later missing-stage repair, failed attacks, and synthetic evidence. The switch is Machine → Settings → Advance Performance → Vulkan → Vulkan ubershader, default Off and restart-latched.

---

## Earlier architecture discussion (historical)

The diagrams and source comments below were written during design iterations and may show module-level readiness or renderer-thread pipeline creation that the current implementation replaced.

# Vulkan Ubershader & Hybrid Specialization

The Vulkan ubershader path exists to remove a specific first-use dependency from the draw path: a fragment-combiner state that xemu has never compiled before should not necessarily force the renderer to stop and wait for glslang before it can issue the draw.

This page documents the architecture rather than the lifetime of a particular pull request. The active implementation/research reference is [PR #71](https://github.com/Mainkill1/xemu/pull/71).

> Related background: [[Vulkan Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] explains why shader-binding misses, stage-module misses, and graphics-pipeline misses are separate events and why first-seen shader compilation became a target.

## Problem being solved

PR #68 established that some slow frames contain genuinely first-seen shader sources. A same-process cache cannot remove compilation work for a source that has never existed in the process, and a persistent cache only helps when the artifact has already been seen in an earlier run.

The synchronous dependency is conceptually:

```text
draw request
    ↓
specialized shader missing
    ↓
generate GLSL
    ↓
glslang → SPIR-V
    ↓
create Vulkan module / reflection state
    ↓
prepare graphics pipeline
    ↓
draw
```

The hybrid design changes the dependency graph for supported fragment-combiner states:

```text
draw request
    ↓
specialized shader ready?
    ├─ yes → specialized draw
    │
    └─ no
        ↓
      state supported by fallback?
        ├─ no → required synchronous specialization
        │
        └─ yes
            ↓
          draw with precompiled ubershader
            +
          queue specialization in background
            ↓
          renderer publishes completed specialization
            ↓
          later matching draws use specialized shader
```

The goal is not to eliminate specialized shaders. The ubershader is a latency-hiding fallback while specialization catches up.

## Architecture at a glance

```mermaid
flowchart TD
    A[Draw requires fragment shader] --> B{Specialized binding ready?}
    B -->|Yes| C[Use specialized shader]
    B -->|No| D{State admitted by ubershader?}
    D -->|No| E[Required synchronous specialization]
    E --> C
    D -->|Yes| F[Pack 448-byte runtime controls]
    F --> G{Matching specialization already pending?}
    G -->|Yes| H[Use ubershader]
    G -->|No| I{Speculative queue has capacity?}
    I -->|Yes| J[Queue specialization]
    I -->|No| K[Use ubershader and retry later]
    J --> H
    K --> H
    H --> L[Issue draw]
    J --> M[Background GLSL → SPIR-V]
    M --> N[Renderer validates completion]
    N --> O[Create/publish Vulkan specialization]
    O --> P[Advance selection state]
    P --> C
```

## Important source files

| File | Responsibility |
| --- | --- |
| `hw/xbox/nv2a/pgraph/vk/shaders.c` | Shader-state selection, module lookup, hybrid route selection, background-result publication, descriptor/control upload |
| `hw/xbox/nv2a/pgraph/vk/hybrid-policy.c/.h` | Pure routing policy and retry metadata for specialized/fallback/synchronous decisions |
| `hw/xbox/nv2a/pgraph/vk/hybrid-compiler.c/.h` | Independent speculative and required compiler workers, bounded queueing, deep-owned compile jobs |
| `hw/xbox/nv2a/pgraph/vk/ubershader-controls.c/.h` | Stable 448-byte control ABI, validation, fail-closed admission |
| `hw/xbox/nv2a/pgraph/glsl/psh-uber.c/.h` | Runtime NV2A fragment-combiner interpreter emitted as GLSL |
| `hw/xbox/nv2a/pgraph/glsl/psh.c/.h` | Specialized fragment-shader generation and shared combiner semantics |
| `hw/xbox/nv2a/pgraph/vk/ubershader-combiner-oracle.c/.h` | CPU-side semantic oracle used to validate combiner behavior |
| `hw/xbox/nv2a/pgraph/vk/renderer.c/.h` | Renderer lifetime, worker shutdown, pending completion processing, Vulkan ownership |
| `ui/xemu-tweaks.c/.h`, `ui/xui/main-menu.cc` | User-facing feature controls and restart-latched behavior |

## Specialized shader versus ubershader

The normal specialized path converts guest combiner state into generated shader code:

```text
guest combiner state
    ↓
GLSL generator
    ↓
state becomes constants / code structure in GLSL
    ↓
glslang
    ↓
specialized SPIR-V
```

The ubershader instead moves that state into runtime data consumed by an already compiled interpreter:

```text
guest combiner state
    ↓
validated control packet
    ↓
already compiled fragment interpreter
    ↓
runtime register/branch/math execution
```

This is the central trade-off:

| Path | First-use CPU cost | GPU shader cost | Correctness boundary |
| --- | --- | --- | --- |
| Specialized | May require synchronous GLSL + glslang | Narrow, state-specific shader | Existing specialized generator |
| Ubershader | Avoids waiting on a new admitted specialization | More runtime branching/register work | Only explicitly admitted states |

The fallback therefore optimizes latency, not necessarily raw GPU execution time.

## The 448-byte control ABI

The renderer does not upload a raw C emulator structure to the shader. PR #71 defines an explicit, aligned ABI called `PGRAPHUberControls`.

Current layout:

```text
bytes 0..15     header[4]
                ABI version
                active stage count
                combiner control
                reserved zero

bytes 16..143   8 stages × 4 uint32 values
                RGB inputs
                alpha inputs
                RGB outputs
                alpha outputs

bytes 144..159  final_words[4]

bytes 160..447  18 × vec4 float constants

Total           448 bytes
Alignment       16 bytes
```

The source enforces the offsets and total size with static assertions.

A defined packet is important because raw host structs can change because of padding, `bool` width, enum representation, compiler layout choices, or future refactors. The GLSL consumer needs a stable binary contract.

## Admission is fail-closed

The ubershader does **not** claim to execute arbitrary NV2A state. `pgraph_vk_pack_ubershader_controls()` validates the decoded combiner state before a fallback draw is allowed.

Current rejection classes cover conditions including:

- invalid/null source or destination;
- unsupported stage count;
- unsupported combiner-control bits;
- unsupported LSB mux behavior;
- invalid RGB or alpha input encodings;
- invalid RGB or alpha output encodings;
- unsupported final-combiner state or input encodings;
- unsupported final-combiner flags.

The architectural rule is:

```text
state is representable by the runtime ABI
    → fallback is eligible

state is not representable or validation is uncertain
    → fall back to the normal required specialized path
```

Correctness wins over fallback coverage. Unsupported state should cost a synchronous compile rather than silently render through an interpreter that cannot prove equivalent behavior.

## Runtime combiner interpreter

`psh-uber.c` emits the fragment-side interpreter. It mirrors NV2A combiner concepts using runtime control data rather than baking all of them into generated source.

The runtime path handles concepts such as:

- combiner input mappings;
- output mappings;
- R0/R1-style temporary registers;
- stage constants;
- textures;
- fog-related inputs;
- mux selection;
- dot-product operations;
- RGB and alpha writes;
- final combiner processing;
- EF product behavior where admitted.

The CPU combiner oracle and focused tests are important because this is effectively a second implementation of combiner semantics. The specialized generator remains the behavioral reference; the runtime interpreter must agree for every state it admits.

## Hybrid routing policy

The policy exposes three final route classes:

```text
PGRAPH_VK_HYBRID_USE_SPECIALIZED
PGRAPH_VK_HYBRID_USE_FALLBACK
PGRAPH_VK_HYBRID_USE_SYNCHRONOUS
```

The decision input includes:

- whether specialization is already ready;
- matching background-work status;
- current selection epoch;
- retry-after epoch;
- attempt count / maximum attempts;
- whether the fallback pipeline exists;
- whether fallback draw resources are ready;
- whether the speculative queue has capacity.

Typical routing is:

| Condition | Route | Meaning |
| --- | --- | --- |
| Specialized executable state already ready | Specialized | Fast path; fallback is unnecessary |
| No specialization, fallback usable, no job pending, queue available | Fallback + enqueue | Draw now and begin specialization |
| Matching specialization already pending | Fallback | Keep drawing while worker finishes |
| Queue temporarily unavailable/backed off | Fallback | Draw now; retry specialization later |
| Fallback pipeline/resources unavailable | Synchronous | Required dependency cannot be hidden |
| Failure became permanent / attempts exhausted | Synchronous | Stop retrying speculative work |

The policy records reasons such as specialization-ready, fallback-and-enqueue, pending work, queue backoff, failure backoff, permanent failure, queue full, no fallback pipeline, and no draw resources.

## Generation, ticket and epoch identity

Asynchronous work introduces a lifetime problem: by the time a worker finishes, the renderer may no longer want or own the state associated with the job.

Each work record therefore tracks metadata including:

```text
generation
ticket
retry_after_epoch
attempts
max_attempts
status
```

A background completion is not publishable merely because it returned SPIR-V. The renderer validates that the completion still matches the current generation and ticket and that the corresponding work is still pending.

This prevents stale work from an older renderer generation, replaced request, or retry cycle from being adopted into current cache state.

The `selection_epoch` serves a different purpose: it lets the binding fast path know when relevant route-selection state has changed. This avoids repeatedly reproving the same route for an unchanged effective shader state.

## Two compiler execution lanes

The hybrid compiler deliberately owns **two independent workers**:

```text
speculative worker
    bounded async queue
    prepares future specializations

required worker
    blocking request lane
    services a draw dependency that must complete now
```

The current speculative limits are:

```text
max_async_jobs  = 32
max_async_bytes = 8 MiB
```

These are limits on retained work, not targets for concurrency.

The separation exists to prevent head-of-line blocking. A required draw dependency must not sit behind a long queue of speculative shaders merely because both need glslang.

`HybridCompilerJob` deep-copies the GLSL and compiler configuration associated with the request. Workers therefore do not depend on renderer-owned mutable buffers remaining unchanged while compilation is in flight.

## Thread and ownership boundary

```mermaid
sequenceDiagram
    participant R as Renderer / PGRAPH thread
    participant S as Speculative compiler worker
    participant Q as Required compiler worker
    participant V as Vulkan renderer state

    R->>R: Detect specialized miss
    R->>R: Validate fallback admission
    R->>R: Pack controls
    R->>S: Submit immutable compile request
    R->>V: Draw using fallback

    S->>S: glslang → SPIR-V
    S-->>R: Queue completed SPIR-V

    alt draw later requires synchronous specialization
        R->>Q: Submit required compile request
        Q->>Q: glslang → SPIR-V
        Q-->>R: Return required result
    end

    R->>R: Validate generation + ticket
    R->>V: Create/publish renderer-owned Vulkan state
    R->>R: Advance selection state
```

The ownership rule is intentionally narrow:

**Worker-safe work**

- CPU-side compilation;
- immutable/deep-owned GLSL and compiler configuration;
- returning SPIR-V bytes and request identity.

**Renderer-owned work**

- adopting completion metadata;
- creating/publishing `VkShaderModule` and related renderer cache state;
- mutating LRU/cache entries;
- changing currently selected shader binding state;
- Vulkan-resource teardown.

`renderer.c` also stops the hybrid compiler before renderer teardown so a worker cannot publish into destroyed state.

## Descriptor layout and per-draw controls

The fallback needs the 448-byte control packet visible to the fragment shader. When the restart-latched ubershader mode is enabled, the renderer extends the descriptor layout with a dynamic uniform-buffer binding.

```text
normal layout
    vertex UBO
    fragment UBO
    texture bindings

ubershader-enabled layout
    existing bindings
    + dynamic UBO for PGRAPHUberControls
```

The descriptor pool similarly includes dynamic-uniform capacity only when the runtime path is enabled.

A control-only change does not automatically force allocation/update of a fresh descriptor set. The upload path can append a new control block and reuse the prior descriptor set with a different dynamic offset. This matters because descriptor churn could otherwise replace one first-use CPU cost with another steady-state cost.

## Route-selection fast path

Early diagnostics found that hybrid route selection was being entered far more often than shader bindings actually changed. One prior diagnostic measured roughly:

```text
~3,078 route probes / guest frame
```

After skipping route selection when the effective state remained unchanged and the bound route was already specialized, the probe rate fell to roughly:

```text
~503 probes / guest frame
```

That diagnostic materially reduced measured route-selection CPU. It is a good example of why the fallback itself is not the only performance concern: adding a sophisticated miss path can become a regression if its decision machinery is paid on every ordinary draw.

## Warm-cache interaction

The hybrid path is not a replacement for persistent SPIR-V reuse.

The intended order is broadly:

```text
specialized object already live?
    → use it

known source available through persistent SPIR-V cache?
    → rebuild required renderer-owned state without glslang where valid

unseen admitted state?
    → fallback now + specialize asynchronously

unsupported or required state?
    → synchronous specialized route
```

This keeps warm reuse and unseen-state latency hiding as separate optimizations.

## Failure behavior

The design must remain useful when asynchronous work cannot proceed.

Examples:

- queue full → use eligible fallback and retry later;
- temporary compile failure → record backoff, continue fallback where valid;
- attempts exhausted/permanent failure → stop speculative retries and use synchronous specialization when required;
- fallback resources unavailable → synchronous path;
- admission rejected → synchronous path;
- stale completion metadata → discard rather than publish;
- renderer stopping → workers stop before Vulkan/cache destruction.

No route is allowed to skip a required draw merely because specialization is inconvenient.


## Fidelity boundary of the ubershader

The ubershader is not an attempt to reproduce a hidden NV2A “generic shader.” It is an alternate **host implementation** of the same admitted NV2A combiner semantics.

```mermaid
flowchart TD
    A[One NV2A combiner state] --> B{Host realization}
    B --> C[Specialized generated shader]
    B --> D[Precompiled runtime interpreter + controls]
    C --> E[Expected fragment result]
    D --> E
```

Correctness therefore requires semantic equivalence for every admitted state, not architectural resemblance between the two host paths. Fail-closed admission is the fidelity boundary: when the runtime ABI/interpreter cannot prove coverage, the renderer must return to the established specialized path.

## Performance interpretation

Avoid treating an ubershader as automatically faster. It moves work between regions:

```text
CPU first-use stall
    ↓ potentially reduced

GPU fragment execution cost
    ↑ potentially increased

route-selection / descriptor / queue bookkeeping
    ↑ added overhead that must remain small
```

The feature is successful only if the reduction in cold-frame blocking is larger than the new steady-state and GPU costs across representative games.

Historical PR #71 data is therefore evidence, not proof of a completed win. Earlier tested heads showed functional correctness but adverse PGR2 cold-frame tails, including isolated >80 ms events. Later diagnostics reduced route-selection overhead substantially, and the current head separates required compilation from speculative work, but exact-head retail qualification remains incomplete.

## Related Development

### PR #68 — shader-module miss classification

[PR #68](https://github.com/Mainkill1/xemu/pull/68) established the need for this architecture. Its completed diagnostic captured 141 stage-module misses: 121 first-seen stage/source identities and 20 different-key/same-source repeats. The primary reproduced hitch contained four genuinely first-seen sources and about 18.217 ms of glslang work.

See [[Vulkan Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]].

### PR #70 — persistent shader cache

PR #70 addresses a different case: shader source/compile artifacts that are already known from earlier execution. Hybrid fallback is aimed at an admitted state that is not already warm.

### PR #71 — Vulkan ubershader

[PR #71](https://github.com/Mainkill1/xemu/pull/71) is the active implementation/research branch for the architecture documented here.

Current architectural state at the documented head:

- 448-byte stable control packet with fail-closed admission;
- runtime fragment-combiner interpreter;
- fallback/specialized/synchronous routing policy;
- generation/ticket/epoch guards;
- bounded speculative compiler worker;
- independent required compiler worker;
- renderer-thread publication of completed specializations;
- conditional dynamic-UBO descriptor binding;
- control-only descriptor-set reuse path;
- route-selection fast path for unchanged specialized state.

Current development status: **Draft / HOLD**. The architecture exists, but exact-head full qualification and attribution of remaining cold-frame tails are still required before a performance claim or merge decision.

## See also

- [[Vulkan Performance|Vulkan-Performance]]
- [[Vulkan Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]]
- [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
