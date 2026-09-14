# Using Hot-Path Shortcuts

> **Purpose:** Use Advanced hot-path controls as controlled A/B diagnostic tools without bypassing emulator correctness.
>
> **Status:** This page documents the planned shared usage contract from issues #93–#100. A shortcut is usable only after its implementation has landed in the build being tested. Always trust the build's **Effective** state and route evidence over this page's planned menu layout.

Hot-path shortcuts exist to answer a narrow engineering question with one executable:

> Does the problem or performance characteristic change when this already-guarded optimization is allowed versus when the maintained reference route is forced?

They are **not** a global fast mode, a replacement for profiling, or permission to bypass Xbox-visible correctness checks.

Related pages:

- [[Advanced Shortcut Planned Testing|Advanced-Shortcut-Planned-Testing]] — implementation plans, protected invariants, and qualification design.
- [[Debugging Lag & Hot Paths|Debugging-Lag-and-Hot-Path-Analysis]] — how to find the hot path before choosing a shortcut.
- [[Debugging Tools & Commands|Debugging-Tools-and-Commands]] — WPR/WPA, `xperf`, DWARF, `addr2line`, counters, hashes, and analysis commands.
- [[Pull Request Lessons|Pull-Request-Lessons]] — previous experiments and durable lessons that may already answer the question.

---

## The rule that makes shortcuts safe

Every accepted shortcut follows this conceptual shape:

```c
bool eligible = all_existing_correctness_guards_pass(...);

if (eligible) {
    stats->eligible++;

    if (xemu_tweak_enabled(SHORTCUT_ID)) {
        stats->optimized_path++;
        return optimized_result(...);
    }

    stats->forced_reference_path++;
}

return maintained_reference_result(...);
```

The menu or CLI setting controls only the **last policy gate**.

It must not control the checks that decide whether the optimized route is safe.

```mermaid
flowchart LR
    A[Input/state] --> B[Mandatory correctness and capability guards]
    B -->|ineligible| R[Maintained reference path]
    B -->|eligible| P[Shortcut policy gate]
    P -->|allowed| O[Optimized path]
    P -->|disabled| R
    O --> Z[Equivalent guest-visible result]
    R --> Z
```

### Never interpret `Enabled` as `Force`

For these controls, **Enabled/Auto means:**

> Permit the shortcut when every normal eligibility guard passes.

It never means:

> Force the shortcut even if dirty state, overlap, lifetime, bounds, DMA, synchronization, backend capability, timer readiness, or another invariant rejects it.

There is intentionally no global `Force optimized path` control.

---

## Quick procedure

For a useful shortcut experiment:

1. **Start from a real symptom.** Find the suspected hot path first.
2. **Choose exactly one shortcut.** Do not change multiple routes in the same experiment.
3. **Use the same Release executable** for both modes.
4. Prefer a **non-persistent CLI override** instead of rewriting saved configuration.
5. Confirm **Requested**, **Effective**, **Availability**, and **Restart pending** before reading performance numbers.
6. Confirm the target route was **reached** with counters.
7. Run a fixed workload in **ABBA or BAAB** order.
8. Reject the comparison if correctness differs.
9. Report both **local avoided work** and **whole-workload performance**.
10. Keep p95/p99/max tails, CPU/GPU/resource results, and route counters together.

A benchmark with `0` route attempts is not evidence that the shortcut has no effect. It is evidence that the workload did not test the shortcut.

---

# 1. Understand the runtime state

The typed settings framework in #93 separates what the user asks for from what the process actually runs.

| Field | Meaning | Why it matters |
| --- | --- | --- |
| **Requested** | Saved setting or CLI override | Intent only; does not prove the route changed |
| **Effective** | Policy actually active in this process | The value that matters for A/B classification |
| **Availability** | Backend/platform/capability permits the setting | An unsupported request must resolve safely |
| **Apply state** | Active now or restart required | Prevents benchmarking a value that has not taken effect |
| **Reason** | Why effective differs from requested | Explains backend, capability, Auto, or latch decisions |

A truthful status can look like:

```text
Requested: Auto
Effective: Enabled
Availability: Available on Vulkan
Apply state: Active now
Reason: Recommended policy selected
```

or:

```text
Requested: Enabled
Effective: Disabled
Availability: Unsupported
Apply state: Active now
Reason: Active renderer is OpenGL
```

or:

```text
Requested: Persistent exact SPIR-V
Effective: Process only
Availability: Available
Apply state: Restart required
Reason: Persistent-session eligibility was latched at renderer creation
```

### First validity check

Before interpreting any result, ask:

```text
Did requested mode become the intended effective mode?
```

If the answer is no, fix that first.

---

# 2. Know which shortcut answers which question

These are the planned controls from issues #95–#99.

| Issue | Control | Modes | Default | Scope | Apply | Maintained reference route |
| ---: | --- | --- | --- | --- | --- | --- |
| #95 | **Skip clean texture stages** | `Auto / Disabled` | Auto | Vulkan | Live | Normal texture creation/binding path |
| #96 | **Reuse unchanged scanout** | `Auto / Disabled` | Auto | Vulkan | Live; policy change invalidates reuse key | Fresh display conversion/submission |
| #97 | **Shader cache mode** | `Off / Process only / Persistent exact SPIR-V` | Persistent | Vulkan persistence | Downgrade mostly live; enabling persistence may require restart | Normal compilation / non-persistent process behavior |
| #98 | **Host wait policy** | `Auto / Low latency / Lower CPU use` | Auto | Windows optimized route | Live | Compatibility polling/wait route |
| #99 | **Host clock conversion** | `Auto / Generic reference` | Auto | Windows developer diagnostic | Restart required | Generic `muldiv64()` conversion |

## #95 — Skip clean Vulkan texture stages

Use this when the suspected problem is in `pgraph_vk_bind_textures()` or texture-binding CPU work.

### What Auto is allowed to skip

A stage may take the shortcut only after the existing texture-binding checks establish that the old binding is safe to reuse. Those checks include dirty state, missing/dummy binding, possibly-dirty state, surface source, VRAM/palette dirtiness, surface overlap, and physical address revalidation.

```text
slow texture bind
    -> evaluate existing stage guards
    -> stage proven reusable
         Auto     -> skip rebuilding this stage
         Disabled -> deliberately run maintained bind path
```

### Main evidence counters

At minimum, look for:

```text
vk.texture_bind.stage_checks
vk.texture_bind.clean_stage_eligible
vk.texture_bind.clean_stage_skips
vk.texture_bind.clean_stage_forced_reference
```

For a fixed-policy run:

```text
clean_stage_eligible
    = clean_stage_skips
    + clean_stage_forced_reference
```

### Reject the test when

- `clean_stage_eligible == 0` in every run;
- Disabled does not enter the maintained reference route;
- Auto skips a stage that fails an existing guard;
- output/oracle/validation differs.

The Disabled route is expected to do more host work. It exists to isolate the shortcut, not because it is expected to be faster.

---

## #96 — Reuse unchanged Vulkan scanout

Use this when the suspected problem is display conversion, scanout/presentation preparation, or stale/repeated display output.

The retained output is not identified by framebuffer address alone. Reuse depends on the complete existing key and eligibility state, including surface lifetime, draw/change time, guest frame/change time, address, line offset, dimensions, scale, interlace state, PVIDEO state, pending uploads, resource recreation, and execution mode.

```text
display update
    -> evaluate mandatory reuse guards
    -> compare full retained-output key
    -> key and guards match
         Auto     -> return completed retained output
         Disabled -> fresh conversion/submission
```

### Live-policy boundary

Changing `Auto <-> Disabled` must invalidate the retained reuse key so an image created on one side of the A/B boundary cannot silently cross into the other side.

### Main evidence counters

```text
vk.scanout.update_calls
vk.scanout.reuse_key_checks
vk.scanout.reuse_eligible
vk.scanout.reuse_hits
vk.scanout.reuse_forced_reference
vk.scanout.fresh_conversions
vk.scanout.reuse_invalidations
```

For a fixed-policy run:

```text
reuse_eligible
    = reuse_hits
    + reuse_forced_reference
```

### Common bad conclusion

```text
same scanout address
    !=
unchanged image
```

Do not use this shortcut to bypass the full reuse key or resource/lifetime invalidation.

---

## #97 — Shader cache mode

Use this when investigating shader compilation, persistent artifact behavior, cold-start shader stalls, or whether a problem is specific to cross-launch SPIR-V reuse.

The three modes answer different questions.

### Off

```text
shader request
    -> no persistent artifact lookup/publication
    -> optional cache reuse disabled according to the implementation contract
    -> compile when no renderer-required live object can satisfy the request
```

`Off` does **not** mean destroying and recreating every mandatory shader module or pipeline on every draw.

### Process only

```text
shader request
    -> normal in-process exact-source/module/pipeline reuse
    -> no disk artifact read
    -> no disk artifact write
    -> compile on process-local miss
```

This is the useful middle mode for measuring cold compiler work without cross-launch artifacts.

### Persistent exact SPIR-V

```text
shader request
    -> process cache
    -> validated persistent exact-SPIR-V lookup
    -> hit: materialize/use runtime object
    -> miss/rejection: normal compiler
    -> publish eligible validated artifact
```

A persistent miss must remain a compile fallback, not a rendering failure.

### Restart behavior

A live change to a **less permissive** mode can stop future persistent activity. Moving from `Off` or `Process only` to `Persistent exact SPIR-V` may require a renderer restart because persistent-session loading/eligibility is established at startup.

If the UI says:

```text
Requested: Persistent
Effective: Process only
Restart required: Yes
```

then you are testing **Process only**, not Persistent.

### Main evidence counters

```text
vk.shader.requests
vk.shader.runtime_object_hits
vk.shader.process_source_hits
vk.shader.process_source_misses
vk.shader.persistent_lookup_attempts
vk.shader.persistent_hits
vk.shader.persistent_misses
vk.shader.persistent_rejected_*
vk.shader.compiles
vk.shader.compile_cpu_ns
vk.shader.persistent_publications
```

Read these by layer. A pipeline/module hit is not the same event as a source hit, persistent SPIR-V hit, or compiler invocation.

---

## #98 — Host wait policy

Use this when the suspected problem is host CPU consumption while waiting, wake latency, timer/poll behavior, or frame-time tails that correlate with `qemu_poll_ns()`.

### Auto

Preserves the repository's recommended platform policy. On Windows, current planning keeps existing behavior while qualification is pending. On other platforms, effective state should describe the native platform route rather than claiming that a Windows timer is active.

### Low latency

Uses the normal compatibility polling/wait route. This is the maintained reference path for Windows same-binary A/B testing.

### Lower CPU use

Permits the existing persistent high-resolution Windows waitable-timer route for eligible timed waits.

It still waits on the original event handles. Timer create/arm/cancel/re-entry/capability failures must fall back to the compatibility route.

```text
qemu_poll_ns()
    -> read policy once
    -> Low latency
         compatibility route
    -> Lower CPU use
         try high-resolution timer + original event handles
         any unsafe/unsupported/failure condition
             -> compatibility route
```

### Main evidence counters

The exact names may evolve with #94, but the useful classes are:

```text
calls
zero_timeout_calls
compatibility_calls
high_resolution_attempts
high_resolution_waits
immediate_ready
event_wakes
timer_timeouts
create/arm/cancel failures
fallbacks
```

### Do not confuse policy goals

```text
Lower CPU use
    !=
necessarily lower latency
```

and:

```text
fewer active CPU cycles in the wait helper
    !=
end-to-end speedup
```

Report host CPU, guest progress, and p95/p99/max together.

---

## #99 — Host clock conversion diagnostic

This is a **developer diagnostic**, not a normal performance recommendation.

Use it only when a profile or regression hypothesis points at the Windows QPC conversion route.

### Auto

At startup:

```text
QPC frequency
    -> exactly divides 1,000,000,000?
         yes -> exact integer multiply
         no  -> generic muldiv64 reference
```

### Generic reference

Always select the maintained generic `muldiv64()` conversion route.

There is deliberately no `Force exact` mode. Exact multiplication is valid only when divisibility proves that it is lossless.

### Restart is mandatory

`get_clock()` is an extremely hot inline path. The setting is startup-latched specifically to avoid adding a general config/atomic lookup on every clock read.

A live UI change means:

```text
saved Requested changes
    -> Effective remains current startup route
    -> Restart pending = Yes
    -> next process start applies requested route
```

Do not benchmark the newly requested route until restart pending is false.

---

# 3. Prefer CLI overrides for experiments

Issue #94 defines non-persistent command-line overrides so benchmark automation does not rewrite a developer's saved configuration.

Planned form:

```text
xemu.exe \
  -xemu-tweak vk_skip_clean_texture_stages=disabled \
  -xemu-tweak vk_reuse_unchanged_scanout=auto \
  -xemu-shortcut-evidence C:\evidence\run-a.json
```

The required lifecycle is:

```text
saved configuration
    -> apply CLI overrides in memory
    -> resolve effective state
    -> run workload
    -> export effective profile + counters
    -> exit
    -> saved configuration remains unchanged
```

Unknown keys or values must fail loudly. A silently ignored override invalidates the comparison.

### Example A/B pair

For texture-stage skipping:

```text
A = Disabled
B = Auto
```

Example command shape:

```powershell
.\xemu.exe `
  -xemu-tweak vk_skip_clean_texture_stages=disabled `
  -xemu-shortcut-evidence C:\evidence\pgr2-A1.json
```

```powershell
.\xemu.exe `
  -xemu-tweak vk_skip_clean_texture_stages=auto `
  -xemu-shortcut-evidence C:\evidence\pgr2-B1.json
```

Use the exact syntax implemented by #94 in the tested build; this page documents the issue contract, not a claim that every current binary already accepts these options.

---

# 4. Run ABBA or BAAB, not one A and one B

One baseline and one candidate observation can be dominated by warm-up, shader state, OS scheduling, temperature, driver state, or unrelated run order.

Use at least an order-balanced set:

```text
A1 -> B1 -> B2 -> A2
```

and preferably a reverse-order campaign as well:

```text
B3 -> A3 -> A4 -> B4
```

where A and B differ in **one effective shortcut policy**.

```mermaid
flowchart LR
    A1[A1 reference] --> B1[B1 shortcut]
    B1 --> B2[B2 shortcut]
    B2 --> A2[A2 reference]
    A2 --> V[Validate identities, effective states, reachability and correctness]
    V --> S[Only then compute performance statistics]
```

### Keep these fixed

- executable hash;
- commit/source identity;
- Release build type;
- renderer;
- selected GPU/driver where relevant;
- guest workload and seed/snapshot;
- fixed guest-progress window;
- input sequence;
- resolution/display configuration;
- unrelated Advanced settings.

If one of these changes unexpectedly, treat the run set as a new experiment.

---

# 5. Read the evidence file before the performance numbers

The planned #94 artifact is machine-readable and should contain enough information to reject a bad comparison automatically.

Conceptual shape:

```json
{
  "schema": "xemu-shortcut-evidence/v1",
  "commit": "<40-character commit>",
  "executable_sha256": "<sha256>",
  "build_type": "release",
  "renderer": "vulkan",
  "test": {
    "workload": "pgr2-snapshot-city",
    "order_group": "ABBA-01",
    "position": 1,
    "guest_progress_start": 1200,
    "guest_progress_end": 4800
  },
  "settings": {
    "vk_skip_clean_texture_stages": {
      "requested": "auto",
      "effective": "enabled",
      "available": true,
      "restart_pending": false,
      "reason": "recommended Vulkan policy"
    }
  },
  "counters": {
    "vk.texture_bind.clean_stage_eligible": 1029006,
    "vk.texture_bind.clean_stage_skips": 742184,
    "vk.texture_bind.clean_stage_forced_reference": 286822
  },
  "metrics": {
    "guest_frame_p50_ms": 16.7,
    "guest_frame_p95_ms": 22.4,
    "guest_frame_p99_ms": 31.2
  }
}
```

### Read in this order

1. **Identity** — same commit and executable?
2. **Workload** — same renderer, GPU context, test, and fixed progress?
3. **Setting** — requested value correct?
4. **Effective state** — did it actually become active?
5. **Restart state** — no pending restart?
6. **Reachability** — did the target code path execute?
7. **Reference route** — did A really exercise the maintained route?
8. **Correctness** — same oracle/output/validation result?
9. **Only then:** performance and resources.

---

# 6. Reachability is mandatory

A hot-path shortcut can produce a completely valid-looking benchmark while never executing.

Examples:

```text
Vulkan-only shortcut + OpenGL run
    -> requested value recorded
    -> effective disabled/unavailable
    -> zero meaningful shortcut attempts
```

```text
Scanout reuse test + scene changes every update
    -> update path reached
    -> reuse_eligible = 0
    -> test says nothing about reuse benefit
```

```text
Persistent shader mode + entirely warm runtime objects
    -> shader requests occur
    -> persistent_lookup_attempts = 0
    -> test says nothing about persistent artifact lookup
```

A useful run must prove the exact route relevant to the hypothesis was reached.

### Minimum route questions

```text
How many attempts occurred?
How many were eligible?
How many took the optimized path?
How many were forced through the reference path?
Why were the remaining attempts blocked?
```

These are more useful than a single `shortcut enabled = true` field.

---

# 7. Reject invalid comparisons before calculating percentages

Do not massage an invalid run into a result.

| Condition | Action |
| --- | --- |
| Executable hashes differ unexpectedly | Reject |
| Commit/build type differs | Reject unless intentionally testing builds rather than a shortcut |
| Renderer/workload differs | Reject |
| Requested mode never became effective | Reject |
| `restart_pending = true` | Reject for the newly requested mode |
| Optimized run records zero relevant attempts | Reject for shortcut performance |
| Reference run never reaches maintained route | Reject |
| Guest progress/window differs outside the defined tolerance | Reject |
| Correctness oracle differs | Stop performance interpretation; investigate regression |
| Required validation output missing | Reject |
| Evidence file missing after explicitly requesting it | Reject |

A validator should perform these checks before statistics are produced.

---

# 8. Correctness comes before speed

The shortcut is accepted only if both paths remain guest-equivalent for the intended scope.

Depending on the feature, qualification can include:

- focused unit/pure-helper tests;
- fault/rejection-path tests;
- framebuffer/work/result hashes;
- approved image comparisons;
- Vulkan validation output;
- PGR2 snapshot and fresh-start checks;
- Morrowind snapshot checks;
- full applicable XISO suite;
- DMA/palette/surface remap oracles;
- teardown/restart/lifetime checks;
- interrupt/timer fault behavior;
- resource cleanup.

A shortcut that makes a frame faster by showing stale data failed.

A wait policy that uses less CPU but fails to wake on the original event handle failed.

A clock shortcut that is faster but changes represented time failed.

---

# 9. Report local work and whole-workload results separately

Hot-path shortcuts are especially vulnerable to misleading local metrics.

Example:

```text
shortcut helper CPU
    -80%
```

can coexist with:

```text
guest frame p95
    unchanged
```

because the removed work may be tiny, hidden behind another dependency, moved elsewhere, or outside the limiting path.

Always report both layers.

### Local route evidence

Examples:

- skipped texture stages;
- avoided scanout conversions;
- persistent shader hits;
- compiler invocations avoided;
- high-resolution waits versus compatibility waits;
- clock conversion route.

### End-to-end evidence

At minimum where applicable:

```text
guest progress / fixed work
frame p50
frame p95
frame p99
max / worst tails
wall duration
host CPU
host GPU
RAM / VRAM
validation/correctness result
```

Do not call a shortcut successful because one nested timer or helper became faster while the workload got worse.

---

# 10. Troubleshooting shortcut experiments

| Symptom | Likely meaning | What to check |
| --- | --- | --- |
| Requested `Auto`, Effective `Disabled` | Backend/capability/policy resolved it off | Availability + Reason |
| Requested changed, Effective unchanged | Startup/restart latch | `restart_pending`; restart and re-export |
| Attempts = 0 | Workload never reached subsystem/path | Pick a workload that exercises it |
| Attempts > 0, Eligible = 0 | Guards always rejected the shortcut | Block-reason counters; do not claim no benefit |
| Eligible > 0, Optimized = 0 in Auto | Policy/effective-state bug or counter bug | Effective profile + gate placement |
| Eligible > 0, Reference = 0 in Disabled | Disabled route did not actually force reference | Gate placement/counters |
| Optimized work falls, frame time unchanged | Shortcut is not limiting end-to-end | Re-profile parent path |
| Average improves, p99 worsens | Tail regression | Inspect slow intervals before promotion |
| Lower CPU mode lowers CPU but adds tails | Policy tradeoff is real | Report CPU and latency; do not collapse to one score |
| Persistent shader mode shows zero persistent lookups | Run is already warm at another cache layer | Use cold/startup workload and inspect cache-layer counters |
| Scanout reuse looks effective but image is stale | Key/invalidation correctness bug | Stop; inspect lifetime/change-time/pending-upload invariants |
| A/B values differ but binary hashes differ too | Branch/build drift | Re-run same-binary campaign |
| Evidence exporter requested but file absent | Automation failure | Reject run; preserve stderr/OS error |

---

# 11. Pick the shortcut from the symptom

Use the debugging workflow first, then choose the smallest control that isolates the suspected work.

| Observed problem | First relevant control |
| --- | --- |
| Texture binding CPU/stutter; suspected clean-stage reuse | #95 clean texture-stage skipping |
| Repeated display conversion/scanout work; suspected retained output | #96 unchanged scanout reuse |
| Cold shader hitch, persistent-artifact issue, cache-layer question | #97 shader cache mode |
| Host CPU spent waiting, wake latency, timer/poll tradeoff | #98 host wait policy |
| QPC conversion appears in a clock hot path | #99 host clock diagnostic |

If the hot path points at descriptor pools, hybrid ubershaders, vertex freshness, direct mapped vertex writes, or another held experiment, do **not** force it into these controls. Use the owning PR/issue and [[Pull Request Lessons|Pull-Request-Lessons]].

---

# 12. Protected invariants are not shortcuts

The following classes of behavior must never become A/B performance toggles merely because they cost time:

- DMA remap invalidation;
- texture/palette source-address revalidation;
- surface overlap checks;
- GPU-authored surface readback before CPU consumption;
- complete strided vertex-fetch bounds;
- dirty-page publication after readback;
- disabled texture-stage dirtiness retention;
- failed active-bind retry state;
- surface/buffer/display lifetime generations;
- scanout geometry/scale/interlace/PVIDEO/pending-upload guards;
- capability/UUID/extension checks;
- original wait-handle readiness and timer failure fallback;
- QPC divisibility proof;
- guest-visible synchronization and query/report ordering.

If a performance hypothesis requires turning one of these off, it is no longer a normal shortcut experiment. It is a correctness research branch and requires its own proof.

---

# 13. Recommended qualification sequence

For a new or newly implemented shortcut:

```text
1. Focused pure/unit tests
2. Fault/rejection-path tests
3. Confirm requested/effective/restart behavior
4. Confirm counters and accounting identities
5. One focused representative workload
6. Same-binary ABBA/BAAB
7. Correctness/output/validation comparison
8. PGR2 + Morrowind representative checks
9. Full applicable XISO campaign
10. CPU/GPU/resource + p50/p95/p99/max report
11. Teardown/restart/lifetime tests where relevant
12. Decide: keep Auto / change default / developer-only / HOLD / remove
```

One shortcut passing this sequence does not qualify any other shortcut.

---

# 14. Where evidence should live

Issue #94 uses the repository's established evidence hierarchy, including:

```text
evidence/wiki-xiso-per-test/
```

Keep raw or detailed artifacts there and summarize only the decision-quality information in PRs/Wiki pages:

```text
Identity
Requested/effective mode
Route reachability
Correctness
Local avoided work
End-to-end performance
Resources
Tail behavior
Decision
```

Do not paste thousands of counter rows into the Wiki when the evidence file can be linked.

---

# 15. Short checklists

## Before one run

```text
[ ] Exact Release executable pinned
[ ] Executable SHA-256 recorded
[ ] Renderer/GPU/workload pinned
[ ] Only one shortcut differs
[ ] CLI override accepted
[ ] Requested == intended value
[ ] Effective == intended route
[ ] Available == yes
[ ] Restart pending == no
[ ] Evidence output path writable
```

## Before accepting an A/B set

```text
[ ] ABBA or BAAB order valid
[ ] Same executable hash
[ ] Same commit/build/renderer/workload
[ ] Fixed guest-progress window comparable
[ ] Shortcut route attempts > 0
[ ] Optimized side actually takes optimized route
[ ] Reference side actually takes maintained route
[ ] Accounting identities close
[ ] Correctness/oracle matches
[ ] Validation output present
[ ] p50/p95/p99/max reviewed
[ ] CPU/GPU/resources reviewed where applicable
[ ] No unexplained teardown/lifetime regression
```

## Before changing a default

```text
[ ] More than one representative title/workload
[ ] Full applicable XISO qualification
[ ] No correctness delta
[ ] No meaningful unexplained tail regression
[ ] Benefit is end-to-end, not only nested/local
[ ] Resource tradeoff is understood
[ ] Safe fallback/reference route remains maintained
[ ] Wiki/PR lesson records the final decision
```

---

# Final mental model

Treat a hot-path shortcut like a laboratory switch around an already-safe optimization:

```text
find hot path
    -> choose one shortcut
    -> preserve every correctness guard
    -> force optimized vs maintained reference route
    -> prove both routes were reached
    -> compare same binary in balanced order
    -> reject correctness differences
    -> measure local + end-to-end effects
    -> keep the shortcut only if the evidence remains useful
```

The goal is not to maximize the number of switches in Advanced settings. The goal is to make hard performance regressions **isolatable, reproducible, and explainable without creating a different emulator by accident**.
