# Vulkan Shader Caching

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Cache / prepared artifact — not a shortcut
>
> **Why:** Known exact generated sources reuse validated process-local or persistent SPIR-V artifacts after key validation.
>
> **General/reference route:** Normal GLSL generation, glslang compilation, module creation, and pipeline construction.
>
> **Validity basis:** Exact source, stage, generator ABI, target environment, compiler policy, validation, and bounded lifetime.
>
> **Safety note:** Key completeness and rejection fallback are the primary proof; the cache is not classified as a bypass mechanism.
<!-- PERFORMANCE_CLASSIFICATION_END -->


## Status

| Field | State at reviewed `main` |
| --- | --- |
| Runtime shader/module/pipeline caches | **Implemented** |
| Persistent exact-source SPIR-V store | **Implemented**, merged PR #70 |
| Current user control | `Cache shaders` boolean |
| Planned control | #97: `Off / Process only / Persistent exact SPIR-V` |
| Apply boundary | Current persistent eligibility partly startup-latched; planned mode has live downgrades/restart upgrades |
| Reference route | Normal exact source generation and glslang compilation |
| Evidence counters | PR-specific cache counters exist; shared #94 artifact absent |
| Qualification | PR #70 incremental gate passed; residual cycle-baseline gap remains separate |
| Reviewed source | `322986f4c5502b3fa887a9605ac8cd88e9b2c579`, 2026-09-14 |

## Summary

“Shader cache” is not one cache. xemu's Vulkan renderer can reuse work at several layers:

1. the complete current shader/pipeline binding;
2. process-local shader module entries keyed by generated state;
3. exact generated GLSL/source identity;
4. a persistent, validated SPIR-V artifact keyed by stage/source/environment/policy;
5. Vulkan shader modules;
6. graphics pipelines and the driver's `VkPipelineCache`;
7. hybrid worker results from PR #71.

PR #70 adds cross-launch reuse for exact generated sources. On a persistent hit, xemu skips glslang but still materializes/validates the runtime module and may still create a graphics pipeline. A miss or rejected artifact always falls back to normal compilation.

Issue #97 plans to replace the ambiguous boolean with explicit modes. That policy is not present in the reviewed main.

## Why It May Help

PR #68 measured 463.419 ms of aggregate glslang work across 141 stage-module misses in a PGR2 diagnostic. Twenty different state keys generated source already seen in the same process, accounting for 68.200 ms of compiler work.

Persistent reuse targets:

```text
process-first request for an exact source compiled in an earlier run
    -> avoid glslang preprocessing, parsing, linking and SPIR-V generation
```

Process-local caches target repeated requests within one run. Pipeline caches target a later and potentially driver-heavy stage.

The benefit is largest in cold or newly reached scenes with known shader sources. It is negligible when the required module and pipeline are already live, when every source is genuinely new, or when pipeline creation dominates after glslang is removed.

## Observed in xemu

PR #70's qualification recorded 1,589 persisted artifacts served across warm retail cells, four newly reached shaders, and a warm XISO run with 71 hits and zero misses. PGR2 and Morrowind tail metrics improved incrementally against previous main in several cells. No candidate Vulkan metric regressed more than 2% against immediately previous main.

The cumulative cycle retained one Morrowind p99 gap versus the older fixed baseline. PR #70 recovered much of the previous-main deficit but did not establish that all shader-related tails were solved.

PR #68 also established a crucial distinction: state-key misses, generated-source misses, glslang calls, module creation, and pipeline misses are different events. A high “shader miss” count without the layer is not actionable.

## External Precedent

**Direct emulator analogue:** Dolphin's `ShaderCache` retains process and disk representations and creates host shaders/pipelines from serialized identities: [Dolphin `ShaderCache.cpp`](https://github.com/dolphin-emu/dolphin/blob/master/Source/Core/VideoCommon/ShaderCache.cpp).

**Direct Vulkan precedent:** Vulkan exposes `VkPipelineCache` as implementation-managed pipeline data that can be reused when creating pipelines: [Khronos `VkPipelineCache`](https://registry.khronos.org/vulkan/specs/latest/man/html/VkPipelineCache.html).

xemu's persistent SPIR-V store is not identical to a Vulkan pipeline cache. It owns exact generated source/SPIR-V records and validates its own ABI, target, compiler policy, structure, and checksum before asking Vulkan to create runtime objects.

## Emulation Boundary

```text
NV2A shader/program state
    ↓
xemu generated GLSL and uniform layout
    ↓
SPIR-V compilation or validated artifact reuse
    ↓
VkShaderModule + pipeline layout + VkPipeline
    ↓
required NV2A shader result
```

Disk artifacts, glslang, SPIR-V, modules, and pipelines are host implementation layers. Cache reuse is correct only if the full key preserves the guest semantics and host target that produced the artifact.

## Code and Ownership Map

| Location | Role | Owner |
| --- | --- | --- |
| `vk/shaders.c` | Module keys, generated source, process cache, persistent lookup/fallback, module creation | Renderer + compiler workers |
| `vk/spirv-prewarm.c/.h` | Persistent file parsing, validation, lookup, bounded retention, publication | Renderer startup/shutdown and controlled producers |
| `vk/draw.c` | Pipeline keys, Vulkan pipeline cache/LRU, hybrid specialization | Renderer + pipeline builder |
| GLSL generator files | Exact source and reflected layout semantics | Renderer/compiler input |
| `ui/xui/main-menu.cc` | Current `Cache shaders` boolean | UI |
| issue #97 / #93 | Planned typed mode and truthful effective state | Not implemented at reviewed main |

## Actual Current Flow

```mermaid
flowchart TD
    A[Shader module requested] --> B{Process module-key cache hit?}
    B -->|Yes| C[Reference existing ShaderModuleInfo]
    B -->|No| D[Generate exact GLSL and layout inputs]
    D --> E{Persistent session initialized, eligible and currently active?}
    E -->|No| H[Compile GLSL with glslang]
    E -->|Yes| F[Lookup stage + exact source + target/policy identity]
    F -->|Valid hit| G[Create runtime module from cached SPIR-V]
    F -->|Miss/rejection| H
    G --> I{Module/reflection construction valid?}
    I -->|No| J[Reject artifact and compile normally]
    I -->|Yes| K[Insert/reference process module entry]
    H --> L[Create SPIR-V and runtime module]
    J --> L
    L --> M{Artifact eligible for publication?}
    M -->|Yes| N[Queue bounded persistent record]
    M -->|No| K
    N --> K
    K --> O[Pipeline key lookup/create]
    C --> O
    O --> P[Draw]
```

Persistent file I/O is not performed on every module miss. The store is loaded at initialization and dirty records are published at a controlled quiescent boundary.

## Maintained Reference Flow

```mermaid
flowchart TD
    A[Process module miss] --> B[Generate exact GLSL]
    B --> C[Run glslang synchronously]
    C --> D[Validate SPIR-V and create VkShaderModule]
    D --> E[Reflect uniforms/layout]
    E --> F[Insert process module]
    F --> G[Lookup/create graphics pipeline]
    G --> H[Draw]
```

This compiler route remains mandatory for new, rejected, incompatible, corrupt, disabled, or unavailable persistent records.

Planned #97 `Process only` retains in-process reuse while preventing disk lookup/publication. Planned `Off` must not destroy mandatory live modules every draw; it disables optional cache admission/reuse according to the eventual implementation contract.

## Eligibility and Protected Invariants

| Invariant | Why required | Failure if weakened |
| --- | --- | --- |
| Exact generated source in key | Different state keys can generate same source; different source must never collide | Wrong shader semantics |
| Stage identity | Vertex/fragment/geometry SPIR-V is not interchangeable | Invalid module/pipeline |
| Cache generator ABI | Generator/layout changes invalidate old records | Stale artifact |
| Vulkan/SPIR-V target environment | Device/API targets differ | Invalid or suboptimal code |
| Effective compiler policy | Debug/optimization/options affect artifact | Incompatible record |
| Record structure/checksum/bounds | File is untrusted persistent input | Corruption, overflow, crash |
| Module/reflection validation | SPIR-V bytes alone are not enough | Bad descriptors/layout |
| Compile fallback always available | Cache is an optimization, not correctness dependency | Missing shader/render failure |
| Bounded retention/LRU | Store cannot grow without limit | Disk/RAM growth |
| Atomic/quiesced publication | Readers must never see partial file | Corrupt next launch |

## State, Lifetime, Invalidation, and Fallback

Current main latches `spirv_cache_session_eligible` during Vulkan initialization from the current boolean. Later activity also checks whether caching remains enabled. Therefore a live disable can stop future persistent use/publication, while enabling after an ineligible startup cannot retroactively load the store safely without renderer recreation.

Persistent records survive process lifetime; process module/pipeline entries do not. Driver pipeline-cache state is another independent layer.

Invalidators include generator ABI, exact source, stage, target environment, compiler policy, checksum/structure, incompatible descriptors/layout, and cache-file identity. Rejected hits are removed/rejected and the normal compiler path runs.

## Expected Profile Signature

### Cold, empty store

```text
persistent lookup misses
    + glslang calls
    + publications
```

### Warm, approved store

```text
same exact source requests
    + persistent hits
    + fewer glslang calls/time
    + module/pipeline materialization still present
```

### Already warm process

```text
process module/pipeline hits
    + persistent_lookup_attempts may be zero
```

A warm process result cannot prove the persistent layer mattered unless its counters were reached.

The next bottleneck after successful persistent hits may be GLSL generation, hashing, reflection, `VkShaderModule` creation, pipeline layout, or `vkCreateGraphicsPipelines`.

## Counters and Evidence

| Counter | Unit | Meaning |
| --- | ---: | --- |
| `vk.shader.requests` | requests | All materialization requests |
| `runtime_module_hits` | requests | Process module already exists |
| `generated_source_requests` | sources | Exact source produced |
| `persistent_lookup_attempts` | sources | Persistent layer queried |
| `persistent_hits` | sources | Valid artifact supplied |
| `persistent_misses` | sources | No matching record |
| `persistent_rejected_*` | records | Checksum/structure/ABI/target/policy/module rejection |
| `glslang_calls` | compiles | Compiler invoked |
| `glslang_cpu_ns` | ns | Compiler CPU/wall region as defined |
| `persistent_publications/bytes/evictions` | records/bytes | Store mutation |
| `pipeline_hits/misses/create_ns` | pipelines/ns | Downstream layer |

Definitions must state whether rejected records are also counted as misses. Cache directories, initial/final hashes, cold/warm state, and process identity belong in evidence.

## Risks and Known Bugs

- An incomplete key can silently reuse semantically different code.
- Corrupt or maliciously large records require strict bounds before allocation.
- Persistent hits can move the stall to module or pipeline construction rather than remove it.
- A live module hit can make persistent counters zero, producing a false “no effect” result.
- One run can warm the next; ordinary ABBA without isolated cache directories is contaminated.
- Driver pipeline cache behavior varies by GPU/driver and is separate from xemu's SPIR-V store.
- Debug and normal artifacts must not share identity.
- Publication during active producer mutation can lose or corrupt records.
- PR #70's favorable incremental result does not clear every cumulative cycle regression.

See [[PR #70|PR-0070-Vulkan-reuse-validated-SPIR-V-across-warm-runs]], PR #68, [[Vulkan Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]], and [[Pull Request Lessons|Pull-Request-Lessons]].

## Qualification

1. Exact key/ABI/target/compiler-policy tests.
2. File truncation, checksum, structure, oversized-record, duplicate, and eviction tests.
3. Artifact hit followed by module/reflection validation failure and compile fallback.
4. Cold empty-store, cold seeded-store, and warm process tests with isolated directories.
5. Publication atomicity, shutdown quiescence, and repeated lifecycle/leak tests.
6. Current boolean enable/disable behavior and startup eligibility.
7. Planned #97 migration: old `true -> persistent`, `false -> off`, new key wins.
8. Process-only mode proving no disk read/write but normal in-process reuse.
9. PGR2/Morrowind cold/warm cells with hits, compiles, pipeline creation, p95/p99/max.
10. Full Vulkan XISO hashes and zero new validation errors.
11. Cache size, RAM, startup I/O, and writeback cost.
12. Hybrid On/Off treated as an independent variable.

A default-policy decision must report each cache layer separately and prove the intended layer was reached.
