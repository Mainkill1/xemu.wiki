# Hybrid ubershaders and asynchronous specialization


<!-- xemu-research:2026-09-15:G07:begin -->
<a id="research-g07"></a>

## G07 — Implementation and validation notes

| Field | Value |
| --- | --- |
| Evidence state | Established emulator precedent; xemu fallback/publication correctness is a separate gate |
| Inspected source | `322986f4c5502b3fa887a9605ac8cd88e9b2c579` |
| First experiment | Differential fallback/specialized output and atomic package publication |
| Scope | Addendum dated September 15, 2026; not a current-main benchmark or implementation status |

[Unproven performance research](https://github.com/Mainkill1/xemu/wiki/Performance-Unproven) · [Performance research — common test protocol](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Test-Protocol#research-protocol) · [Performance research — reproducible checks](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Checks#research-checks)

### Evidence and implementation reasoning

**In-the-wild use.** Dolphin uses general fallback shaders while specialized shaders compile, avoiding the need to stall or omit the draw. This is a strong production precedent for the mechanism. It does not make skipping a draw semantically acceptable. [Dolphin ubershaders](https://dolphin-emu.org/blog/2017/07/30/ubershaders/).

**Correct implementation boundary.** Publish a complete immutable specialized pipeline/binding package, not a readiness flag beside partially initialized state. Fallback and specialized paths must implement the same guest behavior and compatible resource/control contracts. Changes of render pass, command buffer, descriptor generation, snapshot state, or renderer invalidate relevant reuse assumptions.

**Local historical evidence.** Issue #102 documents device-loss attribution and shortcut controls. Its current GitHub state is closed, with a maintainer resolution comment; later comments split independent Vulkan contract defects into #108–#110. Do not repeat the stale issue body as proof that the current branch still crashes, or claim fixing one contract defect proved the historical crash cause. [Issue metadata](https://github.com/Mainkill1/xemu/issues/102), [maintainer resolution](https://github.com/Mainkill1/xemu/issues/102#issuecomment-5667230929), [tracker clarification](https://github.com/Mainkill1/xemu/issues/102#issuecomment-5680735136).

**Expected gain.** Primarily fewer first-seen shader stalls. The fallback can be more expensive on the GPU, so report fallback dwell time, activation latency, and sustained GPU load as well as tails.

**Acceptance.** Force delayed compilation and repeated transitions; test pipeline/layout identity, destruction during compilation, renderer reset, full played routes, and output equivalence.

### First patch boundary

Publish shader, pipeline, descriptor/layout and control state coherently. No skipped draws and no use of partially initialized packages.

```text
complete fallback -> immutable specialized package built off-path -> validate generation -> publish -> retire owners
```

Locate the inspected seam before editing; names or ownership may have changed since the pinned review:

```sh
git grep -n -E 'ubershader|prepare_shaders|activate_shaders|create_pipeline' -- hw/xbox/nv2a/pgraph
```

### Proposed focused tests

These are implementation gates to add or exercise, **not claims that production tests already exist or passed**. Retained standalone checks are on the checks page.

| Test ID | Setup / deliberate control | Required oracle |
| --- | --- | --- |
| `G07.01` | Force the same supported draw/state corpus through fallback and specialized paths. | Rendered output matches the declared oracle across relevant state transitions. |
| `G07.02` | Delay compilation across shader, render-pass, descriptor, command-buffer and snapshot generation changes. | Stale work is rejected; complete packages alone become visible. |
| `G07.03` | Exercise renderer recreation and the played routes associated with historical device loss. | No owner is freed early; old crash association is not presented as causal proof for a different defect. |

### Counters and rejection criteria

Collect: `fallback_draws`, `specialized_draws`, `compile_queue_age`, `publication_rejections`, `gpu_ns_by_path`, `frame_tail_ns`, `validation_errors`. Keep exact counts separate from sampled durations; use an uninstrumented build for performance qualification.

**Reject or hold:** Reject skipped draws, stale publication or new GPU faults. Compare cold hitch reduction with fallback GPU cost and warm-path cost.

Follow the common protocol for source identities, previous-main/fixed-baseline controls, raw results, confidence and retail/XISO qualification. No gain becomes proven from a model, cache hit, local operation count, or shifted wait label alone.
<!-- xemu-research:2026-09-15:G07:end -->

<!-- RECENT_PR_G07_START -->
## Recent evidence — family availability is not owner admission

Merged PRs [#129](https://github.com/Mainkill1/xemu/pull/129) and [#130](https://github.com/Mainkill1/xemu/pull/130) add two reusable hybrid-state rules.

A canonical fallback pipeline may already exist while a full-state owner lacks specialized pipeline or binding metadata. PR #129 allows reuse of the complete shared fallback while preserving per-owner admission and retry state.

~~~mermaid
flowchart TD
    A[Owner misses specialization] --> B{Canonical fallback ready?}
    B -->|No| C[Retain bounded family preparation]
    B -->|Yes| D{Owner admitted?}
    D -->|No| E[Keep unchecked/rejected owner]
    D -->|Yes| F[Create missing binding metadata]
    F --> G[Execute fallback]
    C --> H[Completion/failure]
    H --> I[Fan out only to enrolled retry/tracked owners]
~~~

Shared family availability must not implicitly admit an unsupported sibling. Retry ownership must survive queue deferral, shader wait, construction failure/backoff, publication, and eviction.

PR #130 shows that admission guards must inspect **consumed active state**. A global LSB mux selector is unsupported only when an active stage actually enables the mux. Inactive rows and zero-stage/final-only programs must not be rejected merely because a register contains an otherwise unsupported selector.

Negative tests must activate the unsupported consumer, not only set the global selector.
<!-- RECENT_PR_G07_END -->
