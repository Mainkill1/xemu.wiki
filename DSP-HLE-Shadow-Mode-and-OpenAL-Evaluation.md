# DSP HLE: status, tests and OpenAL

**Status: experimental and incomplete.** The audio-engine branch has a Default / JIT / HLE selector and guarded native implementations for selected DSP work. Other work still uses the DSP JIT. Full DSP bypass, correct game audio and a game speedup have not been proven. This is **not ready for user testing**.

| Question | Current answer |
| --- | --- |
| Is full DSP replacement working? | No. Coverage and guest side effects are incomplete; JIT fallback remains. |
| Does audio play in a game? | A Deck capture contained nonzero stereo audio without clipped samples. Signal presence does not prove correct playback or parity. |
| Is HLE faster in games? | Not established. Comparable game performance, CPU, memory and XISO timings are still needed. |
| Does OpenAL provide DSP emulation? | No. A standalone loopback probe matched a small gain test; integration and game behavior are untested. |
| Can users try this now? | No. The work is on experimental branches and remains on hold. |

## What is implemented

| Area | Experimental behavior | Limitation |
| --- | --- | --- |
| Audio engine selection | Advanced settings offer Default, JIT and HLE; a restart is required. | HLE is incomplete and can fall back to JIT. |
| EP mixer | A guarded native route serves matching program states. | Other programs and unsupported states use JIT; audio parity is not established. |
| GP filter, meter and delay | Guarded native operations run for recognized states. | These are selected paths, not a complete GP implementation. |
| GP block dispatcher | Opt-in experiment attempts native operations at JIT block boundaries. | Steam Deck game runs froze; keep this experiment on hold. |
| Shadow comparison | Compares native results with DSP results while the DSP remains authoritative. | A match covers only the observed inputs and states. |

The current work is on the [audio-engine branch](https://github.com/Mainkill1/xemu/tree/feature/audio-hle-engine-control). These features are not a released HLE engine.

## Evidence at a glance

| Check | Result | What it proves |
| --- | --- | --- |
| Public gain fixture on Deck | Three routes matched **192/192 words**; a deliberately corrupted word was detected. | The comparison and negative control work for this fixture. |
| Fixed gain workload on Deck | Native median CPU cost **1.449 µs/block**, DSP **7.673 µs/block**: **81.11% lower**. | A synthetic output/export workload improved; this is not a game speedup or full DSP equivalence. |
| EP live shadow in PGR2 | Last periodic report: **25,176 matches**, including **24,041 nonzero**, with zero reported mismatches. | Observed projections matched while DSP output remained authoritative. Unknown programs were skipped. |
| GP block replay | **16 captured frames matched**, including **702 native calls** and **104,376 projected guest cycles**. | The captured offline inputs matched; this does not prove live-game stability. |
| GP block Deck game | Watchdog stopped an unresponsive run; the scene and audio capture were not reached. | The experimental block path is not qualified. |
| OpenAL loopback | Cloud and Deck each matched all **192 gain outputs**. | A standalone probe can reproduce this simple gain case. No game or performance benefit is established. |

The single-run game CPU and memory samples are not matched comparisons. The offline GP block timing varied from **−8.35% to +8.01%** by frame and does not establish a speedup. See the [research evidence archive](DSP-HLE-Research-Evidence-Archive) for exact commits, hashes, run IDs, controls, failures and detailed measurements. Some game captures are private.

## What remains

1. Fix the Deck hang and cover the remaining GP and EP behavior, including DMA, interrupts, state and fallback.
2. Compare real game audio against the DSP path, including effects and synchronization.
3. Run matched XISO and representative game comparisons with CPU, memory, cadence and frame-time measurements.
4. Validate any OpenAL effect against the corresponding Xbox behavior before considering integration.

## Testing and related work

| Resource | Purpose |
| --- | --- |
| [Capture, replay and differential testing](DSP-Capture-Replay-and-Differential-Testing) | Record inputs and compare DSP state and outputs offline. |
| [Public DSP XISO proof](HLE-Readiness-and-Public-DSP-XISO-Proof) | Run the public guest fixture and replay checks. |
| [OpenAL probe instructions](https://github.com/Mainkill1/xemu-perf-tests/blob/5b26766b7c76e115048475deeb22241f51bce346/tools/dsp-io-proof/OPENAL.md) | Run the separate loopback experiment. |
| [Test-kit issue #383](https://github.com/Mainkill1/xemu/issues/383) | DSP testing work and remaining validation. |
| [Audio/video synchronization issue #382](https://github.com/Mainkill1/xemu/issues/382) | Synchronization work not covered by these tests. |

Captured game programs and audio can contain private data; keep those captures private.
