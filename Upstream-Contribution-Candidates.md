# Fork changes worth contributing upstream
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=check stable/main separately -->

31 candidate areas · 3 open-work entries · [Evidence and caveats](Upstream-Contribution-Evidence) · [Stable/main](Releases-and-Main)

**Fix / benefit** names the observed repair or measured benefit. Named-game fixes apply to the tested path; proposed fixes remain HOLD.

**First batch:** [#2](https://github.com/Mainkill1/xemu/pull/2) + [#201](https://github.com/Mainkill1/xemu/pull/201) + [#121](https://github.com/Mainkill1/xemu/pull/121) + [#138](https://github.com/Mainkill1/xemu/pull/138) + [#305](https://github.com/Mainkill1/xemu/pull/305).

## CPU, GPU and frame counters

**Before→after.** CPU: process usage, 100%=one core. GPU: whole-device usage. FPS: source-reported FPS; host presentation is not independently verified. Guest/s: guest event rate, **not FPS**. **— = unreported**, never zero.

Each row is a separate retained campaign. **†** historical/diagnostic; **‡** mixed or adverse; **§** different GPUs. [Scope and regressions](Upstream-Contribution-Evidence#counter-scope-and-exceptions).

| PR | Fix / benefit | Workload | CPU core-% | GPU device-% | Reported FPS | Guest/s | p99 ms |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| [#335](https://github.com/Mainkill1/xemu/pull/335) | **Optimization**<br>• CPU usage reduction<br>• PGR2 — frame cadence increase | Deck / PGR2 | 380.947→<br>363.672 | 51.43→<br>57.67 | — | 7.388→<br>9.001 | 346.647→<br>221.125 |
| [#336](https://github.com/Mainkill1/xemu/pull/336) | **Optimization / risk**<br>• CPU usage reduction<br>• PGR2 — frame cadence increase<br>• Seeded-history failure remains | Deck / PGR2 | 364.131→<br>276.695 | 58.34→<br>59.53 | — | 9.505→<br>14.974 | 199.448→<br>102.395 |
| [#296](https://github.com/Mainkill1/xemu/pull/296) | **Fix + optimization**<br>• FPU state correctness<br>• FNSTSW work-time reduction<br>• PGR2 — cadence/tails worse | Deck / PGR2 | 251.5653→<br>251.4226 | — | — | 18.1705→<br>18.0346 | 77.2801→<br>78.2095 |
| [#191](https://github.com/Mainkill1/xemu/pull/191) | **Small efficiency gain**<br>• PGR2 — CPU usage reduction | Deck / PGR2 | 252.845→<br>250.937 | — | — | 17.623→<br>17.739 | 79.532→<br>77.919 |
| [#283](https://github.com/Mainkill1/xemu/pull/283) | **Mixed results**<br>• Morrowind — cadence increase<br>• Morrowind — worse p99 | Deck / Morrowind † | 222.318→<br>221.828 | 70.34→<br>75.76 | — | 12.765→<br>13.045 | 110.005→<br>114.591 |
| [#187](https://github.com/Mainkill1/xemu/pull/187) | **Mixed experiment**<br>• No repeatable game gain<br>• PGR2 — worse p99/max | Deck / PGR2 ‡ | 324.401→<br>322.967 | — | — | 18.585→<br>18.62 | — |
| [#187](https://github.com/Mainkill1/xemu/pull/187) | **Mixed experiment**<br>• No repeatable game gain | Windows / Conker ‡ | 247.732→<br>247.661 | — | — | 30→<br>30 | — |
| [#190](https://github.com/Mainkill1/xemu/pull/190) | **Historical efficiency**<br>• Conker — CPU usage reduction | Windows / Conker † | 250.915→<br>241.573 | — | — | 30→<br>30 | — |
| [#190](https://github.com/Mainkill1/xemu/pull/190) | **Mixed results**<br>• Morrowind — near-flat cadence<br>• Morrowind — worse tails | Deck / Morrowind † | — | — | — | 13.192→<br>13.207 | — |
| [#190](https://github.com/Mainkill1/xemu/pull/190) | **Mixed results**<br>• Conker — lower CPU reported<br>• Conker — slightly lower cadence | Deck / Conker † | — | — | — | 8.348→<br>8.325 | — |
| [#275](https://github.com/Mainkill1/xemu/pull/275) | **Mixed results**<br>• Voice processing — less work<br>• Morrowind — cadence/p99 regression | Deck / Morrowind ‡ | 221.962→<br>219.785 | — | — | 13.01→<br>12.676 | 100.145→<br>116.647 |
| [#158](https://github.com/Mainkill1/xemu/pull/158) | **Fix**<br>• PGR2 — menu/atlas visual corruption | Windows / PGR2 † | — | — | — | 30.00017→<br>30.00059 | 34.28→<br>35.223 |
| [#158](https://github.com/Mainkill1/xemu/pull/158) | **Fix**<br>• PGR2 — menu/atlas visual corruption | Windows / Morrowind † | — | — | — | 29.213→<br>29.135 | 50.01→<br>50.03 |
| [#76](https://github.com/Mainkill1/xemu/pull/76) | **Fix**<br>• Dual GPU — black screen | Windows / PGR2 shared † | — | — | 29.408→<br>29.536 | — | 43.144→<br>43.917 |
| [#76](https://github.com/Mainkill1/xemu/pull/76) | **Fix**<br>• Dual GPU — black screen | Windows / PGR2 cross-GPU § | — | — | 29.536→<br>25.39 | — | 43.917→<br>56.18 |
| [#104](https://github.com/Mainkill1/xemu/pull/104) | **Fix**<br>• Vulkan — invalid depth/texture copies<br>• Device loss — unresolved | Windows / PGR2 † | — | — | 29.412→<br>29.665 | — | 43.558→<br>42.184 |
| [#104](https://github.com/Mainkill1/xemu/pull/104) | **Fix**<br>• Vulkan — invalid depth/texture copies<br>• Device loss — unresolved | Windows / Morrowind † | — | — | 28.312→<br>28.963 | — | 50.046→<br>50.034 |

**#182, earlier head / DSP JIT off:** CPU reduction **+3.530%**; guest-cadence change **+1.968%**. Absolute counters unreported in the retained summary. [Scope](Upstream-Contribution-Evidence#performance-candidates-with-their-actual-metric-scope).

### #200: Auto-four, all six cohorts

Separate 48-run clean-upstream study, Vulkan, ABBA/BAAB; medians of four per-run summaries per arm. Scene equality remains unresolved. Deck Conker p99 worsens **9.30%**.

| Fix / benefit | Workload | CPU core-% | CPU improvement % | GPU device-% | Guest/s | p99 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **Efficiency**<br>• CPU usage reduction | Deck / Morrowind | 180.33→163.48 | +9.35% | 70.6→68.7 | 6.79→7.19 | 226.03→217 |
| **Efficiency / mixed**<br>• CPU usage reduction<br>• Conker — worse p99 | Deck / Conker | 217.85→199.26 | +8.53% | 25.56→26.13 | 7.86→7.9 | 158.12→172.83 |
| **Efficiency**<br>• CPU usage reduction | Deck / PGR2 | 293.12→268.97 | +8.24% | 38.17→34.26 | 8.32→8.39 | 210.24→208.08 |
| **Efficiency**<br>• CPU usage reduction | Windows / Morrowind | 250.49→244.66 | +2.33% | 38.45→38.84 | 24.98→25.62 | 50.41→50.23 |
| **Efficiency**<br>• CPU usage reduction | Windows / Conker | 254.38→247.21 | +2.82% | 53.09→53.74 | 29.17→29.56 | 50.09→50.04 |
| **Efficiency**<br>• CPU usage reduction | Windows / PGR2 | 292.12→256.65 | +12.14% | 35.2→35.83 | 24.17→24.65 | 52.05→51.87 |

## Correctness contributions

| PR | Summary | Fix / benefit | Result / counter | Next |
| --- | --- | --- | --- | --- |
| [#2](https://github.com/Mainkill1/xemu/pull/2) | Release owned SDL resources | **Fix**<br>• SDL — leaked GL context/window | 64/64 cycles; 0 added windows | Port + lifecycle tests |
| [#201](https://github.com/Mainkill1/xemu/pull/201) | Unlock on worker exit | **Fix**<br>• Shutdown — voice-worker deadlock | 3/3 timeouts → 3/3 joins | Production teardown tests |
| [#121](https://github.com/Mainkill1/xemu/pull/121) | Bound complete ZPASS reports | **Fix**<br>• ZPASS reports — out-of-bounds writes | 16/16 + 2/2; GL/VK PASS | Check upstream writer |
| [#132](https://github.com/Mainkill1/xemu/pull/132) | Fix renderer-switch lock order | **Fix**<br>• Renderer switching — deadlock | 3/3 concurrency cases | Lock/lifetime review |
| [#124](https://github.com/Mainkill1/xemu/pull/124) + [#298](https://github.com/Mainkill1/xemu/pull/298) | Revalidate texture DMA sources | **Fix**<br>• Texture DMA remap — stale colors | Stale red → correct green | Separate GL/VK ports |
| [#127](https://github.com/Mainkill1/xemu/pull/127) + [#256](https://github.com/Mainkill1/xemu/pull/256) | Fix cubemap stride and GL crop | **Fix**<br>• Cubemaps — wrong face/mip pixels<br>• Converted mips — buffer overread | 1/12 → 12/12; 96/96 repetitions | Separate layout/crop patches |
| [#76](https://github.com/Mainkill1/xemu/pull/76) | Cross-GPU presentation fallback | **Fix**<br>• Dual GPU — black screen | Black screen → visible output | Interop + transfer cost |
| [#10](https://github.com/Mainkill1/xemu/pull/10) + [#123](https://github.com/Mainkill1/xemu/pull/123) | Reject oversized packets atomically | **Fix**<br>• Oversized packets — partial state writes | 24 accepted + 12 oversized modes | Coordinate [upstream #2930](Upstream-PR-2930-Bulk-Inline-Array) |
| [#138](https://github.com/Mainkill1/xemu/pull/138) | Initialize bump uniforms | **Fix**<br>• Shader uniforms — uninitialized values | 7/7; deterministic bytes | Small producer patch |
| [#305](https://github.com/Mainkill1/xemu/pull/305) | Recheck completion predicates | **Fix**<br>• Voice workers — spurious-wake abort | Spurious-wake abort → PASS | Port wake regressions |
| [#279](https://github.com/Mainkill1/xemu/pull/279) | Guard missing input provider | **Fix**<br>• Input tab — controller disconnect crash | SIGSEGV → tab opens | Check UI lifetime |
| [#125](https://github.com/Mainkill1/xemu/pull/125) | Read GPU surfaces before GL vertices | **Fix**<br>• GL surface→vertex — stale attributes | 5/5 + 4/4; guest PASS | Coordinate [upstream #2984](Upstream-PR-2984-OpenGL-Render-to-Vertex) |
| [#119](https://github.com/Mainkill1/xemu/pull/119) + [#158](https://github.com/Mainkill1/xemu/pull/158) | Preserve newer guest writes | **Fix**<br>• PGR2 — menu/atlas visual corruption | 15/15; 6/6 short reloads | Ownership review; p99 +2.75% |
| [#50](https://github.com/Mainkill1/xemu/pull/50) | Balance paused snapshot cleanup | **Fix**<br>• Paused snapshots — ownership/cleanup | Ownership repaired; FPS — | Save/failure regressions |
| [#53](https://github.com/Mainkill1/xemu/pull/53) | Quiesce APU before restore | **Fix**<br>• Morrowind — snapshot-load DSP assertion | 20 s GL/VK smoke PASS | Lock/IRQ/lifecycle checks |
| [#104](https://github.com/Mainkill1/xemu/pull/104) | Fix Vulkan copy usage/alignment | **Fix**<br>• Vulkan — invalid depth/texture copies<br>• Device loss — unresolved | 4/4; copy VUIDs removed | Device loss still unresolved |
| [#264](https://github.com/Mainkill1/xemu/pull/264) | Implement DOT_ZW depth | **Fix**<br>• Ghoulies — depth/rendering corruption | 17/17 GL + 7/7 VK | Hardware/oracle coverage |
| [#271](https://github.com/Mainkill1/xemu/pull/271) | Decouple timer/control waits | **Fix**<br>• Def Jam — freeze, tested path | 2.406 ms lateness; 2.826 ms BQL wait | GL/reset/save-load coverage |

## Performance contributions

| PR | Summary | Fix / benefit | Other counter / improvement | Next |
| --- | --- | --- | --- | --- |
| [#101](https://github.com/Mainkill1/xemu/pull/101) | Reuse completed host-copy upload | **Work reduction**<br>• Host copy — duplicate uploads removed | 2,991 skips; 45 uploads | Requires host-copy path |
| [#283](https://github.com/Mainkill1/xemu/pull/283) | Direct Linux surface uploads | **Optimization / mixed**<br>• Surface upload — lower 1x latency<br>• Morrowind — worse p99 | 1x: +9.13…14.92%; RGBA8 2x: −12.41% | Retain historical p99 cost |
| [#182](https://github.com/Mainkill1/xemu/pull/182) | Resample mono once | **Optimization**<br>• CPU usage reduction, earlier head<br>• PGR2 — frame cadence increase, earlier head | CPU +3.530%; cadence +1.968% | Earlier head; lifecycle checks |
| [#200](https://github.com/Mainkill1/xemu/pull/200) | Auto workers = 4 | **Efficiency / mixed**<br>• CPU usage reduction<br>• Deck Conker — worse p99 | CPU +2.33…12.14% | Resolve scene/tail attribution |
| [#147](https://github.com/Mainkill1/xemu/pull/147) | Persist driver pipeline cache | **Optimization**<br>• Pipeline construction — lower time | 44.941→4.740 ms; +89.5% | One pair; coordinate [#2993](Upstream-PR-2993-Persistent-Caches) |
| [#296](https://github.com/Mainkill1/xemu/pull/296) | Generate FNSTSW AX | **Fix + optimization**<br>• FPU — checkpoint/FIP correctness<br>• FNSTSW — lower work time | GL +77.837%; VK +79.144% | Game cadence −0.748%; context gaps |
| [#335](https://github.com/Mainkill1/xemu/pull/335) | Wait for compiler completion | **Optimization**<br>• CPU usage reduction<br>• PGR2 — frame cadence increase | Cadence +21.83%; CPU +4.53% | Hybrid dependency; control tail +2.40% |
| [#336](https://github.com/Mainkill1/xemu/pull/336) | Defer optional live compilation | **Optimization / risk**<br>• CPU usage reduction<br>• PGR2 — frame cadence increase<br>• Seeded history — black/stopped output | Cadence +57.53%; CPU +24.01% | **HOLD port: seeded-history failure** |

Percentages above use **positive = improvement**; component timings are not game FPS. GPU utilization has no preferred direction by itself.

## Follow-ups

| PR | Summary | Fix / benefit | Result / counter | Next |
| --- | --- | --- | --- | --- |
| [#47](https://github.com/Mainkill1/xemu/pull/47) | Skip saturated LRU free scan | **Historical optimization**<br>• LRU — wasted scan work removed | 4,194,304→0 failed visits | Historical; absent from current fork |
| [#11](https://github.com/Mainkill1/xemu/pull/11) | Preserve failed-prepare retry state | **Fix**<br>• Vulkan — lost failure/retry state | 17/17; isolated cost −0.392% | Upstream ownership audit |
| [#191](https://github.com/Mainkill1/xemu/pull/191) | Read callback format once | **Small efficiency gain**<br>• PGR2 — CPU usage reduction | 9→1 reads; CPU +0.755% | GL CPU control −2.475% |
| [#187](https://github.com/Mainkill1/xemu/pull/187) | Reuse decoded ADPCM blocks | **Mixed experiment**<br>• No repeatable game gain<br>• PGR2 — worse p99/max | CPU +0.442% / +0.029% | No stable gain; Deck p99/max worse |
| [#190](https://github.com/Mainkill1/xemu/pull/190) + [#275](https://github.com/Mainkill1/xemu/pull/275) | Reuse live RAM mappings | **Efficiency / mixed**<br>• Conker — historical CPU reduction<br>• Morrowind stack — cadence/tail regression | Deck cadence −2.57%; p99 cost +16.48% | Resolve [#310](https://github.com/Mainkill1/xemu/issues/310) |

## Open work — HOLD

| PR | Summary | Fix / benefit | Result / counter | Blocker |
| --- | --- | --- | --- | --- |
| [#362](https://github.com/Mainkill1/xemu/pull/362) + [#363](https://github.com/Mainkill1/xemu/pull/363) | Format guards + Vulkan mip crop | **Proposed fix — HOLD**<br>• R6G5B5 — wrong colors<br>• Vulkan cubemaps — wrong border/mip pixels | 11/11 + 19/19; 12 historical failures repaired | Basic conversion already upstream; qualify missing delta |
| [#377](https://github.com/Mainkill1/xemu/pull/377) | Export JIT state without DMA reads | **Proposed fix — HOLD**<br>• Pause/save — consumes DSP DMA polls | Regression PASS; 2 pause/resume cycles | PCM/lifecycle/runtime qualification |
| [#367](https://github.com/Mainkill1/xemu/pull/367) | Finish GPU work before eviction retry | **Proposed fix — HOLD**<br>• Texture-cache pressure — assertion/crash | 3/3; historical 1,088-identity crash repaired | Current-tree GPU/game qualification |

[Full review, dependencies, failed checks and contribution requirements](Upstream-Contribution-Evidence). Upstream availability and fork merge status are separate; no row is an approved upstream port.
