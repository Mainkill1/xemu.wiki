# Advanced Shortcut Planned Testing

> **Status: Planned testing — not an acceptance report.**  
> Baseline reviewed: [`e1a41d1ee67f03874e62f160fec1ed2784600f77`](https://github.com/Mainkill1/xemu/commit/e1a41d1ee67f03874e62f160fec1ed2784600f77)  
> Coordination issue: [#100 — Advanced shortcut controls and planned qualification matrix](https://github.com/Mainkill1/xemu/issues/100)

This page records the planned implementation and qualification work for host-side shortcuts that may be exposed through xemu's Advanced settings. It is a planning index. A row marked **Planned** has not yet passed the tests described here.

The purpose of these controls is to make one executable capable of running both an optimized route and a maintained reference route. That helps identify regressions without reverting commits, rebuilding unrelated branches, or weakening Xbox emulation rules.

## Safety boundary

A shortcut may control a host implementation choice:

```text
Xbox-visible state
    -> all required validation and coherency checks
    -> host policy gate
         optimized route
         or
         maintained reference route
    -> equivalent guest-visible result
```

A shortcut must not control whether Xbox-visible state is correct.

The following remain mandatory regardless of menu state:

- DMA A/B remap invalidation.
- Texture and palette source-address validation.
- Surface overlap and source-lifetime checks.
- GPU-authored surface readback before CPU vertex consumption.
- Full vertex bounds and dirty-page publication.
- Failed texture-bind retry state.
- Display lifetime, draw-time, frame-time, geometry, scale, interlace, PVIDEO, and pending-upload checks.
- Device capability and UUID checks before external-memory sharing.
- Original event-handle readiness and timer-failure fallback.
- Exact divisibility proof before a QPC integer multiply.
- Guest-visible report, query, synchronization, and ordering behavior.

`Enabled` means **allow the shortcut after all guards pass**. It never means **force the shortcut past the guards**.

## Work index

| Item | User-facing plan | Apply model | Testing status | Owner/reference |
|---|---|---|---|---|
| Advanced settings v2 | Requested/effective state, policy modes, capability reasons, restart state | Infrastructure | **Planned** | [#93](https://github.com/Mainkill1/xemu/issues/93) |
| Shortcut evidence contract | CLI overrides, counters, identity, ABBA validation, JSON evidence | Session/testing | **Planned** | [#94](https://github.com/Mainkill1/xemu/issues/94) |
| Clean Vulkan texture stages | `Auto / Disabled` | Live | **Planned** | [#95](https://github.com/Mainkill1/xemu/issues/95), original work [#79](https://github.com/Mainkill1/xemu/issues/79) / [PR #80](https://github.com/Mainkill1/xemu/pull/80) |
| Unchanged Vulkan scanout | `Auto / Disabled` | Live; invalidate reuse key on change | **Planned** | [#96](https://github.com/Mainkill1/xemu/issues/96), related [#90](https://github.com/Mainkill1/xemu/issues/90) |
| Shader cache | `Off / Process only / Persistent exact SPIR-V` | Downgrade live; persistent upgrade may require restart | **Planned** | [#97](https://github.com/Mainkill1/xemu/issues/97), original work [PR #70](https://github.com/Mainkill1/xemu/pull/70) |
| Host wait policy | `Auto / Low latency / Lower CPU use` | Live | **Planned** | [#98](https://github.com/Mainkill1/xemu/issues/98), [#19](https://github.com/Mainkill1/xemu/issues/19), [#20](https://github.com/Mainkill1/xemu/issues/20), [PR #25](https://github.com/Mainkill1/xemu/pull/25) |
| Host clock conversion | `Auto / Generic reference` | Restart; developer-only | **Planned** | [#99](https://github.com/Mainkill1/xemu/issues/99), original investigation [#19](https://github.com/Mainkill1/xemu/issues/19) |
| Vulkan adapter/presentation transport | Keep next to renderer selection; do not duplicate in generic Advanced list | Restart | Existing owner | [#72](https://github.com/Mainkill1/xemu/issues/72) |
| Vulkan ubershader | Experimental only; default Off | Restart | **HOLD** | [PR #71](https://github.com/Mainkill1/xemu/pull/71) |
| Descriptor capacity | Developer experiment only after wait relocation is understood | Restart | **HOLD** | [PR #83](https://github.com/Mainkill1/xemu/pull/83) |
| Surface/vertex freshness | Correctness requirement, not a user switch | N/A | **HOLD / correctness work** | [PR #85](https://github.com/Mainkill1/xemu/pull/85) |
| Fresh-page vertex direct writes | No menu control until stacked proof is complete | N/A | **HOLD** | [PR #87](https://github.com/Mainkill1/xemu/pull/87) |
| Bounded vertex versions | No menu control until lifetime and rollover proof is complete | N/A | **HOLD** | [PR #89](https://github.com/Mainkill1/xemu/pull/89) |

## Planned menu organization

```text
Machine
└── Settings
    └── Advanced
        ├── Host
        │   └── Host wait policy
        ├── Command processing
        │   └── Existing bulk packet control
        ├── Vulkan
        │   ├── Existing fence/color/vertex controls
        │   ├── Skip clean texture stages
        │   ├── Reuse unchanged scanout
        │   └── Existing transient-buffer control
        ├── Shader
        │   └── Shader cache mode
        ├── OpenGL
        │   └── Existing native S3TC control
        └── Developer diagnostics
            └── Host clock conversion
```

Vulkan adapter and presentation transport remain with renderer selection under [#72](https://github.com/Mainkill1/xemu/issues/72). They are renderer topology and compatibility choices, not generic performance checkboxes.

## Shared implementation contract

The Advanced framework must distinguish four values that the current boolean-only system combines:

```text
Requested
    What the saved configuration or CLI asked for.

Available
    Whether the active platform/backend/capabilities can provide it.

Effective
    What the running process is actually using.

Apply state
    Active now, unavailable, or restart required.
```

Example:

```text
Requested: Persistent exact SPIR-V
Available: Yes
Effective: Process only
Apply state: Restart required
Reason: Persistent artifact store was not loaded at renderer startup
```

The rendering and timing hot paths still need a compact, lock-free state:

```c
typedef uint64_t XemuTweakBits;
extern _Atomic XemuTweakBits xemu_tweaks_effective_bits;

static inline bool xemu_tweak_enabled(XemuTweak tweak)
{
    XemuTweakBits bits = atomic_load_explicit(
        &xemu_tweaks_effective_bits, memory_order_relaxed);
    return (bits & (UINT64_C(1) << tweak)) != 0;
}
```

The UI may use richer status data. A texture stage, draw, clock read, or wait must not parse strings, allocate status objects, lock a UI mutex, or write JSON.

## Shared test contract

Every optimized/reference comparison must use fixed work and must prove route reachability.

```text
same executable
    + same commit and build profile
    + same renderer/GPU/driver
    + same snapshot or XISO case
    + same guest-progress interval
    + requested mode became effective
    + target attempt counter is nonzero
    + reference route is reached in the reference run
    + correctness oracle matches
    -> comparison may be interpreted
```

Preferred run order:

```text
A -> B -> B -> A
```

and, where practical:

```text
B -> A -> A -> B
```

This counters warm-up, temperature, cache population, and test-order drift better than one baseline followed by one candidate.

### Required identity

Each evidence artifact should include:

- Commit SHA and executable SHA-256.
- Build type and compiler/toolchain profile.
- Platform, renderer, requested GPU, effective GPU, and driver.
- Workload/snapshot/XISO identity.
- Run-order group and position.
- Requested, available, effective, and restart state for every Advanced control.
- Fixed guest-progress start/end or another explicit work oracle.
- Schema version.

### Required performance fields

Use the applicable subset:

- Guest-frame p50, p95, p99, and maximum.
- Wall time for fixed guest work.
- Process CPU and relevant thread CPU.
- Host/device GPU work.
- RAM and VRAM when the shortcut may change retention.
- Local path time and total process/frame work.
- Attempts, eligible cases, optimized hits, forced-reference cases, and block/fallback reasons.

A local timer reduction is not an acceptance result when the work moved into another stage or whole-frame tails worsened.

### Required correctness fields

- Guest progression/completion.
- Focused output hash, image oracle, or state oracle.
- Vulkan/OpenGL validation output where applicable.
- No new retry, lifetime, resource, or teardown error.
- Seed/HDD/snapshot cleanup.
- Failure/fallback route behavior.

## Shortcut plan: clean Vulkan texture stages

Issue: [#95](https://github.com/Mainkill1/xemu/issues/95)

### Optimized route

```text
slow texture bind entered
    -> inspect one texture stage
    -> validate dirty state, existing binding, dummy state,
       possible VRAM dirtiness, surface source/overlap,
       palette state, and current DMA-derived addresses
    -> all checks prove the existing stage is reusable
    -> record eligible + optimized hit
    -> continue to the next stage
```

### Reference route

```text
same slow texture bind
    -> run the same guards
    -> stage would have been reusable
    -> setting is Disabled
    -> record forced-reference case
    -> execute the maintained create/bind route
```

### Planned counters

```text
vk.texture_bind.slow_bind_calls
vk.texture_bind.stage_checks
vk.texture_bind.clean_stage_eligible
vk.texture_bind.clean_stage_skips
vk.texture_bind.clean_stage_forced_reference
vk.texture_bind.blocked_dirty
vk.texture_bind.blocked_surface_source
vk.texture_bind.blocked_texture_overlap
vk.texture_bind.blocked_palette_overlap
vk.texture_bind.blocked_texture_address_change
vk.texture_bind.blocked_palette_address_change
vk.texture_bind.bind_failures
```

### Planned gates

- Existing texture-binding unit tests.
- DMA A/B remap oracle.
- Palette remap oracle.
- Surface-to-texture source oracle.
- Disabled-stage re-enable behavior.
- Failed active-bind retry.
- PGR2 snapshot and fresh start.
- Morrowind snapshot.
- Complete Vulkan XISO suite.
- Zero new Vulkan validation messages.

A run intended to test the shortcut is invalid when `clean_stage_eligible == 0`.

## Shortcut plan: unchanged Vulkan scanout

Issue: [#96](https://github.com/Mainkill1/xemu/issues/96)

### Optimized route

```text
display update requested
    -> reject ineligible execution mode
    -> reject PVIDEO, pending upload, and resource recreation
    -> compare retained-output key:
         surface lifetime
         draw time
         guest frame time
         scanout address
         line offset
         width and height
         scale
         interlace
    -> all match
    -> record reuse hit
    -> return completed retained output
```

### Reference route

```text
same guards and key comparison
    -> output is eligible for reuse
    -> setting is Disabled
    -> record forced-reference case
    -> run fresh conversion/submission
    -> save the newly completed output/key
```

Changing the setting live must invalidate the retained reuse key on the renderer thread. The first display update after either policy transition must be fresh.

### Planned gates

- Pure key-field and policy-gate unit tests.
- Static menu/repeated-frame workload.
- PVIDEO/video playback.
- Progressive/interlaced transitions.
- Resolution, line-offset, scale, and geometry changes.
- Same-address surface destruction/recreation.
- Pending surface upload and display-resource recreation.
- Renderer teardown.
- PGR2, Morrowind, and complete Vulkan XISO.

A run intended to test reuse is invalid when `reuse_eligible == 0`.

## Shortcut plan: shader cache modes

Issue: [#97](https://github.com/Mainkill1/xemu/issues/97)

### Planned layers

```text
Off
    -> no persistent artifact lookup/publication
    -> no optional process-cache admission
    -> normal compile path remains available
    -> already-required active renderer objects keep normal lifetimes

Process only
    -> in-memory exact-source/module/pipeline reuse
    -> no persistent disk read or write
    -> compile on process miss

Persistent exact SPIR-V
    -> in-process reuse
    -> validated exact-source persistent artifact lookup
    -> normal compile fallback on miss/rejection
    -> publish only an eligible validated artifact
```

The persistent key/validation rules from [PR #70](https://github.com/Mainkill1/xemu/pull/70) remain mandatory: source identity, shader stage, target environment, cache ABI, compiler policy, structure/checksum validation, and bounded retention.

### Planned migration

```text
old cache_shaders: true  -> persistent
old cache_shaders: false -> off
new process mode         -> explicit new opt-in
```

### Planned gates

- Config migration and round-trip tests.
- Off/Process/Persistent route unit tests.
- Invalid checksum/structure/ABI/target/compiler-policy records.
- Empty and read-only cache directories.
- Normal compilation after every persistent rejection.
- Live downgrade and restart-required persistent upgrade.
- PGR2 and Morrowind cold/warm campaigns.
- Full Vulkan XISO cold/warm campaign.
- Renderer teardown and publication behavior.

## Shortcut plan: host wait policy

Issue: [#98](https://github.com/Mainkill1/xemu/issues/98)

### Lower-CPU route

```text
original event handles + timeout
    -> reject re-entry
    -> check unsupported/backoff state
    -> initialize one thread-local persistent high-resolution timer
    -> append timer to a copy of the original GPollFD list
    -> arm rounded-up relative deadline
    -> wait on timer and original handles together
    -> cancel/drain timer state
    -> expose only original-handle readiness or timeout
```

### Failure route

```text
create / arm / cancel / re-entry failure
    -> record reason
    -> retain unsupported or retry-backoff state
    -> close a timer whose reuse safety is unknown
    -> execute compatibility wait with original handles
```

A timer failure may reduce optimization coverage. It may not lose an event, become a timer-only sleep, return early, or hang.

### Planned gates

- Zero and sub-millisecond timeouts.
- One and multiple event handles.
- Signal on a non-first handle.
- Timer-only timeout.
- Live policy transitions.
- Injected create, arm, cancel, unsupported-host, transient, and re-entry failures.
- Thread-exit cleanup.
- OpenGL and Vulkan XISO/PGR2/Morrowind campaigns.
- Host CPU and p95/p99/max latency reported together.

The default-policy decision is deferred until current-main evidence exists. Lower CPU percentage by itself does not decide the default.

## Diagnostic plan: host clock conversion

Issue: [#99](https://github.com/Mainkill1/xemu/issues/99)

### Auto route

```text
QPC frequency
    -> one second divides frequency exactly
         ticks * exact nanoseconds-per-tick
    -> otherwise
         muldiv64 generic reference
```

### Generic reference route

```text
QPC frequency
    -> ignore an available exact scale for route selection
    -> use muldiv64
```

There will be no `Force exact` option. A non-divisible frequency must use the generic route because integer scale truncation would change time.

The policy is restart-latched so the hot inline `get_clock()` does not gain a lock, configuration lookup, or second atomic branch.

### Planned gates

- Synthetic exact, non-divisible, zero, and boundary frequencies.
- Exact-versus-generic equality over fixed and pseudorandom tick values for exact-capable frequencies.
- Monotonic sequences.
- Profile proof that Auto removes generic division on an exact-capable host.
- Profile proof that Generic reference reaches `muldiv64()`.
- PGR2, Morrowind, and GL/Vulkan fixed-work XISO.
- No guest timer or timeout behavior difference.

## Existing renderer/presentation ownership

Issue [#72](https://github.com/Mainkill1/xemu/issues/72) remains the owner for Vulkan adapter and presentation transport work.

The safe conceptual choices are:

```text
Auto
    -> shared external memory only when device identity and required
       Vulkan/OpenGL extensions support it
    -> otherwise host-copy presentation

Shared external memory requested
    -> still enforce UUID/driver/capability/import checks
    -> report unavailable rather than attempting an unsafe import

Host copy
    -> explicit compatibility/reference transport
```

This work belongs beside renderer/GPU selection. It should still export requested and effective transport through the shared evidence contract once #93 and #94 exist.

## Held experiments

### Hybrid ubershader — PR #71

Remain experimental and default Off until current exact-head retail/XISO testing, cache saturation, background worker lifetime, renderer teardown, and cold-tail attribution are complete. Unsupported state must always return to synchronous specialized compilation.

### Descriptor capacity — PR #83

A larger pool removed one capacity submission reason but did not prove that synchronization disappeared; wait time moved into another submission category. Do not present a larger number as inherently faster. Any future developer control needs peak-use, submission-reason, fence-wait, and memory counters.

### Surface/vertex stack — PRs #85, #87, #89

PR #85 addresses stale GPU-authored surface data consumed as vertices. That is correctness work and must become mandatory once accepted, not optional. PRs #87 and #89 remain stacked performance experiments until rollover, lifetime, recovery, forced-finish, teardown, representative-title tails, and complete qualification pass.

## Evidence storage plan

Each implementation PR should receive its own subfolder under the repository evidence hierarchy, following the established per-PR/per-test model.

Suggested layout:

```text
evidence/advanced-shortcuts/
├── issue-95-vk-clean-texture-stages/
│   ├── README.md
│   ├── run-manifest.json
│   ├── raw/
│   ├── summaries/
│   └── oracles/
├── issue-96-vk-scanout-reuse/
├── issue-97-shader-cache-mode/
├── issue-98-host-wait-policy/
└── issue-99-host-clock-reference/
```

Each `README.md` should state:

```text
Status: Planned / Testing / Qualified / HOLD / Rejected
Exact source commit:
Executable SHA-256:
Reference mode:
Candidate mode:
Work oracle:
Path-reachability result:
Correctness result:
Performance result:
Decision:
Known limitations:
```

Raw data stays available even when the summary result is unfavorable.

## Status definitions

| Status | Meaning |
|---|---|
| Planned | Issue and test design exist; implementation/evidence is not complete. |
| Testing | At least one route is implemented and evidence collection is active. |
| Qualified | Focused correctness, route reachability, representative workloads, and required full suites passed. |
| HOLD | Interesting work exists, but a correctness, lifetime, performance-tail, attribution, or qualification gate remains unresolved. |
| Rejected | Evidence shows the control/optimization should not proceed in its proposed form. |
| Existing owner | Work is valid but already belongs to another issue/PR and was not duplicated. |

## Update rule

When a feature advances, update both its issue and this page:

```text
Planned
    -> implementation PR opened
    -> Testing
    -> focused and representative evidence
    -> complete required suite
    -> Qualified / HOLD / Rejected
```

Do not mark a feature Qualified merely because its unit tests pass or a local counter decreases. Qualification requires guest-visible correctness plus end-to-end fixed-work evidence.