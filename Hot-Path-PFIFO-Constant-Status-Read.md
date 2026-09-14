# PFIFO Constant Status Read

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Assumption-based shortcut candidate / lock bypass
>
> **Why:** One exact status read could return the value already modeled as constant before acquiring the PFIFO mutex.
>
> **General/reference route:** Acquire the PFIFO mutex and use the general register switch/logging path.
>
> **Validity basis:** Exact register/size, unchanged logging/access contract, measured read frequency, and explicit current-model limitation.
>
> **Safety note:** Current-model assumption; optimizing delivery does not prove the physical hardware register is universally constant.
<!-- PERFORMANCE_CLASSIFICATION_END -->


> **Status:** Source-backed low-priority MMIO experiment; not implemented as a lock-free path and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** Exact reads of `NV_PFIFO_RUNOUT_STATUS` in `pfifo_read()`.

This is the literal “xemu already knows the response” candidate from the additional audit. The current handler acquires the PFIFO mutex and enters the general register switch, but the `NV_PFIFO_RUNOUT_STATUS` branch returns a fixed xemu value without consulting mutable PFIFO state.

It is a candidate for one narrow early-read path—not a proposal to make status registers generally constant or to bypass MMIO semantics.

## Why this is applicable

Current flow is effectively:

```text
MMIO read
    -> acquire pfifo.lock
    -> switch address
    -> RUNOUT_STATUS returns LOW_MARK
    -> release lock
    -> register logging
```

The returned value is currently:

```c
NV_PFIFO_RUNOUT_STATUS_LOW_MARK /* low mark empty */
```

The lock protects other PFIFO registers and state, but this branch does not read that state.

This is not already covered by [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]]. The fence path serves an asynchronously changing PGRAPH register with ordered atomic publication. This candidate serves a constant value in xemu's current model and has a different proof obligation.

## Why it may help

Potentially avoided work is limited to:

- PFIFO mutex acquisition/release;
- contention with the PFIFO pusher/puller thread;
- general switch execution after an exact-address check.

However, MMIO dispatch, TCG exit/dispatch and register logging may dominate. This candidate matters only if guest software reads the status frequently and lock wait or lock traffic is measurable.

## Current flow

```mermaid
flowchart TD
    A[Guest MMIO read] --> B[QEMU MemoryRegion dispatch]
    B --> C[pfifo_read]
    C --> D[Acquire pfifo.lock]
    D --> E[Switch register address]
    E -->|RUNOUT_STATUS| F[Return LOW_MARK constant]
    F --> G[Release pfifo.lock]
    G --> H[Log register read]
    H --> I[Return to guest]
```

## Candidate flow

```mermaid
flowchart TD
    A[Guest MMIO read] --> B[QEMU MemoryRegion dispatch]
    B --> C[pfifo_read]
    C --> D{Exact RUNOUT_STATUS access accepted?}
    D -->|Yes| E[Use current modeled LOW_MARK value]
    E --> F[Preserve register logging]
    F --> G[Return to guest without pfifo.lock]
    D -->|No| H[Acquire pfifo.lock]
    H --> I[Use existing general register path]
    I --> J[Release lock and log]
```

## Required access contract

Before bypassing the lock, verify the same conditions as the current MMIO registration/handler contract:

- exact register address;
- accepted access width and alignment;
- endianness and masking behavior;
- register logging/tracing;
- no required side effect on read;
- reset/snapshot behavior of the modeled value;
- error behavior for unsupported access sizes.

Do not copy the PGRAPH fence path mechanically. A memory barrier pair is meaningful for a changing published fence value; it is unnecessary decoration for a true constant and could hide that the model itself should be improved instead.

## Emulation boundary

The fixed response is an **xemu implementation choice**, not proof that physical NV2A hardware returns the value unconditionally under every FIFO condition.

The shortcut preserves current xemu behavior. If future hardware research implements dynamic runout state, this early path must be removed or changed to read the authoritative state.

Therefore the page and code should label the route as:

```text
constant in the current model
```

not:

```text
hardware constant
```

## Seen in the wild

**Internal xemu precedent:** narrowly specialized MMIO paths already exist where a register has a proven cheaper access contract, including the PGRAPH fence fast path and direct fixed responses in other NV2A blocks.

**General emulator precedent:** device models often use direct handlers for side-effect-free constant or capability registers. The optimization is only useful when the register is hot; correctness comes from matching the device model's access contract, not from the constant itself.

## Code and ownership map

| Area | Role |
| --- | --- |
| `hw/xbox/nv2a/pfifo.c::pfifo_read()` | Current locked read and constant branch |
| PFIFO mutex | Protects mutable PFIFO state used by other registers |
| MMIO registration/MemoryRegionOps | Defines valid sizes/alignment/endianness |
| NV2A register logger | Must remain observable when enabled |
| vCPU thread | Executes the guest MMIO read |
| PFIFO worker | Potential lock-contention peer |

## Evidence and counters

Before code changes, measure:

```text
pfifo_mmio_reads
pfifo_runout_status_reads
pfifo_read_lock_acquisitions
pfifo_read_lock_wait_ns
pfifo_runout_status_read_cpu_ns
TCG/MMIO dispatch samples around the read
```

After a candidate:

```text
runout_fast_reads
runout_reference_reads
unsupported_width_fallbacks
value/oracle mismatches
```

A high register-read count with negligible lock wait may still yield no useful improvement because the MMIO/TCG boundary remains.

## Risks

- Optimizing a cold register and adding permanent complexity for no gain.
- Bypassing access-width or logging behavior.
- Treating a current stub value as hardware truth.
- Leaving the fast path after a future dynamic runout implementation.
- Moving the bottleneck to MMIO/TCG dispatch with no guest-progress improvement.
- Broadening the idea into unsafe lock-free reads of mutable PFIFO registers.

## Qualification

1. Count the register in representative titles before implementing.
2. Confirm accepted access sizes and logging with focused MMIO tests.
3. Add same-binary reference/fast route counters.
4. Stress simultaneous guest reads and PFIFO worker activity.
5. Compare exact returned values and traces.
6. Profile vCPU/MMIO/lock cost in optimized Release builds with matching DWARF.
7. Measure fixed guest progress and tails, not only helper nanoseconds.
8. Add a source comment that invalidates the shortcut if runout status becomes dynamic.
9. Remove the candidate if the route is cold or the improvement is below maintenance value.

## Disposition

**Applicable as a tiny measurement-driven experiment, not a priority feature.** Add counters first. A permanent Advanced control is unlikely to be justified if the modeled response remains exact and exhaustive tests pass.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]]
- [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
- [[Platform & I/O|Platform-and-I-O]]
