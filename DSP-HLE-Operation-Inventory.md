# DSP HLE operation inventory

**Experimental; incomplete.** These are recognized operations from observed DSP programs, not a complete Xbox audio-command list. A PC below is an **emulated DSP program-memory address** for a particular identified program, not a guest audio API command, hardware register or universal address. Other programs and states can differ.

Runtime HLE still uses the DSP JIT. Native projections are guarded and some are available only in offline replay. Full DSP bypass, game-audio parity, Dolby decoding and physical Xbox behavior are not proven. Private captures and game program data are not published here.

[How the fixes work and how to test them](DSP-HLE-Fix-Examples-and-Testing) · [Current status and measurements](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation)

Source inventory was checked against branch commit [`bb0de1e40c`](https://github.com/Mainkill1/xemu/tree/bb0de1e40c44aedbfccdcb699be48b80247bdfd6) and the then-uncommitted worktree on 2026-11-03. **Worktree-only** means the named new or modified implementation was not present in that form at the public commit. Source links below are pinned to the committed version. The user interface remains experimental.

## GP routes

| Operation | DSP PC(s) | Implementation | Observed coverage and limit |
| --- | --- | --- | --- |
| Start-frame interrupt acknowledgement | `0x2b` → `0x2d` | `gp-frame-entry-project.h`: `gp_frame_entry_project` — **worktree-only** | 16/16 captured entry states matched the JIT reference; 16/16 mixed native/stepped full frames matched. Guarded 14-guest-cycle projection, wired into offline replay only. |
| Frame counter transfer | `0x2d` → `0x31` | `gp-frame-entry-project.h`: `gp_frame_counter_project` — **worktree-only** | Exact-program guarded projection reads the existing emulated counter at `0xffffb3`, writes X:`0x7f`, and accounts for 4 guest cycles. 16/16 state cases and 16/16 mixed full frames matched; offline only. |
| Frame DMA setup | `0x31` → `0x10a` | `gp-frame-entry-project.h`: `gp_frame_setup_project` — **worktree-only** | Guarded 14-guest-cycle projection; 16/16 full-state cases and 16/16 mixed full frames matched. Offline only. |
| Feedback | `0x788` | [`gp-feedback-project.h`: `gp_feedback_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-feedback-project.h) | 176/176 captured pairs matched across 16 frames; identity and state guards apply. Offline and opt-in block dispatcher. |
| Two-input mix | `0x761` | [`gp-mix2-project.h`: `gp_mix2_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-mix2-project.h) | 32/32 captured pairs matched across 16 frames; guarded arithmetic. Offline and opt-in block dispatcher. |
| Add | `0x4a0` | [`gp-add-project.h`: `gp_add_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-add-project.h) | 352/352 captured pairs matched across 16 frames; 16 synthetic variants tested. Offline and opt-in block dispatcher. |
| Four-input matrix accumulation | `0x6a2` | [`gp-matrix-project.h`: `gp_matrix_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-matrix-project.h) | 64/64 captured pairs matched across 16 frames; 16 synthetic variants tested. Offline projection; does not model the run-loop budget. |
| Meter | `0x431` whole loop; `0x433` continuation | [`gp-meter-project.h`: `gp_meter_project`, `gp_meter_slice_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-meter-project.h) | 96/96 captured whole-loop pairs matched; guarded continuation is also selected in the experimental JIT-backed route when its remaining work fits. |
| Filter | `0x185`–`0x413`, positions where `(PC - 0x185) % 0x55` is `0` or `0x3b` | [`gp-filter-hle.c`: `gp_filter_hle_try_run`, `gp_filter_hle_run_verified`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-filter-hle.c) | Exact-program and state guards; 16 captured GP frames matched in the filter campaign. Unsupported input remains on DSP. |
| Gain | `0x493` | `gp-gain-hle.h`: `gp_gain_hle`; `gp-gain-project.h`: `gp_gain_project` — **worktree-only changes** | 80/80 captured state pairs matched; post-clipping-fix stress matched 4,096/4,096 across 16 entries. Standalone math does not execute the JIT. |
| Multiply-accumulate | `0x49b` | `gp-mac-hle.h`: `gp_mac_hle`; `gp-mac-project.h`: `gp_mac_project` — **worktree-only changes** | 192/192 captured state pairs matched; 4,096/4,096 synthetic cases matched after clipping repair at one entry. No general effect-chain proof. |
| Delay | `0x944` whole operation; `0x946`, `0x95e` continuations | [`gp-delay-project.h`: `gp_delay_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-delay-project.h); [`gp-delay-slice-project.h`: `gp_delay_slice_project`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-delay-slice-project.h) | 34 captured and 64 synthetic continuation transitions matched in focused tests. Live JIT-backed continuation has guards and a remaining-budget check. |
| Decimation | `0x986`, `0xa02`, `0xa7e`, `0xafa` | `gp-decimate-hle.h`: `gp_decimate_hle`; `gp-decimate-project.h`: `gp_decimate_project` — **worktree-only changes** | 4,096/4,096 cases matched at one synthetic entry with all 36 gain/phase combinations. Other entry/state coverage remains incomplete; projection does not execute following DMA. |
| DMA stop/freeze | `0x10a`, `0x8d1`, `0x9c1`, `0xa3d`, `0xab9`, `0xb35` | `dsp-replay.c`: `dsp_replay_native_dma_stopfreeze` — **worktree-only changes** | Offline replay uses existing peripheral behavior; this is not a complete standalone DMA replacement. |
| DMA unfreeze/start | `0x118`, `0x8df`, `0x9cf`, `0xa4b`, `0xac7`, `0xb43` | `dsp-replay.c`: `dsp_replay_native_dma_sequence` — **worktree-only changes** | Offline replay preserves ordered side effects and checks results; unsupported state is rejected. |
| DMA start | `0x11c`, `0x8e3`, `0x9d3`, `0xa4f`, `0xacb`, `0xb47` | `dsp-replay.c`: `dsp_replay_native_dma_start` — **worktree-only changes** | Existing peripheral path still executes; resulting state is re-read so DMA side effects are not overwritten. |

The opt-in block dispatcher covers only a subset of these projections and remains experimental. Its [committed dispatch logic](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/dsp_jit.c) uses the provider for unsupported work. Before the worktree-only entry projection above, offline strict replay stopped at `0x2b` in 16/16 frames without DSP steps. With the entry, counter and setup projections, all 16 reach native DMA stop/freeze and then stop at unhandled PC `0x112`, with zero DSP steps. Complete DSP bypass is unfinished.

## EP routes

| Operation | DSP PC(s) | Implementation | Observed coverage and limit |
| --- | --- | --- | --- |
| Startup setup | `0x000`, `0x2f3` | `ep-native-startup.h`: `ep_native_startup_project` — **worktree-only** | Two consecutive captured setup frames matched state; this is a narrowly identified startup sequence. |
| Initial code load and mix | `0x030` | `ep-native-startup.h`: `ep_native_startup_mix_project` — **worktree-only** | The 16-frame startup-to-steady capture matched; its recorded audio was silent. 52/52 separate synthetic inputs matched JIT PCM/state; 51 were nonzero. |
| Steady mixer and meters | `0x030` guarded entry | [`ep-mix-hle.h`: `ep_mix_frame_hle`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/ep-mix-hle.h); `ep-native-engine.h`: `ep_native_engine_process` — **worktree-only** | 64/64 and 16/16 saved nonzero consecutive frames matched PCM and state. Coverage is confined to identified program/overlay and tested state. |
| EP memory, state and FIFO | Not a single DSP PC | `ep-native-engine.h`, `ep-native-fifo.h`, `dsp-ep-native.c` — **worktree-only** | Offline engine validates program identity, rejects unsupported memory/state and stages output. Existing separate JIT-backed path has guest-RAM FIFO span tests; standalone engine is not connected to the live device. |

Detailed counts, negative controls, CPU and memory figures are on the [HLE overview](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation). No new live-game campaign is implied by this inventory.
