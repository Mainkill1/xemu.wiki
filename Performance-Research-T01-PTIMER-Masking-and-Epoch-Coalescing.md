# PTIMER masked-alarm work and overdue-epoch coalescing


<!-- xemu-research:2026-09-15:T01:begin -->
<a id="research-t01"></a>

## T01 — Implementation and validation notes

| Field | Value |
| --- | --- |
| Evidence state | 266,240 positive-period arithmetic cases match; device semantics remain a separate gate |
| Inspected source | `322986f4c5502b3fa887a9605ac8cd88e9b2c579` |
| First experiment | Controlled guest-time reconcile tests at every observation boundary |
| Scope | Addendum dated September 15, 2026; not a current-main benchmark or implementation status |

[Unproven performance research](https://github.com/Mainkill1/xemu/wiki/Performance-Unproven) · [Performance research — common test protocol](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Test-Protocol#research-protocol) · [Performance research — reproducible checks](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Checks#research-checks)

### Evidence and implementation reasoning

**Important distinction.** A host callback is an implementation mechanism; guest timer state and interrupt status are the observable device behavior. Avoiding a callback is legitimate only when later reads, enables, acknowledgements, and restoration still reconstruct the same required state. The repository's timer work deliberately uses one reconciliation transition across callback, read, enable, and post-load paths and treats zero ratios as stopped clocks. [Research history](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/README.md).

**Arithmetic proof.** For a positive integer period `P`, an old deadline `D`, and `now >= D`, the next strictly future epoch is `D + (floor((now-D)/P) + 1)*P`. The accompanying model compared this with repeated stepping in **266,240 cases**, with no mismatch. This does not validate hardware-width wraparound, rational clock conversion, zero ratios, or IRQ semantics.

**Implementation.** Preserve guest-armed/pending state separately from whether a host timer object is scheduled. Reconcile at every actual observation boundary. A periodic count/status contract can prevent coalescing even if an interrupt bit is already set; prove the supported device semantics rather than assuming repeated callbacks are invisible.

**Expected gain.** Fewer wakeups and less BQL work under overdue or masked workloads, often affecting jitter/power more than average FPS. Test pre/post-expiry unmasking, ACK, multiple missed epochs, stop/restart, register writes, and snapshots.

### First patch boundary

Keep positive-period arithmetic separate from masked alarm state. Define zero-ratio, fixed-width overflow and clock conversion explicitly.

```text
guest alarm armed/pending -> supported reconciliation -> optional host wake -> unchanged observed IRQ/status
```

Locate the inspected seam before editing; names or ownership may have changed since the pinned review:

```sh
git grep -n -E 'schedule_qemu_timer|NV_PTIMER|reconcile' -- hw/xbox/nv2a/ptimer.c tests/unit
```

### Proposed focused tests

These are implementation gates to add or exercise, **not claims that production tests already exist or passed**. Retained standalone checks are on the checks page.

| Test ID | Setup / deliberate control | Required oracle |
| --- | --- | --- |
| `T01.01` | Positive periods over the supplied 266,240 model cases. | Closed-form next epoch equals repeated stepping and is strictly future. |
| `T01.02` | Masked alarm before/after expiry; poll status; unmask; acknowledge; restore pending/overdue state. | Guest-armed/pending state and IRQ transitions match the supported reference without relying on host timer presence. |
| `T01.03` | Stopped clock, zero ratios, restart, multiple elapsed epochs and fixed-width boundary/overflow cases. | No divide-by-zero or wrapped invalid deadline; required event-count/status semantics are preserved. |

### Counters and rejection criteria

Collect: `timer_modifications`, `callbacks`, `host_wakes`, `reconciliations`, `missed_epochs`, `irq_transitions`, `bql_cpu_ns`. Keep exact counts separate from sampled durations; use an uninstrumented build for performance qualification.

**Reject or hold:** Arithmetic success does not prove IRQ or wraparound semantics. Fewer callbacks may benefit power/jitter without improving average FPS.

Follow the common protocol for source identities, previous-main/fixed-baseline controls, raw results, confidence and retail/XISO qualification. No gain becomes proven from a model, cache hit, local operation count, or shifted wait label alone.
<!-- xemu-research:2026-09-15:T01:end -->
