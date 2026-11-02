# Debugging Tools and Commands

Use this page to choose a debugging tool. Each linked page explains where to obtain the tool, how to verify the installation, how xemu uses it, how to interpret its output, and what evidence to retain.

Use [Debugging Lag and Hot Paths](Debugging-Lag-and-Hot-Path-Analysis) for the investigation process and [Graphics Transition Debugging Tools](Graphics-Transition-Debugging-Tools) for scene, resource, snapshot, and renderer-transition failures.

## Tool index

| Name | OS | Description / use cases |
| --- | --- | --- |
| [DSP capture, replay and fuzzing](DSP-Capture-Replay-and-Differential-Testing) | Linux, Steam Deck tested; Windows unqualified | Experimental PR #384: production GP/EP state/PCM/I/O comparison, private capture and seeded failure reduction. Not merged or released. |
| [Git](Debugging-Tool-Git) | Windows, Linux, macOS | Identifies the exact source commit and tree, checks for uncommitted changes, and bounds baseline/candidate diffs. |
| [SHA-256 and artifact identity](Debugging-Tool-SHA-256) | Windows, Linux, macOS | Proves byte identity for executables, symbols, traces, configurations, captures, and test media. |
| [Release symbols with objcopy and strip](Debugging-Tool-Release-Symbols) | Windows cross-build, Linux, macOS | Keeps a small optimized executable while retaining matching DWARF for source attribution. |
| [Windows Performance Recorder (WPR)](Debugging-Tool-WPR) | Windows | Records bounded ETW traces containing CPU, scheduling, and optional GPU activity. |
| [Windows Performance Analyzer (WPA)](Debugging-Tool-WPA) | Windows | Interactively isolates processes, threads, hot intervals, waits, ready time, and GPU overlap in ETL traces. |
| [WPAExporter](Debugging-Tool-WPAExporter) | Windows | Exports repeatable, filtered WPA tables from ETL traces for scripted analysis. |
| [xperf](Debugging-Tool-Xperf) | Windows | Performs quick command-line ETL health, sampled CPU, process, and context-switch interrogation. |
| [addr2line](Debugging-Tool-Addr2line) | Windows, Linux, macOS | Resolves optimized machine addresses to functions, source lines, and inline chains using matching symbols. |
| [objdump](Debugging-Tool-Objdump) | Windows, Linux, macOS | Inspects PE/ELF sections, symbols, and generated machine code around a hot address. |
| [Defined-text symbol maps](Debugging-Tool-Defined-Text-Symbol-Maps) | Windows, Linux, macOS | Provides bounded function ownership when full stack or source-line symbolization is unavailable. |
| [ripgrep (rg)](Debugging-Tool-Ripgrep) | Windows, Linux, macOS | Finds definitions, callers, state transitions, diagnostics, and known incomplete paths in the source tree. |
| [PowerShell automation](Debugging-Tool-PowerShell) | Windows, Linux, macOS | Orchestrates Windows GUI runs, process identity, hashing, input, ETW capture, and owned-process cleanup. |
| [Linux perf](Debugging-Tool-Perf) | Linux, Steam Deck | Samples per-thread CPU stacks, separates scheduler run/wait/delay time, and collects hardware counters. |
| [strace](Debugging-Tool-Strace) | Linux, Steam Deck | Finds long futex, polling, sleep, driver `ioctl`, and file-I/O syscalls on a selected thread. |
| [BCC and eBPF](Debugging-Tool-BCC-eBPF) | Linux; optional on Steam Deck | Attributes off-CPU stacks, waking threads, and run-queue delays when perf/strace do not explain a wait. |
| [Perfetto](Debugging-Tool-Perfetto) | Linux, Steam Deck capture; browser/workstation analysis | Combines scheduler events, wakeups, samples, and process/thread identity on one timeline. |
| [Tracy](Debugging-Tool-Tracy) | Instrumented builds on Windows/Linux/macOS | Adds frame-oriented CPU/GPU zones, locks, allocations, and custom xemu phase markers. |
| [RenderDoc](Debugging-Tool-RenderDoc) | Windows, Linux, Android | Captures and replays guest Vulkan/OpenGL frames; inspects draws, resources, pixel history, and pipeline state. |
| [Vulkan validation layers](Debugging-Tool-Vulkan-Validation-Layers) | Windows, Linux, macOS, Android | Detects invalid Vulkan use, object-lifetime errors, and synchronization hazards in diagnostic runs. |
| [xemu cause counters](Debugging-Tool-Xemu-Cause-Counters) | Host-independent analysis | Attributes why a hot framework path repeats without emitting one text log per event. |
| [WPA attribution helpers](Debugging-Tool-WPA-Attribution) | Windows capture; cross-platform analysis | Produces integrity-checked, privacy-minimized ETL exports and bounded timing summaries. |
| [Correctness hash comparison](Debugging-Tool-Correctness-Hashes) | Windows, Linux, macOS | Compares deterministic baseline/candidate results and keeps UNVERIFIED distinct from PASS. |

## Choose by question

| Question | Start with | Continue with |
| --- | --- | --- |
| Which xemu thread owns a lag interval? | [WPR](Debugging-Tool-WPR) | [WPA](Debugging-Tool-WPA) or [xperf](Debugging-Tool-Xperf) |
| Is the thread running, waiting, or ready? | [WPA](Debugging-Tool-WPA) | [WPA attribution helpers](Debugging-Tool-WPA-Attribution) |
| Which Linux/Deck thread owns a lag interval? | [Linux perf](Debugging-Tool-Perf) | [Steam Deck thread diagnosis](Linux-Steam-Deck-Thread-Diagnosis) |
| Is a Linux thread running, blocked, or runnable but delayed? | [`perf sched`](Debugging-Tool-Perf) | [BCC/eBPF](Debugging-Tool-BCC-eBPF) or [Perfetto](Debugging-Tool-Perfetto) |
| Is a Linux thread stuck in a syscall or driver call? | [strace](Debugging-Tool-Strace) | [Perfetto](Debugging-Tool-Perfetto) for cross-thread ordering |
| Does an executing Linux thread suffer cache/branch pressure? | [`perf stat`](Debugging-Tool-Perf) | `perf c2c` only after evidence suggests false sharing |
| Do xemu-specific frame phases need explicit instrumentation? | [Tracy](Debugging-Tool-Tracy) | Validate later with an uninstrumented Release build |
| Which source line owns a sampled address? | [addr2line](Debugging-Tool-Addr2line) | [objdump](Debugging-Tool-Objdump) and [ripgrep](Debugging-Tool-Ripgrep) |
| Which draw or resource first corrupts a frame? | [RenderDoc](Debugging-Tool-RenderDoc) | [Vulkan validation](Debugging-Tool-Vulkan-Validation-Layers) and the graphics-transition guide |
| Why does a framework helper repeat? | [xemu cause counters](Debugging-Tool-Xemu-Cause-Counters) | Exact-source inspection with [ripgrep](Debugging-Tool-Ripgrep) |
| Did candidate output remain equivalent? | [Correctness hashes](Debugging-Tool-Correctness-Hashes) | Visual/gameplay validation for behavior outside the hash contract |
| Does evidence belong to the reviewed build? | [Git](Debugging-Tool-Git) and [SHA-256](Debugging-Tool-SHA-256) | Matching [release symbols](Debugging-Tool-Release-Symbols) |

## Standard investigation flow

```mermaid
flowchart LR
    A[Exact Release executable and symbols] --> B[Bounded capture]
    B --> C[Inspect the correct process, thread, API, and time range]
    C --> D[Resolve addresses and resources]
    D --> E[Inspect exact source and state ownership]
    E --> F[Add one bounded diagnostic if causality is still missing]
    F --> G[Build an uninstrumented candidate]
    G --> H[Correctness and performance validation]
```

1. Record commit, tree, working-tree state, executable hash, symbol hash, tool versions, configuration, renderer, GPU, and driver.
2. Start capture before the controlled action, then report only the explicit measurement interval.
3. Verify that the capture contains the intended workload. A file existing does not prove correct admission.
4. Use the least invasive tool that answers the unresolved question.
5. Remove diagnostic timing from acceptance evidence. Validate the final change in an optimized, uninstrumented build.

## Linux and Steam Deck tool policy

Start with tools already present on the checked SteamOS appliance: **perf and strace**. Add **BCC/eBPF** only for unresolved blocked/waker stacks, **Perfetto** only when a unified timeline is required, and **Tracy** only when kernel/system tracing cannot express an xemu-specific phase.

Hotspot is documented as an optional GUI for `perf.data`; bpftrace is an optional custom-probe layer on the BCC page. They do not need separate default workflows. `uftrace`, `rr`, GDB, TSan, and Helgrind are deliberately excluded from this performance set because they duplicate the selected tools or answer a different correctness question.

## Evidence rules

- A source commit does not identify a binary. Record executable and symbol hashes.
- A profiler identifies where time or samples appeared; it does not prove root cause or removable cost.
- Temporal GPU/CPU overlap does not prove a dependency.
- A source match does not prove that code executed.
- A hash PASS proves only the hashed contract. `UNVERIFIED` is not PASS.
- Display-write cadence is a guest-progress proxy, not rendered or monitor-present FPS.
- Keep diagnostic logging, validation, and tracing disabled during ordinary performance acceptance unless that run is explicitly measuring their cost.
- Preserve failed admission, dropped events, incomplete exports, abnormal termination, and unfavorable results instead of relabeling them as passes.

## Scenario guides

- [Debugging Lag and Hot Paths](Debugging-Lag-and-Hot-Path-Analysis)
- [Steam Deck and Linux Thread Diagnosis](Linux-Steam-Deck-Thread-Diagnosis)
- [Graphics Transition Debugging Tools](Graphics-Transition-Debugging-Tools)
- [Performance Methodology](Performance-Methodology)
- [Performance Research Test Protocol](Performance-Research-Test-Protocol)
- [PGR2 Race-to-Menu Corruption Lessons](PGR2-Race-to-Menu-Corruption-Lessons)
- [Pull Request Lessons](Pull-Request-Lessons)
