# APU Voice-Worker Dispatch and Mix Reduction

> **Lifecycle:** [Performance - Unproven](Performance-Unproven) · **Type:** Host scheduling and reduction optimization  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`  
> **Question:** When does parallel voice processing overcome worker wake, full-buffer clear, synchronization, and central reduction costs?

[APU/DSP investigation directory](APU-DSP-Performance-Investigations) · [MCPX APU & Audio](MCPX-APU-and-Audio)

## Verified starting point

The VP owns a configurable worker pool. For a nonempty dispatch, queued voices are assigned to workers, the implementation broadcasts `work_pending`, and the APU thread waits for `work_finished`. Each productive worker clears a complete mix-bin matrix, processes its assigned voices, then adds every mixbin/sample entry into the central matrix while holding the dispatch mutex.

The source therefore combines useful parallel work with fixed costs:

```text
schedule voices
broadcast to configured workers
worker wake / lock handoff
clear full 32 × 32 mix matrix per productive worker
process assigned voices
lock dispatch state
reduce full 32 × 32 matrix into central output
signal completion
```

At 32 samples per block and 48 kHz audio, the nominal block cadence is 1,500 per second. Sixteen configured workers create a code-derived upper bound of 24,000 wake opportunities per second whenever dispatches are nonempty. This is not a measured wake count; runtime counters must determine how often it occurs.

## Source seams

- [`hw/xbox/mcpx/apu/vp/vp.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/mcpx/apu/vp/vp.c)
  - `voice_worker_thread()`
  - `voice_work_enqueue()`
  - `voice_work_schedule()`
  - dispatch broadcast/wait and central reduction
  - `get_voice_bin_src_dst()` dependency grouping
- [`hw/xbox/mcpx/apu/apu.c`](https://github.com/Mainkill1/xemu/blob/322986f4c5502b3fa887a9605ac8cd88e9b2c579/hw/xbox/mcpx/apu/apu.c)
  - `se_frame()` and frame utilization
- Configuration fields for maximum voice workers and HRTF.

## Current flow

```mermaid
flowchart TD
    A[Build voice work queue] --> B[Assign queue entries to workers]
    B --> C[Broadcast work_pending]
    C --> D[Configured workers wake]
    D --> E{Worker queue nonempty?}
    E -->|No| F[Mark worker complete and wait again]
    E -->|Yes| G[Clear full worker mix matrix]
    G --> H[Process assigned voices]
    H --> I[Lock dispatch mutex]
    I --> J[Reduce all 32 x 32 entries into central matrix]
    J --> K[Mark worker complete]
    F --> L{All workers complete?}
    K --> L
    L -->|Yes| M[Wake APU thread]
```

The current scheduler already tracks multipass mix-bin dependencies. A replacement must preserve those ordering constraints.

## Investigation order

### 1. Configuration sweep before code changes

Run equivalent workloads with:

```text
workers = 1, 2, 4, 8, 16, Auto
```

Group results by:

- active voice count;
- HRTF-active voice count;
- PCM versus ADPCM;
- 2D versus 3D;
- filter/resampler activity;
- multipass dependencies;
- APU frame utilization.

This establishes the crossover point and can reveal whether a lower static default already solves common low-workload overhead.

### 2. Explicit serial path for small worksets

```c
VoiceCostEstimate estimate = estimate_voice_work(queue, queue_len);

if (queue_len <= serial_voice_threshold ||
    estimate.total <= serial_cost_threshold) {
    process_voice_queue_serial(d, queue, queue_len, central_mixbins);
} else {
    dispatch_voice_workers(d, queue, queue_len, central_mixbins);
}
```

The serial route should use the same `voice_process()` implementation and preserve voice order. It is an exact host optimization if all guest-visible ordering and numerical reduction rules remain the same.

### 3. Wake only workers that receive work

A broadcast wakes workers with empty queues. Possible replacements include:

- one condition per worker;
- a shared claim queue with a generation counter;
- an active-worker mask plus targeted signals;
- a persistent task counter consumed by workers.

The simplest first prototype can schedule `min(configured_workers, work_count)` workers and signal exactly those workers.

### 4. Cost-aware scheduling

Voice count is a weak cost model. A voice may include:

```text
PCM or ADPCM fetch
resampling
filtering
HRTF
multiple output bins
multipass dependencies
stream/loop transitions
notifications
```

An estimate can be coarse and still outperform round-robin count distribution:

```c
uint32_t voice_cost(const VoicePreparedInfo *v)
{
    uint32_t cost = BASE_COST;
    cost += v->adpcm ? ADPCM_COST : 0;
    cost += v->resample ? RESAMPLE_COST : 0;
    cost += v->filter ? FILTER_COST : 0;
    cost += v->hrtf ? HRTF_COST : 0;
    cost += popcount(v->destination_bins) * MIXBIN_COST;
    return cost;
}
```

Weights must come from measurements, not permanent magic numbers copied from one title.

### 5. Clear and reduce only touched bins

Each worker currently owns a complete matrix. Track the mixbins it can write:

```c
typedef struct WorkerMix {
    uint32_t touched_mixbins;
    float values[NUM_MIXBINS][NUM_SAMPLES_PER_FRAME];
} WorkerMix;
```

Before processing:

```c
for_each_set_bit(bin, planned_destination_mask) {
    memset(worker->values[bin], 0, sizeof(worker->values[bin]));
}
```

During reduction:

```c
for_each_set_bit(bin, worker->touched_mixbins) {
    for (unsigned sample = 0; sample < NUM_SAMPLES_PER_FRAME; sample++) {
        central[bin][sample] += worker->values[bin][sample];
    }
}
```

The planned mask must account for HRTF submix routing and multipass destination/clear behavior.

## Candidate flow

```mermaid
flowchart TD
    A[Prepared voice queue] --> B[Estimate work and dependency groups]
    B --> C{Serial route cheaper?}
    C -->|Yes| D[Process in deterministic order into central matrix]
    C -->|No| E[Choose productive worker count]
    E --> F[Cost-balance dependency-safe groups]
    F --> G[Signal only selected workers]
    G --> H[Clear/process only planned/touched bins]
    H --> I[Reduce touched bins in defined order]
    D --> J[Complete block]
    I --> J
```

## Numerical ordering

Floating-point addition is not associative. Parallel reduction may already produce an order different from a serial voice loop. A new scheduler can change it again.

The investigation must choose one contract:

- preserve the current worker/reduction order exactly;
- preserve a deterministic order but accept a new bounded numerical result;
- compare with a declared sample-error metric;
- or classify the route as approximate.

“Sounds fine” is not sufficient for an exact claim. Conversely, bit-identical output may be unnecessarily restrictive if the existing parallel path is already order-dependent. Record current determinism before selecting the acceptance rule.

## Protected invariants

- Multipass source/destination/clear dependencies.
- Voice start/stop and list traversal semantics.
- Voice lock behavior.
- Notifications and envelope/position commits.
- Exactly one contribution per productive voice.
- Completion before later GP/DSP use of the VP matrix.
- Safe pause/reset/snapshot/shutdown worker quiescence.
- No worker reads mutable queue storage after it is recycled.

## Required counters

```text
APU voice dispatches
queued voices per dispatch
configured workers
selected productive workers
workers awakened
workers assigned work
workers completing with empty queues
voice cost estimate by worker
worker clear time / bins cleared
worker voice-processing time
worker mutex wait time
central reduction time / bins reduced
serial-route blocks
parallel-route blocks
load imbalance: max worker time - min productive worker time
APU frame deadline misses
audio underruns
```

Histograms are more useful than only averages for queue length, active workers, and worker time.

## Test matrix

| Workload | Required property |
| --- | --- |
| Zero voices | No unnecessary worker dispatch |
| One cheap voice | Serial or one-worker route; correct output |
| Two/few cheap voices | No empty-worker storm |
| Many uniform-cost voices | Scaling and balanced work |
| Mixed HRTF/non-HRTF | Cost model does not strand one heavy worker |
| PCM + ADPCM + filters | Correct state/output and realistic weights |
| Multipass chain | Dependency order preserved |
| Voice starts/stops mid-stream | Queue and prepared state remain valid |
| Voice lock/unlock | No processing of locked mutable state |
| Small forced worker pool | Correct fallback and no deadlock |
| Pause/reset/snapshot/shutdown | All workers quiesce deterministically |
| Repeated identical run | Declared determinism/error envelope |

## Advantages

- Strong source-backed fixed overhead.
- Initial worker-count sweep requires no implementation.
- Serial threshold and targeted wakeups can be introduced independently.
- Touched-bin reduction attacks both memory clearing and aggregation.
- Counters also inform HRTF and voice-span work.

## Costs and risks

- More scheduler logic can exceed the work saved for tiny blocks.
- Cost weights can become title-specific heuristics.
- Dependency grouping is more important than perfect load balance.
- Targeted signaling can create missed-wakeup bugs.
- Changed reduction order can alter floating-point output.
- A lower worker count can hurt many-voice/HRTF workloads while helping common light scenes.

## Acceptance rule

Move to **Researched** when opportunity counters show meaningful empty wake, clear, reduction, or imbalance costs; focused tests preserve the declared output/ordering contract; and Release campaigns improve APU utilization or whole-emulator tails across more than one workload class.

## Rejection rule

Close or narrow the work if the existing worker pool is rarely active, if voice processing dominates fixed overhead at all realistic queue sizes, or if new scheduling adds instability without whole-emulator gain.

## Related

- [APU / DSP Performance Investigations](APU-DSP-Performance-Investigations)
- [Prepared Voice Controls](Hot-Path-Audio-Prepared-Voice-Control)
- [Span-Based Audio Fetch](Hot-Path-Audio-Span-Based-Fetch)
- [HRTF Optimization](APU-HRTF-Optimization)
- [APU Frame-Lock Contention](APU-Frame-Lock-Contention)
