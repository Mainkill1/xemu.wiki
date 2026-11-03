# DSP HLE fixes: examples and testing

**Experimental development work, not a complete DSP replacement.** The running xemu HLE mode still uses the DSP JIT for unsupported work. Some files below are uncommitted worktree-only changes, unavailable at public source links. A match against xemu's JIT is not Xbox-hardware, Dolby, 5.1 or full game-audio proof.

[Operation and DSP-PC inventory](DSP-HLE-Operation-Inventory) · [Current results and complete measurement tables](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation)

## Fix examples

These short excerpts are from the local source snapshot on 2026-11-03. DSP PCs identify instructions in an identified emulated program; they are not guest audio API command IDs.

| Fix | Location | Purpose and limit |
| --- | --- | --- |
| Program and filter guard | [`gp-filter-hle.c`](https://github.com/Mainkill1/xemu/blob/bb0de1e40c44aedbfccdcb699be48b80247bdfd6/hw/xbox/mcpx/apu/dsp/gp-filter-hle.c), `gp_filter_hle_try_run` | Admit a known program and selected filter positions; otherwise keep the DSP route. |
| Saturated 24-bit gain | `gp-gain-hle.h`, `gp_gain_hle` (**worktree-only**) | Compute 16 output samples in native code, staging output until input validation succeeds. |
| Native EP program validation | `ep-native-engine.h`, `ep_native_engine_validate_program` (**worktree-only**) | Clear prior approval before checking current program memory; changes revoke verification. |
| Transactional EP FIFO | `ep-native-engine.h`, `ep_native_engine_process_fifo` (**worktree-only**) | Stage engine state and PCM; commit the staged state only after the all-or-nothing FIFO callback succeeds. |
| DMA side effects | `dsp-replay.c`, `dsp_replay_native_dma_start` (**worktree-only changes**) | Invoke the existing peripheral and re-read state before restoring it, so DMA changes are preserved. |
| GP frame entry | `gp-frame-entry-project.h`, `gp_frame_entry_project` (**worktree-only**) | Project one guarded start-frame acknowledgement in offline replay. Strict replay next reaches an unhandled PC. |
| GP frame counter | `gp-frame-entry-project.h`, `gp_frame_counter_project` (**worktree-only**) | Read the existing emulated counter at `0xffffb3` and project the guarded write to X:`0x7f`. |
| GP frame DMA setup | `gp-frame-entry-project.h`, `gp_frame_setup_project` (**worktree-only**) | Project setup from `0x31` to `0x10a` before native DMA stop/freeze. |
| GP DMA handoff | `gp-frame-entry-project.h`, `gp_frame_dma_prepare_project` (**worktree-only**) | Prepare DMA next-block from `0x112` to `0x118`; strict replay executes the native sequence. |
| GP DMA completion | `gp-frame-entry-project.h`, `gp_frame_dma_complete_project` (**worktree-only**) | Project guarded end-of-list acknowledgement and return from `0x120` to `0x12c`. |
| GP frame return | `gp-frame-entry-project.h`, `gp_frame_return_project` (**worktree-only**) | Project the zero X:`4` branch from `0x12c` to `0x33`, or the nonzero branch to `0x66`. |
| GP filter-entry handoff | `gp-frame-entry-project.h`, `gp_frame_filter_entry_project` (**worktree-only**) | Project `0x33` to `0x185` for odd X:`0x84`; even values are rejected. |
| GP first-filter bridge | `gp-filter-hle.c`, `gp_filter_hle_start_verified`, `gp_filter_hle_tail_verified` (**worktree-only changes**) | Bridge the first filter's entry and tail to existing native slices in offline strict replay. |
| GP eight-channel filter | `gp-filter-hle.c` and `gp-frame-entry-project.h`, `gp_filter_transition_project` (**worktree-only changes**) | Generalize first/tail handling across eight channels and project seven active-channel transitions. Inactive channels remain unqualified. |
| GP meter entry | `gp-frame-entry-project.h`, `gp_frame_meter_entry_project` (**worktree-only**) | Project post-filter setup for odd and even control paths before the meter. |
| GP meter transition | `gp-frame-entry-project.h`, `gp_meter_transition_project` (**worktree-only**) | Store the completed meter and prepare the next channel. |
| GP final meter exit | `gp-frame-entry-project.h`, `gp_meter_final_project` (**worktree-only**) | Write the last meter and restore loop/stack state when LC = 1. |
| GP post-meter dispatch | `gp-frame-entry-project.h`, `gp_post_meter_dispatch_project` (**worktree-only**) | Guard the X:`0x1df` = 3 route and project stack setup to `0x8d1`; other control routes remain unsupported. |
| GP post-meter DMA return | `gp-frame-entry-project.h`, `gp_dma_return_project` (**worktree-only**) | Project `0x8d9` to `0x8df`; replay writes the verified DMA next-block through the existing peripheral before the native sequence. |
| GP DMA return to gain | `gp-frame-entry-project.h`, `gp_dma_to_gain_project` (**worktree-only**) | Set six address-modulo registers and load the gain buffer pointer before the native gain entry at `0x493`. |
| GP first gain return | `gp-frame-entry-project.h`, `gp_gain_next_project` (**worktree-only**) | Project the first `0x498` return back to `0x493`. |
| GP gain to feedback | `gp-frame-entry-project.h`, `gp_gain_to_feedback_project` (**worktree-only**) | Project the second `0x498` return to native feedback entry `0x788`. |
| GP first feedback return | `gp-frame-entry-project.h`, `gp_feedback_next_project` (**worktree-only**) | Project the first `0x792` return back to `0x788`. |
| GP feedback-to-copy and stride copy | `gp-frame-entry-project.h`, `gp_feedback_to_copy_project`, `gp_stride_copy_project` (**worktree-only**) | Project the second feedback return and preserve ordered in-place copy behavior; guarded to the tested alias-buffer range and state. |
| GP copy acknowledgement and mix setup | `gp-frame-entry-project.h`, `gp_copy_ack_project`, `gp_ack_to_mix_project` (**worktree-only**) | Acknowledge DMA EOL through the existing peripheral, then prepare the tested mixing loop. |
| GP interpolation/mix loop | `gp-frame-entry-project.h`, `gp_mix_loop_project` (**worktree-only**) | Project six fixed-point values and accumulator/flags; reject overlap or unqualified clipping/delta. |
| GP mix-end dispatch | `gp-frame-entry-project.h`, `gp_mix_end_control_project` (**worktree-only**) | Follow two guarded control branches after the mixing loop. |
| GP control to ramp | `gp-frame-entry-project.h`, `gp_control_to_ramp_project`, `gp_ramp_loop_project` (**worktree-only**) | Prepare and execute the tested 16-sample gain ramp, including signed clipping. |
| GP ramp to add | `gp-frame-entry-project.h`, `gp_ramp_to_add_project` (**worktree-only**) | Write completed gain/control, restore loop stack and set up the existing native add. |
| GP add continuation and MAC setup | `gp-frame-entry-project.h`, `gp_add_next_project`, `gp_add_final_to_mac_project` (**worktree-only**) | Continue the guarded add loop and set up the tested multiply-accumulate route. |
| GP MAC continuation and exit | `gp-frame-entry-project.h`, `gp_mac_next_project`, `gp_mac_final_project` (**worktree-only**) | Return to the next MAC or restore loop stack and flags on the guarded final exit. |
| GP second MAC setup | `gp-frame-entry-project.h`, `gp_mac_second_setup_project` (**worktree-only**) | Prepare tested buffer pointer, gain, nested loop and stack for the next native MAC. |
| GP nested MAC continuation | `gp-frame-entry-project.h`, `gp_mac_nested_next_project` (**worktree-only**) | Load the next gain and restore destination pointer and nested stack on the guarded return. |
| GP outer MAC continuation | `gp-frame-entry-project.h`, `gp_mac_outer_next_project` (**worktree-only**) | Exit the inner loop, advance source/destination pointers and set the next gain and stack. |
| GP outer MAC final exit | `gp-frame-entry-project.h`, `gp_mac_outer_final_project` (**worktree-only**) | Finish the guarded nested loops, read XRAM, advance pointer and restore stack and LF/FV flags. |
| GP three-pointer mix | `gp-frame-entry-project.h`, `gp_mix3_setup_project`, `gp_mix3_loop_project` (**worktree-only**) | Set up three pointers and sum 16 signed input pairs; reject clipping and output/input overlap. |
| GP mix return handoffs | `gp-frame-entry-project.h`, `gp_mix3_next_project`, `gp_mix3_to_add_project` (**worktree-only**) | Select by return address, reload buffers and enter the existing mixer or add. |
| GP post-mix add returns | `gp-frame-entry-project.h`, `gp_post_mix_add_next_project` (**worktree-only**) | Recognize three return addresses and reload guarded pointers for the next add. |
| GP add to mix | `gp-frame-entry-project.h`, `gp_add_to_mix3_project` (**worktree-only**) | Reload three audio buffer pointers and loop state before the tested mix. |
| GP mix to gain | `gp-frame-entry-project.h`, `gp_mix3_to_gain_project` (**worktree-only**) | Reload buffer/gain and enter the existing native gain. |
| GP post-mix gain returns | `gp-frame-entry-project.h`, `gp_post_mix_gain_next_project` (**worktree-only**) | Handle tested return sites `0x663` and `0x669` by reloading gain/buffer or continuing directly. |
| GP post-gain add handoffs | `gp-frame-entry-project.h`, `gp_post_gain_add_project` (**worktree-only**) | Enter add through tested return sites `0x66b` and `0x671`, with pointer reload or direct continuation. |
| GP post-gain copy | `gp-frame-entry-project.h`, `gp_post_gain_copy_setup_project`, `gp_post_gain_copy_loop_project` (**worktree-only**) | Set up and perform a guarded 16-sample copy, preserving ordered overlap and recognized aliases. |
| GP post-gain copy continuation | `gp-frame-entry-project.h`, `gp_post_gain_copy_next_project` (**worktree-only**) | Set loop state for the next copy at the tested return site. |
| GP copy to feedback | `gp-frame-entry-project.h`, `gp_copy_to_feedback_project` (**worktree-only**) | Reload audio and set feedback pointer, accumulator, flags and return stack. |
| GP post-copy feedback returns | `gp-frame-entry-project.h`, `gp_post_copy_feedback_next_project` (**worktree-only**) | Handle two tested return sites; the second sets up a three-block feedback loop. |
| GP feedback loop returns | `gp-frame-entry-project.h`, `gp_feedback_loop_next_project` (**worktree-only**) | Advance buffer/state pointers and restore loop stack for tested continuation and final exit. |
| GP feedback to matrix | `gp-frame-entry-project.h`, `gp_feedback_to_matrix_project` (**worktree-only**) | Prepare guarded buffer/coefficient pointers and four-iteration matrix setup. |
| GP matrix loop returns | `gp-frame-entry-project.h`, `gp_matrix_loop_next_project` (**worktree-only**) | Preserve coefficient, buffer and loop state through tested matrix continuations and final exit. |
| GP matrix-to-add setup | `gp-frame-entry-project.h`, `gp_matrix_add_setup_project` (**worktree-only**) | Load two buffers and set the guarded four-channel loop and return stack. |
| GP matrix add returns | `gp-frame-entry-project.h`, `gp_matrix_add_next_project` (**worktree-only**) | Continue the four-channel add and restore the loop stack on exit. |
| GP matrix-to-feedback setup | `gp-frame-entry-project.h`, `gp_matrix_feedback_setup_project` (**worktree-only**) | Set buffer, feedback state pointer and loop stack; reject unverified accumulator states. |
| GP matrix feedback loop returns | `gp-frame-entry-project.h`, `gp_matrix_feedback_next_project` (**worktree-only**) | Advance feedback state, continue the loop or restore the saved stack at its exit. |
| GP matrix feedback to copy | `gp-frame-entry-project.h`, `gp_matrix_copy_setup_project` (**worktree-only**) | Load guarded source and destination pointers and prepare the existing 16-sample copy loop. |
| GP matrix sample-copy return | `gp-frame-entry-project.h`, `gp_matrix_copy_return_project` (**worktree-only**) | Restore the return stack and reload four pointers for subsequent work. |
| GP matrix mixer dispatch | `gp-frame-entry-project.h`, `gp_matrix_mix_dispatch_project` (**worktree-only**) | Load mixer gains and choose the observed control-4 branch. Other controls are rejected. |
| GP matrix mixer continuation | `gp-frame-entry-project.h`, `gp_matrix_mix_next_project` (**worktree-only**) | Restore pointers and gains and choose the tested control-4 path for a second mix. |
| GP second mixer to copy | `gp-frame-entry-project.h`, `gp_matrix_mix_to_copy_project` (**worktree-only**) | Load buffers and prepare the copy loop after the second mixer. |
| GP duplicate-sample copy | `gp-frame-entry-project.h`, `gp_matrix_duplicate_copy_project` (**worktree-only**) | Copy each of 16 input samples twice in DSP order, preserving overlap behavior. |
| GP duplicate-copy return | `gp-frame-entry-project.h`, `gp_matrix_duplicate_return_project` (**worktree-only**) | Restore the verified return stack and prepare the next add. |
| GP post-duplicate add returns | `gp-frame-entry-project.h`, `gp_matrix_post_duplicate_add_project` (**worktree-only**) | Continue the add or prepare the next duplicate-sample copy. |
| GP late DMA wait entry | `gp-frame-entry-project.h`, `gp_late_dma_wait_entry_project` (**worktree-only**) | Enter the existing DMA completion wait without executing the preceding DSP return. |
| GP late DMA completion | `gp-frame-entry-project.h`, `gp_late_dma_wait_complete_project` (**worktree-only**) | Acknowledge completed DMA and restore the return stack; reject incomplete transfers. |
| GP post-DMA audio entry | `gp-frame-entry-project.h`, `gp_post_dma_audio_entry_project` (**worktree-only**) | Select the verified active control path and initialize DSP address modes. |
| GP post-DMA delay setup | `gp-frame-entry-project.h`, `gp_post_dma_delay_entry_project` (**worktree-only**) | Load delay pointers and coefficients and restore verified status flags. |
| GP post-DMA next delay | `gp-frame-entry-project.h`, `gp_post_dma_delay_next_project` (**worktree-only**) | Save the first delay state and set pointers and coefficients for the second channel. |
| GP post-DMA final delay return | `gp-frame-entry-project.h`, `gp_post_dma_delay_final_project` (**worktree-only**) | Save the second delay state and choose the observed active next stage. |
| GP native-state replay | `dsp-replay.c`, `dsp_init_gp_native_state` (**worktree-only**) | Run the candidate partial frame without creating a DSP JIT; compare separately with a JIT-backed reference. |

Filter admission, from the committed file:

```c
if (!hle || cycles != 1000 || cpu->pc < 0x185 || cpu->pc > 0x413) {
    return false;
}
```

Gain saturation, from the uncommitted `gp-gain-hle.h`:

```c
int64_t word = gp_mix2_floor_shift(product, 24);
word = word < -0x800000 ? -0x800000 :
       word > 0x7fffff ? 0x7fffff : word;
staged[i] = (uint32_t)word & 0xffffff;
```

Program validation, from the uncommitted `ep-native-engine.h`:

```c
engine->program_verified = false;
if (!check) {
    return false;
}
engine->program_verified = check(opaque, engine->state.jit.pram);
```

Meter transition, from the uncommitted `gp-frame-entry-project.h`:

```c
after->jit.xram[dest] = r[DSP_REG_A1];
after->jit.cpu.pc = 0x431;
after->jit.cpu.pc_advance = 1;
after->jit.cpu.cycle_count += 12;
```

Final meter exit, from the same uncommitted file:

```c
after->jit.xram[0x1c9] = r[DSP_REG_A1];
after->jit.cpu.pc = 0x422;
after->jit.cpu.pc_advance = 0;
after->jit.cpu.cycle_count += 8;
```

Add continuation, from the same uncommitted file:

```c
after->jit.cpu.pc = 0x4a0;
after->jit.cpu.pc_advance = 0;
after->jit.cpu.cycle_count += 12;
```

Matrix-to-add setup, from the uncommitted `gp-frame-entry-project.h` (after the program and state guards):

```c
after->jit.cpu.pc = 0x4a0;
after->jit.cpu.cycle_count += 16;
after->jit.cpu.registers[DSP_REG_R1] = before->jit.xram[0x1eb];
after->jit.cpu.registers[DSP_REG_R0] = before->jit.xram[0x1f1];
```

The setup also restores the loop and return stack. **13 captured and 3,328 varied states** matched four stepped DSP instructions. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed replay still needed **9,241 DSP steps**. The combined offline campaign used **2.622 s CPU**, **2.668 s wall**, and **31,156 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix add returns matched **13,312/13,312** varied states across 13 saved starts and four phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames still needed **9,017 DSP steps**. The combined test used **3.913 s CPU**, **3.970 s wall**, and **31,124 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix-to-feedback setup matched **3,328/3,328** varied states from 13 saved starts. A varied accumulator exposed a mismatch, so the guard rejects unverified accumulator values. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames still needed **8,905 DSP steps**. The combined test used **4.784 s CPU**, **4.842 s wall**, and **31,096 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix feedback returns matched **13,312/13,312** varied states across 13 saved starts and four phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames still needed **8,681 DSP steps**. The combined test used **6.150 s CPU**, **6.210 s wall**, and **31,200 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix-to-copy setup matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **8,617 DSP steps**. The combined test used **6.773 s CPU**, **6.833 s wall**, and **31,104 KiB** maximum child RSS. An initial strict assertion expected two copy calls; the newly reached copy makes three, and the assertion was updated. This is test cost, not a speed comparison.

The matrix sample-copy return matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **8,537 DSP steps**. The combined test used **7.197 s CPU**, **7.256 s wall**, and **31,136 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix mixer dispatch matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **8,393 DSP steps**. The combined test used **8.068 s CPU**, **8.136 s wall**, and **30,936 KiB** maximum child RSS. This is test cost, not a speed comparison.

The matrix mixer continuation matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **8,169 DSP steps**. The combined test used **9.411 s CPU**, **9.475 s wall**, and **31,136 KiB** maximum child RSS. This is test cost, not a speed comparison.

The second mixer-to-copy setup matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **8,025 DSP steps**. The combined test used **10.432 s CPU**, **10.521 s wall**, and **31,216 KiB** maximum child RSS. This is test cost, not a speed comparison.

The duplicate-sample copy matched **3,328/3,328** varied states from 13 starts, including overlapping buffers. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,953 DSP steps**, down from 8,025 for the preceding replay. The combined test used **10.559 s CPU**, **10.637 s wall**, and **31,196 KiB** maximum child RSS. This is test cost, not a speed comparison.

The duplicate-copy return matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,825 DSP steps**. The combined test used **11.229 s CPU**, **11.310 s wall**, and **31,312 KiB** maximum child RSS. This is test cost, not a speed comparison.

The post-duplicate add returns matched **6,656/6,656** varied states across 13 starts and two phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,649 DSP steps**. The combined test used **12.545 s CPU**, **12.631 s wall**, and **31,680 KiB** maximum child RSS. This is test cost, not a speed comparison.

The second duplicate-copy return matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,521 DSP steps**. The combined test used **13.074 s CPU**, **13.166 s wall**, and **31,408 KiB** maximum child RSS. This is test cost, not a speed comparison.

The second set of post-duplicate add returns matched **6,656/6,656** varied states across 13 starts and two phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,345 DSP steps**. The combined test used **14.340 s CPU**, **14.434 s wall**, and **31,384 KiB** maximum child RSS. This is test cost, not a speed comparison.

The third duplicate-copy return matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,217 DSP steps**. The combined test used **14.903 s CPU**, **14.985 s wall**, and **31,480 KiB** maximum child RSS. This is test cost, not a speed comparison.

The third set of post-duplicate add returns matched **6,656/6,656** varied states across 13 starts and two phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **4,041 DSP steps**. The combined test used **16.045 s CPU**, **16.128 s wall**, and **31,408 KiB** maximum child RSS. This is test cost, not a speed comparison.

The fourth duplicate-copy return matched **3,328/3,328** varied states from 13 starts. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,913 DSP steps**. The combined test used **16.732 s CPU**, **16.823 s wall**, and **31,148 KiB** maximum child RSS. This is test cost, not a speed comparison.

The final post-duplicate add returns matched **6,656/6,656** varied states across 13 starts and two phases. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,785 DSP steps**. The combined test used **17.512 s CPU**, **17.584 s wall**, and **31,356 KiB** maximum child RSS. This is test cost, not a speed comparison.

The later DMA return matched **3,328/3,328** varied states from 13 starts, including peripheral state. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,721 DSP steps**. The combined test used **18.056 s CPU**, **18.158 s wall**, and **31,336 KiB** maximum child RSS. This is test cost, not a speed comparison.

The late DMA wait entry matched **3,328/3,328** varied states from 13 saved entries. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,689 DSP steps**. The combined test used **18.345 s CPU**, **18.437 s wall**, and **31,556 KiB** maximum child RSS. This is test cost, not a speed comparison.

The late DMA completion matched **3,328/3,328** varied states from 13 saved entries. A not-yet-complete transfer was rejected and remained in the DSP wait. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,593 DSP steps**. The combined test used **18.527 s CPU**, **18.619 s wall**, and **31,480 KiB** maximum child RSS. This is test cost, not a speed comparison.

The post-DMA audio entry matched **3,328/3,328** varied states from 13 saved entries. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,385 DSP steps**. The combined test used **19.257 s CPU**, **19.346 s wall**, and **31,620 KiB** maximum child RSS. This is test cost, not a speed comparison.

The post-DMA delay setup matched **3,328/3,328** varied states from 13 saved entries. Fuzzing exposed a status-flag mismatch that was fixed. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **3,145 DSP steps**. The combined test used **20.416 s CPU**, **20.515 s wall**, and **31,640 KiB** maximum child RSS. This is test cost, not a speed comparison.

The first post-DMA delay return matched **3,328/3,328** varied states from 13 saved entries. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **2,857 DSP steps**. The combined test used **22.013 s CPU**, **22.114 s wall**, and **31,672 KiB** maximum child RSS. This is test cost, not a speed comparison.

The final post-DMA delay return matched **3,328/3,328** varied states from 13 saved entries. **16/16** JIT-free partial and **16/16** mixed full frames matched; mixed frames needed **2,697 DSP steps**. The combined test used **22.510 s CPU**, **22.611 s wall**, and **31,352 KiB** maximum child RSS. This is test cost, not a speed comparison.

A FIFO probe must be side-effect-free and its commit must either write every byte or write none. The offline engine is not connected to the live device; the separate experimental JIT-backed EP route has focused guest-RAM FIFO tests.

## Run focused tests

The following commands require the **experimental worktree and an existing configured `build/`**. Some targets and scripts below are uncommitted and will not exist at the public commit. Build configuration and DSP provider dependencies follow the local project setup.

```sh
ninja -C build test-xbox-ep-mix-hle test-xbox-ep-native-engine \
  test-xbox-gp-gain-hle test-xbox-gp-mac-hle test-xbox-mcpx-apu-dsp-replay
build/test-xbox-ep-mix-hle
build/test-xbox-ep-native-engine
build/test-xbox-gp-gain-hle
build/test-xbox-gp-mac-hle
```

Use **existing private captures** for replay; they can contain game program and audio data. The strict mode stops at the first unhandled operation instead of executing a DSP instruction, but still constructs a JIT backend for state and DMA.

```sh
build/test-xbox-mcpx-apu-dsp-replay --replay-gp-hle-strict /path/to/private/gp-frame
build/test-xbox-mcpx-apu-dsp-replay --replay-native-ep-candidate /path/to/private/ep-frame
build/test-xbox-mcpx-apu-dsp-replay --replay-native-ep-sequence \
  --repeat 100 /path/to/private/ep-frame.bin.*
```

Offline DSP-vs-native synthetic checks require private host-ABI GP pairs and use the DSP JIT as the reference. Rejected cases are unsupported, not matches.

```sh
build/test-xbox-mcpx-apu-dsp-replay --fuzz-gp-gain /path/to/private/gain-pairs --variants 4096
build/test-xbox-mcpx-apu-dsp-replay --fuzz-gp-mac /path/to/private/mac-pairs --variants 4096
build/test-xbox-mcpx-apu-dsp-replay --fuzz-gp-decimate /path/to/private/decimate-pairs --variants 4096
```

The captured GP frame-entry comparison matched 16/16 entries against four DSP steps and 16/16 mixed native/stepped full frames. Those full frames still required **30,980 DSP steps** total; the combined test used **0.719 s CPU**, **0.736 s wall** and peak process RSS of **31,056 KiB**. This is not a game or speed comparison.

The later counter projection matched **16/16** full-state cases, including nonzero destinations, and **16/16** mixed full frames with 16 native counter calls. Those frames still required **30,948 DSP steps**; combined test cost was **0.745 s CPU**, **0.768 s wall** and **30,836 KiB** peak process RSS. It is offline-only, with no physical-hardware or speedup proof.

After a nonzero-accumulator test exposed and fixed A0/A2 clearing, the DMA setup projection matched **16/16** full-state cases with nonzero A0/A2 and **16/16** mixed full frames, which still required **30,884 DSP steps**. At that stage strict replay stopped at `0x112` with zero DSP steps. The rerun's 48-process combined campaign used **0.961 s CPU**, **1.068 s wall** and **150,276 KiB** maximum child peak RSS reported by the resource API; this is not a performance comparison.

The DMA handoff matched **16/16** state cases and **16/16** mixed full frames, with **30,820 DSP steps** still required across those frames. At that stage strict replay executed **16 native DMA sequences** with **16 recorded transactions** and zero DSP steps, then stopped at `0x120`. The combined 48-process check used **0.958 s CPU**, **1.059 s wall** and **150,520 KiB** maximum child peak RSS. This is not speed or physical-hardware proof; JIT remains in use for test state and remaining operations.

The DMA completion projection matched **16/16** full-state pairs and **16/16** mixed frames against the JIT reference. Those frames still needed **30,740 DSP steps** total. At that stage strict replay used zero DSP steps and stopped at `0x12c`. Its 48-process campaign used **0.938 s CPU**, **1.034 s wall** and **150,588 KiB** maximum child peak RSS; this is not a performance comparison.

The earlier zero-path frame-return test matched **16/16** full-state pairs and **16/16** mixed frames. Those frames still needed **30,644 DSP steps** total; strict replay uses zero DSP steps to this point and stops at `0x33`. Its 48-process test used **0.927 s CPU**, **1.019 s wall** and **150,344 KiB** maximum child peak RSS.

The expanded projection also matched **16,512/16,512** nonzero synthetic states against the stepped DSP: 1,032 inputs for each of 16 saved states, including positive/negative boundaries and deterministic random values. Zero saved paths and mixed full frames still matched **16/16**. The 48-process campaign used **2.951 s CPU**, **3.064 s wall** and **150,248 KiB** maximum child peak RSS. This is not hardware or speedup proof.

The 33-cycle filter-entry handoff matched **16/16** captured states, **4,096/4,096** synthetic control/address states and **16/16** mixed full frames. At that stage strict replay reached `0x185` with zero DSP steps but the filter helper rejected the initial state. Mixed frames still needed **30,484 DSP steps**; the 48-process test used **2.310 s CPU**, **2.410 s wall** and **150,476 KiB** maximum child peak RSS.

The first-filter bridge matched **16/16** captured states and **2,048/2,048** synthetic audio/history/accumulator cases at each of its start and tail boundaries. All **16/16** mixed full frames matched and still needed **29,524 DSP steps** total. At that stage strict replay completed the first 32-sample filter with zero DSP steps and stopped at `0x1c4`. The 64-process test used **3.598 s CPU**, **3.717 s wall** and **150,232 KiB** maximum child peak RSS.

The eight-channel run matched **112/112** transitions, **112/112** first-sample states and **112/112** tail states; 128 synthetic variants per check produced **43,008** full-state matches. At that stage strict replay completed eight filters and seven transitions per frame across 16 frames with zero DSP steps, then stopped at `0x417`. It recorded **288 filter calls with nonzero output**—not 288 channels or frames. All **16/16** mixed frames matched, with **21,684 DSP steps** still needed. The combined test used **27.168 s CPU**, **27.501 s wall** and **150,892 KiB** maximum child peak RSS.

The later meter-entry projection matched **16/16** captured and **4,096/4,096** synthetic control/count/address/accumulator states, including odd and even paths; **16/16** mixed frames matched. Strict replay completed eight filters and one native meter per frame with zero DSP steps, then stopped at `0x43e`; mixed frames still needed **21,444 DSP steps**. The combined test used **2.773 s CPU**, **2.878 s wall** and **150,888 KiB** maximum child peak RSS. JIT remains the offline state/reference backend; this is not hardware or speedup proof.

The meter channel transition matched **80/80** private captured pairs and **20,480/20,480** varied states against six stepped DSP JIT instructions per case. The 80-process test used **5.650 s CPU**, **5.682 s wall** and **30,596 KiB** maximum child peak RSS. At that stage a strict partial-frame test passed assertions on **16/16** saved frames, then stopped at final meter exit `0x43e`.

The final-exit projection matched **16/16** saved pairs and **4,096/4,096** varied states against four stepped DSP JIT instructions. At that stage strict partial frames passed **16/16** with zero DSP steps, then stopped at `0x422`. **16/16** mixed full frames matched with **20,900 DSP steps** remaining. The 48-process campaign used **1.395 s CPU**, **1.422 s wall** and **31,116 KiB** maximum child peak RSS.

The post-meter dispatch matched **16/16** saved states and **4,096/4,096** varied states against 13 stepped DSP JIT instructions. **16/16** mixed frames matched with **20,692 DSP steps** remaining. At that stage all 16 strict partial frames reached the second native DMA stop/freeze with zero DSP instructions, then stopped at `0x8d9`. The 48-process campaign used **2.146 s CPU**, **2.170 s wall** and **31,216 KiB** maximum child peak RSS.

The later DMA return matched **16/16** saved pairs and **4,096/4,096** varied states against four stepped DSP JIT instructions. All **16/16** mixed frames matched with **20,628 DSP steps** remaining. Strict partial frames executed the return and second native DMA sequence—**32–33 sequence transactions per frame**—with zero DSP steps, then stopped at `0x8e7`. The guard rejects nonzero accumulator upper bits, changed instructions and DMA not stopped/frozen; fuzz exposed the accumulator pointer mismatch. The 48-process campaign used **1.426 s CPU**, **1.451 s wall** and **31,276 KiB** maximum child peak RSS. Live HLE remains JIT-backed; no hardware or speedup proof.

The newer native-state replay candidate constructs no DSP JIT. Against a separate JIT-backed reference, **16/16** saved partial-frame snapshots, errors, statistics and ordered DMA I/O matched; both stop at `0x8e7`, with zero candidate DSP steps. The first test incorrectly required 32 transactions for every frame and failed on a frame with 33; after correction, all 16 passed. The final campaign included 16 dual-path tests and 16 separate JIT strict checks: **0.427 s CPU**, **0.438 s wall** and **27,608 KiB** maximum child peak RSS. These are partial frames and combined test costs, not playback or a performance comparison.

The DMA-to-gain projection matched **16/16** saved and **4,096/4,096** varied states against 12 stepped JIT instructions. **16/16** native-state partial-frame comparisons matched without a candidate JIT; at that stage strict replay executed the first gain then stopped at `0x498`. **16/16** mixed full frames matched with **20,436 DSP steps** remaining. The 80-process campaign used **2.189 s CPU**, **2.226 s wall** and **30,988 KiB** maximum child peak RSS.

The first gain-return projection matched **16/16** captured and **4,096/4,096** varied states against two stepped JIT instructions. **16/16** JIT-free candidate partial-frame comparisons matched the JIT-backed strict reference: each executed two native 16-sample gain blocks and zero candidate DSP steps, then stopped at the then-unsupported second return site `0x498`. **16/16** mixed full frames matched with **20,404 DSP steps** remaining. The 80-process campaign used **1.619 s CPU**, **1.663 s wall** and **31,032 KiB** maximum child peak RSS.

The gain-to-feedback projection matched **16/16** captured and **4,096/4,096** varied states against six stepped JIT instructions. **16/16** JIT-free candidate partial frames matched the JIT-backed strict reference; at that stage they executed one native feedback operation after two gain blocks, then stopped at `0x792`. **16/16** mixed full frames matched with **20,308 DSP steps** remaining. The 80-process campaign used **2.165 s CPU**, **2.203 s wall** and **31,100 KiB** maximum child peak RSS.

The first feedback-return projection matched **16/16** captured and **4,096/4,096** varied states against two stepped JIT instructions. **16/16** JIT-free candidate partial frames matched the JIT-backed reference, executing two native gain and two feedback blocks with zero candidate DSP steps before stopping at the then-unsupported second return site `0x792`. **16/16** mixed full frames matched with **20,276 DSP steps** remaining. The 80-process campaign used **1.649 s CPU**, **1.687 s wall** and **31,092 KiB** maximum child peak RSS.

The feedback-to-copy handoff and stride copy each matched **16/16** captured states and **4,096/4,096** varied states against 11 and 32 JIT steps respectively; copy cases included boundary addresses. **16/16** native-state partial frames matched without candidate JIT, then stopped at `0x60a`. **16/16** mixed full frames matched with **19,588 DSP steps** remaining. The 96-process campaign used **3.091 s CPU**, **3.147 s wall** and **31,068 KiB** maximum child peak RSS.

The copy acknowledgement and mix setup each matched **16/16** saved pairs and **4,096/4,096** variants against four and 15 stepped DSP instructions, respectively. **16/16** native-state partial comparisons matched without candidate DSP steps, stopping at `0x5a9`; **16/16** mixed full frames matched with **19,284 DSP steps** remaining. An initial mix guard accepted only one frame; after 15 safe rejections were inspected, the guard was widened to the observed control range and all passed. The 96-process campaign used **4.189 s CPU**, **4.247 s wall** and **31,088 KiB** maximum child peak RSS.

The mix-loop projection matched **16/16** captured pairs and **4,096/4,096** bounded signed-sample variants against 42 stepped JIT instructions. An extra extreme case passed and one unqualified difference was rejected. **16/16** JIT-free candidate partial comparisons matched the JIT-backed strict reference and stopped at `0x5b1`; **16/16** mixed full frames matched with **18,612 DSP steps** remaining. The 80-process campaign used **2.438 s CPU**, **2.485 s wall** and **30,924 KiB** maximum child peak RSS.

The mix-end dispatch matched **16/16** captured and **4,096/4,096** synthetic states against eight stepped JIT instructions, including both control branches; synthetic validation exposed and fixed a carry-flag mismatch. **16/16** JIT-free partial comparisons matched the reference: 15 stopped at `0x4e2`, one at `0x501`. **16/16** mixed full frames matched with **18,484 DSP steps** remaining. The 80-process campaign used **2.239 s CPU**, **2.275 s wall** and **30,864 KiB** maximum child peak RSS.

The ramp setup and loop each matched **13/13** captured and **3,328/3,328** varied states against the stepped JIT. They cover signed samples and tested increasing/decreasing ±`0x10000` ramps. An initial guard admitted only 5/13 captured entries; trace inspection led to broader tested guards and all 13 then matched. At that stage **16/16** JIT-free partial comparisons matched: 13 stopped after the ramp at `0x4f9`, two at `0x4e2` on other controls and one at `0x501`. **16/16** mixed full frames matched with **17,247 DSP steps** remaining. The 90-process campaign used **3.189 s CPU**, **3.237 s wall** and **31,276 KiB** maximum child peak RSS.

The ramp-to-add handoff matched **13/13** captured and **3,328/3,328** varied states against 10 stepped JIT operations. At that stage **16/16** JIT-free partial comparisons matched: 13 executed the handoff and one native add before stopping at `0x4a6`; two stopped at `0x4e2` and one at `0x501`. **16/16** mixed full frames matched with **17,097 DSP steps** remaining. The 77-process campaign used **2.536 s CPU**, **2.577 s wall** and **31,016 KiB** maximum child peak RSS.

The add continuation and final-add-to-MAC projections each matched **13/13** saved pairs and **3,328/3,328** varied states against stepped JIT. **16/16** native-versus-JIT partial and mixed full-frame comparisons matched; the partial run recorded 52 adds, 39 add continuations and 13 MAC operations. Thirteen frames stopped at `0x49f`, two at `0x4e2`, one at `0x501`; mixed frames still needed **16,729 DSP steps** total. Combined test cost was **3.540 s CPU**, **3.599 s wall** and **31,116 KiB** maximum child peak RSS.

The MAC continuation matched **3,328/3,328** varied states across 13 captured starts. **16/16** native-versus-JIT partial and mixed full frames matched; at that stage strict runs recorded 39 continuations and 52 MAC operations, then stopped 13× at the final `0x49f` exit, 2× at `0x4e2` and 1× at `0x501`. Mixed frames still needed **16,489 DSP steps**. Combined test cost was **1.941 s CPU**, **1.983 s wall** and **30,976 KiB** maximum child peak RSS.

The MAC final exit matched **3,328/3,328** varied states from 13 saved starts against two stepped JIT instructions. **16/16** native-versus-JIT partial and mixed full frames matched, with 13 final calls and **16,457 DSP steps** remaining. At that stage stops were 13×`0x625`, 2×`0x4e2`, 1×`0x501`. Combined test cost was **1.388 s CPU**, **1.430 s wall** and **31,108 KiB** maximum child peak RSS.

The second MAC setup matched **3,328/3,328** varied states from 13 saved starts against 11 stepped JIT instructions. **16/16** JIT-free partial and mixed full frames matched; strict frames recorded 13 setups and 65 MAC calls, then stopped 13× at next return `0x49f`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **16,281 DSP steps**. Combined test cost was **2.828 s CPU**, **2.870 s wall** and **31,124 KiB** maximum child peak RSS.

The nested MAC continuation matched **3,328/3,328** varied states from 13 saved starts against six stepped JIT instructions. **16/16** JIT-free partial and mixed full frames matched; strict frames recorded 13 nested returns and 78 MAC calls, then stopped 13× at the next nested exit `0x49f`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **15,897 DSP steps**. Combined test cost was **1.964 s CPU**, **2.002 s wall** and **31,040 KiB** maximum child peak RSS.

The outer MAC continuation matched **3,328/3,328** varied states from 13 saved starts against eight stepped JIT instructions. Fuzz exposed an incorrect pointer assumption that was corrected. **16/16** JIT-free partial and mixed full frames matched; strict frames recorded 39 outer returns, 52 nested returns and 156 MAC calls, then stopped 13× at the final outer exit `0x49f`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **15,513 DSP steps**. Combined test cost was **2.369 s CPU**, **2.407 s wall** and **31,064 KiB** maximum child peak RSS.

The outer MAC final exit matched **3,328/3,328** varied states from 13 saved starts against three stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; strict frames recorded 13 final exits and 156 MAC calls, then stopped 13× at `0x637`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **15,465 DSP steps**. Combined test cost was **1.515 s CPU**, **1.556 s wall** and **31,092 KiB** maximum child peak RSS.

The three-pointer mix setup and loop each matched **3,328/3,328** varied states from 13 saved starts against five and 64 stepped DSP instructions. **16/16** native-versus-JIT partial and mixed full frames matched; at that stage strict frames recorded 13 setup and 13 loop calls, then stopped 13× at `0x4ad`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **12,313 DSP steps**. Combined test cost was **2.666 s CPU**, **2.716 s wall** and **30,956 KiB** maximum child peak RSS. A follow-up test-only assertion update and rebuild verified 13 varied mixer tests and strict frames; production code was unchanged.

The mix-return handoffs each matched **3,328/3,328** varied states from 13 saved starts against four stepped JIT instructions. **16/16** JIT-free partial and mixed full-frame comparisons matched; at that stage strict runs recorded 13 of each handoff, 26 native mix blocks and 65 add blocks, then stopped 13× at `0x4a6`, 2× at `0x4e2` and 1× at `0x501`. Mixed frames needed **12,185 DSP steps**. Combined test cost was **2.521 s CPU**, **2.568 s wall** and **31,152 KiB** maximum child peak RSS.

The post-mix add returns matched **9,984/9,984** varied states across 13 saved starts and three phases against two, four and three stepped JIT instructions, respectively. **16/16** JIT-free partial and mixed full-frame comparisons matched; strict totals were 39 post-mix returns and 104 add blocks. Stops were 13× next `0x4a6`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **12,041 DSP steps**. Combined test cost was **2.201 s CPU**, **2.241 s wall** and **30,968 KiB** maximum child peak RSS.

The add-to-mix handoff matched **3,328/3,328** varied states from 13 saved starts against six stepped JIT instructions. **16/16** JIT-free partial and mixed full-frame comparisons matched; at that stage strict totals were 13 handoffs and 39 native mix blocks. Stops were 13× `0x4ad`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **11,945 DSP steps**. Combined test cost was **2.018 s CPU**, **2.058 s wall** and **31,232 KiB** maximum child peak RSS.

The mix-to-gain handoff matched **3,328/3,328** varied states from 13 saved starts against four stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; at that stage strict totals were 13 handoffs and 45 gain calls. Stops were 13× `0x498`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **11,881 DSP steps**. Combined test cost was **1.626 s CPU**, **1.672 s wall** and **31,356 KiB** maximum child peak RSS.

The post-mix gain returns matched **6,656/6,656** varied states across 13 saved starts and two phases against four and two stepped JIT instructions. **16/16** JIT-free partial and mixed full frames matched; strict totals were 26 return calls and 71 gain blocks. At that stage stops were 13× next `0x498`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **11,785 DSP steps**. Combined test cost was **1.830 s CPU**, **1.866 s wall** and **31,092 KiB** maximum child peak RSS.

The post-gain add handoffs matched **6,656/6,656** varied states across 13 starts and two phases against four and two stepped JIT instructions. **16/16** JIT-free partial and mixed full frames matched; strict totals were 26 handoffs and 130 add blocks. At that stage stops were 13× next `0x4a6`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **11,689 DSP steps**. Combined test cost was **1.906 s CPU**, **1.953 s wall** and **30,836 KiB** maximum child peak RSS.

The post-gain copy setup and loop each matched **3,328/3,328** varied cases from 13 saved starts against five and 32 stepped DSP instructions. Loop variants included overlap, self-copy and aliases. **16/16** JIT-free partial and mixed full frames matched; at that stage strict totals were 13 setups and 13 copies. Stops were 13× `0x492`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **10,073 DSP steps**. Combined test cost was **2.219 s CPU**, **2.261 s wall** and **31,276 KiB** maximum child peak RSS.

The post-gain copy continuation matched **3,328/3,328** varied cases from 13 saved starts against three stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; at that stage strict totals were 13 handoffs and 26 copies. Stops were 13× next `0x492`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **10,025 DSP steps**. Combined test cost was **1.760 s CPU**, **1.799 s wall** and **31,128 KiB** maximum child peak RSS.

The copy-to-feedback handoff matched **3,328/3,328** varied cases from 13 saved starts against six stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; strict totals were 13 handoffs and 45 native feedback calls. At that stage stops were 13× next `0x792`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **9,929 DSP steps**. Combined test cost was **1.833 s CPU**, **1.871 s wall** and **31,152 KiB** maximum child peak RSS.

The post-copy feedback returns matched **6,656/6,656** varied states across 13 saved starts and two phases against five and nine stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; at that stage strict totals were 26 handoffs and 71 feedback calls. Stops were 13× next `0x792`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **9,705 DSP steps**. Combined test cost was **2.798 s CPU**, **2.846 s wall** and **31,072 KiB** maximum child peak RSS.

The feedback loop returns matched **9,984/9,984** varied states across 13 saved starts and three phases against four, four and three stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; strict totals were 39 loop returns and 97 feedback calls. At that stage stops were 13× `0x697`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **9,529 DSP steps**. Combined test cost was **2.540 s CPU**, **2.576 s wall** and **31,132 KiB** maximum child peak RSS.

The feedback-to-matrix handoff matched **3,328/3,328** varied states from 13 saved starts against seven stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; at that stage strict totals were 13 handoffs and 13 native matrix calls. Stops were 13× `0x6ae`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **9,417 DSP steps**. Combined test cost was **2.055 s CPU**, **2.092 s wall** and **31,104 KiB** maximum child peak RSS.

The later matrix loop returns matched **13,312/13,312** varied states across 13 starts and four phases against two, two, two and one stepped DSP instructions. **16/16** JIT-free partial and mixed full frames matched; strict totals were 52 loop returns and 52 matrix calls. Stops were 13× `0x6af`, 2× `0x4e2`, 1× `0x501`; mixed frames needed **9,305 DSP steps**. Combined test cost was **1.996 s CPU**, **2.036 s wall** and **31,028 KiB** maximum child peak RSS. These costs are not a comparative benchmark; live HLE remains JIT-backed.

## Compact resource reference

These measurements have different scopes and are not interchangeable. The following earlier results are retained for context, not proof of current-head performance:

| Offline test | Median CPU | Sampled process peak RSS | Scope |
| --- | ---: | ---: | --- |
| EP standalone mixer, 256 stereo frames | 2.6056 µs/block | 1,612 KiB | Native-only fixture, five runs; no DSP baseline. |
| GP gain, 16 samples | 0.7893 µs/projection | 1,776 KiB | Native full-state projection, fixed input; no DSP baseline. |
| GP multiply-accumulate, 16 samples | 0.7797 µs/projection | 1,804 KiB | Native full-state projection, fixed input; no DSP baseline. |
| EP verified 64-frame chain | 36.32 µs/frame | 30,004 KiB | Linked replay process, including verification; no DSP execution or baseline. |

A separate synthetic FIFO microbenchmark measured **86.86 → 115.39 ns/write**, an increase of **28.52 ns / 32.83% cost**, with mock dirty marking. It is not an overall emulator or game comparison. See the [overview](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation) for all workloads, earlier results, variations and limitations.
