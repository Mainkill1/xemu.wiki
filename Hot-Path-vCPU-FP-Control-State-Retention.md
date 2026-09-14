# Floating-Point Control-State Retention

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** State-setup shortcut  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-validated exact-shortcut candidate; not implemented or benchmarked.
>
> **Mechanism class:** Guarded trust of already-prepared host floating-point control state.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Primary files:** `target/i386/tcg/translate.c`, `tcg/i386/tcg-target.c.inc`, `target/i386/ops_fpu.h`.

## Summary

The hard-x87 translator tracks whether it has already prepared the host floating-point control environment through `DisasContext::flcr_set`.

`gen_flcr()` is explicitly marked:

```c
/* TODO: Oversynchronized */
```

When control state is not considered valid, it:

1. loads the guest x87 control word;
2. extracts guest rounding bits;
3. constructs an MXCSR value;
4. stores that value to scratch memory;
5. emits `LDMXCSR`.

`gen_flush_fp()` always clears `flcr_set`, coupling two different questions:

```text
Must cached guest x87 values be materialized?

Must the translator forget that host FP control remains suitable?
```

The proposed shortcut keeps those decisions separate and bypasses redundant control-state reloads at audited boundaries.

## Source-confirmed current route

`gen_flush_fp()` currently performs:

```text
flush cached x87 values
reset fpstt_delta
set flcr_set = false
```

The backend emits `INDEX_op_flcr` as:

```asm
store generated MXCSR value to scratch
ldmxcsr [scratch]
```

Therefore a helper or boundary that triggers `gen_flush_fp()` may cause a later x87 operation to rebuild/reload control state even if nothing actually changed it.

```mermaid
flowchart TD
    A[Hard-x87 operation] --> B[gen_flcr]
    B --> C{flcr_set?}
    C -->|No| D[Load guest fpuc and build MXCSR]
    D --> E[Scratch store + LDMXCSR]
    E --> F[flcr_set = true]
    C -->|Yes| G[Reuse current host control]
    F --> H[Execute native FP operation]
    G --> H
    H --> I[Helper or generic flush boundary]
    I --> J[gen_flush_fp clears flcr_set]
    J --> A
```

## Proposed shortcut

Introduce an explicit control-state validity contract independent of cached-value materialization:

```mermaid
flowchart TD
    A[Boundary or helper requested] --> B{Must x87 values be materialized?}
    B -->|Yes| C[Flush values]
    B -->|No| D[Retain values]
    C --> E{Can boundary alter required host FP control?}
    D --> E
    E -->|Yes or unknown| F[Invalidate control-state knowledge]
    E -->|No, audited| G[Retain active FP-control generation]
    F --> H[Next FP operation reloads control]
    G --> I[Next FP operation bypasses LDMXCSR]
```

An implementation can track a small generation or enum rather than only a boolean:

```c
/* Illustrative translator state. */
struct FPControlKnowledge {
    bool valid;
    uint32_t guest_control_generation;
    uint32_t active_policy;
};
```

A hit is valid only when the active host control policy still corresponds to the current guest control generation and no intervening operation may have changed it.

## Why it may help

The local cost includes:

- loading guest `fpuc` from CPU state;
- bit extraction and shifts;
- constructing the MXCSR value;
- a store to scratch memory;
- `LDMXCSR` serialization/control-state cost;
- possible surrounding register pressure.

The useful opportunity is:

```text
executed FP-control loads
that follow boundaries which did not change control state
```

Count **executed** `LDMXCSR` operations in hot translated blocks. Counting `gen_flcr()` calls during translation alone does not establish runtime cost.

## Exactness and ownership

The candidate is equivalent only if it preserves all required boundaries:

- guest x87 control-word writes;
- guest MXCSR writes where relevant to the hard-FPU route;
- helper calls that may execute floating-point code or change host control;
- exceptions and exits into C code;
- transitions between translated code and the main loop;
- signal/exception handling;
- snapshot save/restore and CPU reset;
- changes between hard- and soft-FPU policies;
- mixed x87 and SSE execution;
- host code requiring its own floating-point environment.

A pure integer helper is a plausible retained-control boundary, but only after its implementation and ABI behavior are audited. Unknown helpers invalidate.

## Relationship to helper-aware x87 cache retention

| Question | x87 cache retention | FP control retention |
| --- | --- | --- |
| Values | Can live x87 values remain in TCG temporaries? | N/A |
| Canonical guest state | May skip `st80f`/`ld80f` around helper | May still materialize values if required |
| Host control | May or may not remain valid | Central concern |
| Main avoided work | Value conversion/storage/reload | Guest control decode + scratch store + `LDMXCSR` |

Test four configurations where possible:

```text
reference values + reference control
retained values + reference control
reference values + retained control
retained values + retained control
```

This prevents double-counting savings.

## Code and ownership map

| File/area | Role |
| --- | --- |
| `target/i386/tcg/translate.c::gen_flcr()` | Builds/loads host control state and sets `flcr_set` |
| `target/i386/tcg/translate.c::gen_flush_fp()` | Currently invalidates control knowledge unconditionally |
| `target/i386/ops_fpu.h::get_stn()/get_ft0()` | Requests control setup before using cached hard-FPU values |
| `tcg/i386/tcg-target.c.inc::INDEX_op_flcr` | Scratch store and `LDMXCSR` emission |
| guest `fpuc` / MXCSR state | Architectural source of numerical policy |
| C-to-JIT boundary | Host-environment ownership and restoration |

## Evidence counters

| Counter | Unit | Meaning |
| --- | ---: | --- |
| `fp_control_requests` | requests | FP operations asking for prepared control |
| `fp_control_loads_emitted` | operations | Generated `LDMXCSR` paths |
| `fp_control_loads_executed` | operations | Dynamic cost |
| `fp_control_reuse_hits` | requests | Candidate bypass used |
| `fp_control_invalidations` | events | Control knowledge discarded |
| `fp_control_invalidation_reason_*` | events | Guest write, helper, exit, restore, policy, unknown |
| `redundant_loads_avoided` | operations | Local shortcut benefit |
| `fp_result_or_status_mismatches` | cases | Differential failures |

## Required negative controls

1. Change guest x87 rounding mode between operations.
2. Write guest control state through every supported instruction/path.
3. Insert an audited integer helper; control knowledge should remain valid.
4. Insert a helper that uses or changes floating-point state; it must invalidate.
5. Raise a guest exception and exit translated code.
6. Switch between x87 and SSE operations with differing requirements.
7. Save and restore a snapshot while control knowledge is valid.
8. Re-enter translated code after surrounding host C code intentionally changes MXCSR.
9. Deliberately omit one invalidation in a test build; the oracle must fail.

## Host-environment test

The harness must verify both sides of the boundary:

```text
Before entering JIT:
record host MXCSR/control

Inside translated execution:
apply required guest policy
run candidate sequence

After leaving JIT:
host environment matches its required restored value
guest results/status match reference
```

Improving guest execution while contaminating surrounding host code is not acceptable.

## Expected profile signature

```text
hot hard-x87 blocks execute
control reuse hits are nonzero
executed LDMXCSR operations fall
st80f/ld80f may remain unchanged in the isolated control experiment
x87 results, status, exceptions and host environment remain equal
vCPU time per fixed guest work improves or remains neutral
```

## Failure modes

- Assuming value flush and control invalidation are the same event.
- Retaining control knowledge across arbitrary helpers.
- Ignoring host C code's required environment.
- Failing to invalidate after guest control writes or restore/reset.
- Counting emitted operations without dynamic execution weighting.
- Combining with helper-aware cache retention before isolated measurement.
- Introducing a fixed rounding policy without labeling it an approximation.
- Measuring only average FPS instead of vCPU time and frame tails.

## Qualification plan

1. Instrument executed control loads and invalidation reasons.
2. Identify hot blocks with repeated `LDMXCSR` after unchanged control state.
3. Introduce explicit control-validity state separate from value cache state.
4. Admit only one audited pure-helper boundary initially.
5. Build exact rounding/status/exception and host-environment differential tests.
6. Inspect optimized Release disassembly and dynamic block execution counts.
7. Test the candidate alone, then alongside x87 cache retention.
8. Run CPU-heavy, PGR2, Morrowind, and applicable XISO coverage.
9. Preserve conservative invalidation for every unknown boundary.

## Related pages

- [[vCPU Shortcut Candidates|vCPU-Shortcut-Candidates]]
- [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]]
- [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]]
- [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
- [[Debugging Lag & Hot-Path Analysis|Debugging-Lag-and-Hot-Path-Analysis]]
