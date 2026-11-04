# DSP capture, replay and differential testing
<!-- wiki-review: 2026-11-02; source=8f51d2373a178e92610bb1e7ebaf31c92caa2cdc; release-availability=experimental PR branch only -->

> Reviewed: **2026-11-02** · Source: [8f51d237](https://github.com/Mainkill1/xemu/tree/8f51d2373a178e92610bb1e7ebaf31c92caa2cdc) · Availability: [PR #384](https://github.com/Mainkill1/xemu/pull/384), **HOLD**, ready for review. These tools are not merged into main or included in a released download.

[Issue #383](https://github.com/Mainkill1/xemu/issues/383) tracks a standalone MCPX GP/EP capture/replay kit. The current branch can run production DSP routines in a headless worker, compare checkpoints, PCM and ordered transfers, and reduce certain seeded failures without booting a game for each test. Capture requires the emulator; replay and synthetic comparisons run separately.

The [source manual](https://github.com/Mainkill1/xemu/blob/8f51d2373a178e92610bb1e7ebaf31c92caa2cdc/tests/xbox/mcpx-apu/DSP-REPLAY.md) is the detailed format/CLI reference. HLE implementation is follow-on work. [A/V synchronization #382](https://github.com/Mainkill1/xemu/issues/382) has separate guest-clock and host-output tests.

## Available abilities

The follow-on [HLE readiness and public XISO proof](HLE-Readiness-and-Public-DSP-XISO-Proof) demonstrates guest GP/DMA input/output validation, 100 isolated replays, three isolated native gain routes and intentional mismatch detection. [#385](https://github.com/Mainkill1/xemu/pull/385) adds exact-program capture selection for that workload; [xemu-perf-tests #69](https://github.com/Mainkill1/xemu-perf-tests/pull/69) contains its public source. Live game routing remains unqualified.

[Concurrent DSP shadow and OpenAL evaluation](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation) documents the subsequent private-worker implementation, route coverage, partial fallback, candidate-only fault detection and isolated OpenAL gain parity. These remain experimental follow-on branches with DSP authority preserved.

| Tool / mechanism | Current scope |
| --- | --- |
| Native checkpoints | Separate JIT and interpreter state; export avoids peripheral reads with side effects; restore invalidates instruction caches |
| Opt-in recorder | APU-owned boundaries, preallocated bounded ring, separate writer, exclusive private file, drop/loss accounting |
| XCR1 v3 stream | Checksummed metadata and frame records; xemu commit/version, timestamp and fallback DSP archive identity |
| `dsp_capture_stream.py` | Inspect bounded structure, hashes, footer, frame flags and mapping observations |
| `dsp_capture_reconstruct.py` | Build private RAM/transcript replay inputs, known-byte bitmap and per-frame expected checkpoints |
| `dsp-replay.py` + `dsp-replay-worker` | Timed production-core, GP/EP frame/sequence, mapped-trace and synthetic engine comparison |
| `dsp-boundary-fuzz.py` | Seeded mapped scratch/FIFO scenarios, failure preservation, reduction and replay |
| `dsp-engine-fuzz.py` | JIT/interpreter comparisons for scratch, FIFO and EP-sink programs; reduction and replay |
| `dsp_corpus.py` | Preliminary metadata/payload hash admission; INTEGRITY_PASS does not perform replay or seal a corpus |
| `dsp_upstream_goldens.py` | Separate pinned upstream step/block silicon-golden checks; shipping DSP backend is not upgraded |

## Build and smoke tests

Use a separate checkout so the experimental branch does not replace a normal installation. Install the repository's usual Linux build dependencies first.

```sh
git clone --branch issue383-dsp-capture-replay https://github.com/Mainkill1/xemu.git xemu-dsp-tests
cd xemu-dsp-tests
git rev-parse HEAD
./configure --target-list=i386-softmmu --disable-werror --extra-cflags=-DXBOX=1
./build/pyvenv/bin/meson configure build -Dxemu_dsp_capture=true
ninja -C build qemu-system-i386 dsp-replay-worker
./build/pyvenv/bin/meson test -C build '*dsp*' --print-errorlogs
```

Record the actual commit and executable SHA-256. This page describes the pinned revision above; later branch changes need their own evidence. The recorder option defaults false. Replay helpers are developer test targets.

## Compare production engines without a game boot

```sh
python3 tests/xbox/mcpx-apu/dsp-replay.py verify-engines \
  --worker build/dsp-replay-worker --fixture scratch \
  --frames 9 --value 0x800000 --signal deterministic-noise --repeat 100
```

Supported fixtures are `scratch`, `fifo`, and `ep-sink`. Signals are `impulse`, `silence`, `alternating`, `ramp`, `left`, `right`, `extremes`, `near-zero`, `deterministic-noise`, and `swept-sine`. EP-sink disables GP and accepts only impulse selection. The noise and sine patterns use deterministic integer generation.

Default reference/candidate are JIT/interpreter. Select `--reference jit --candidate jit` or the corresponding interpreter pair for same-engine checks. Only supported fixed programs are compared; arbitrary backend snapshots cannot be translated between engines.

## Seeded campaigns and injected failures

Choose new output directories; existing files are never overwritten.

```sh
python3 tests/xbox/mcpx-apu/dsp-engine-fuzz.py run \
  --worker build/dsp-replay-worker --seed 89 --count 150 --output engine-results
python3 tests/xbox/mcpx-apu/dsp-boundary-fuzz.py run \
  --worker build/dsp-replay-worker --seed 47 --count 24 --output boundary-results
```

Reports include requested/attempted/completed work, per-status counts, coverage and executable/tool identities. Engine campaigns vary 24-bit values, signal patterns and 1/8/9/128/1024-subframe lengths. Boundary campaigns exercise the declared mapped scratch/FIFO model. Counts do not imply complete MCPX coverage.

To demonstrate failure detection and reduction:

```sh
python3 tests/xbox/mcpx-apu/dsp-engine-fuzz.py run \
  --worker build/dsp-replay-worker --seed 89 --count 1 \
  --inject-fault --output injected-failure
python3 tests/xbox/mcpx-apu/dsp-engine-fuzz.py replay \
  --worker build/dsp-replay-worker --case injected-failure/minimized.json
```

Both commands are expected to exit nonzero and report the injected mismatch. The reducer retains the failure location while trying shorter sequences, simpler values and impulse input. Replay checks recorded worker/wrapper/runner hashes. Cancellation and missing context remain nonpasses. POSIX resource limits and process timeouts are implemented; Windows execution remains unqualified.

## Record a bounded private game sequence

Enable the JIT in the emulator settings, configure the intended DSP mode, and launch the capture-enabled binary with your usual local firmware, disk and game settings:

```sh
XEMU_DSP_CAPTURE_PATH=/path/to/new-private-capture.xcr \
XEMU_DSP_CAPTURE_FRAMES=8 \
XEMU_DSP_CAPTURE_SKIP_FRAMES=25000 \
./build/qemu-system-i386
```

The frame count is 1–1024 (default 32); skip is 0–1,000,000 subframes. The file must not exist. The writer creates owner-only output and finishes the bounded capture while emulation continues. Shut down normally before inspecting the final footer. Proprietary microcode, audio and guest data stay in private storage.

```sh
python3 tests/xbox/mcpx-apu/dsp_capture_stream.py /path/to/new-private-capture.xcr
python3 tests/xbox/mcpx-apu/dsp_capture_reconstruct.py \
  /path/to/new-private-capture.xcr --ram-size 67108864 --output private-replay-inputs
```

A structurally valid capture still reports INCOMPLETE and exits nonzero. Reconstruction can create inputs while retaining that status. Unknown RAM is initialized to zero, with a bitmap recording what was observed; that is an explicit model assumption. Version 1 requires an explicit legacy opt-in. Non-RAM descriptors, lost frames and missing mapping markers prevent plain-RAM reconstruction.

For replay, the documented `verify-mapped-trace` interface consumes the generated GP/EP initial/expected states, mixbins, prior/expected PCM, APU registers, RAM, control and events files. Supply both `--gp-frame-states` and `--ep-frame-states` to compare every boundary; the source manual lists every required flag and size. Use `--repeat 100` for the repeatability check.

## Interpreting results and current evidence

BASELINE_MATCH means equality within the selected emulator fixture and observation contract. INTEGRITY_PASS means hashes pass preliminary admission. Neither establishes hardware authority. MISMATCH, NONDETERMINISTIC, TIMEOUT, CRASH, INVALID, INCOMPLETE, UNSUPPORTED and INCONCLUSIVE must remain visible in evidence.

| Recorded check on November 2 | Observed result |
| --- | --- |
| Focused DSP suites after new-file formatting | 11/11 in capture-enabled and default/system-DSP builds |
| Earlier seed-89 engine campaign | 150/150 matches, 92 input tuples, ten signals, zero nonpasses |
| Private Deck v3 capture | 8 frames, 1,477 events, no reported drops/losses |
| Private modeled Deck replay | 100/100 matches; unknown RAM zero-filled |
| Deck noise/sine checks | Nine-subframe scratch noise and FIFO sweep matched |
| Independent pinned upstream ISA harness | Historical step and block each 562/562 |
| Hosted campaigns / performance qualification | Not yet verified / not measured |

Full historical hashes and limitations are in the pinned source manual and PR description. The private capture observed 28,528 bytes and left 67,080,336 RAM bytes unknown; title/scene provenance was not retained publicly and dummy audio was used. Source formatting was followed by fresh focused tests; earlier Deck/campaign binary hashes remain historical.

The issue remains open for public immutable corpus sealing, complete external context and provenance, reset/reload/overlay/IRQ and persistent-state mutations, 10k CI/100k nightly campaigns, Windows/full sanitizer coverage and runtime/XISO/game/audio regression qualification. APU register arrays and concurrent RAM/mappings are not captured as one coherent snapshot. No game performance or audio-device result follows from these checks.

## Related work

[#377](https://github.com/Mainkill1/xemu/pull/377) repairs legacy migration export. [#378](https://github.com/Mainkill1/xemu/pull/378) is the earlier single-GP replay prototype. The new kit overlaps checkpoint/replay concepts and expands GP/EP sequencing, asynchronous recording and engine comparisons; reconcile interfaces during review. [Audio architecture](MCPX-APU-and-Audio) and [development methodology](Development) provide context.


## Leads from the DSP56300 corpus

A local, unverified third-party EP investigation suggests useful **offline test targets** beyond the current stereo replay coverage:

| Test target | What to compare |
| --- | --- |
| Channel routing and downmix | Isolated front, center, surround and LFE inputs; channel order, output PCM and persistent filter state across blocks. |
| Encoded output | Six consecutive blocks, FIFO bytes and positions, frame boundaries and padding; check independently with an AC-3 decoder. |
| Dynamic overlays and DMA | Program replacement, cache invalidation, descriptor ordering, memory writes and reset/interrupt behavior. |

The report describes one firmware image and a different xemu branch; its commands, channel assignments and claimed results need reproduction before use as hardware facts. Its tracer uses modified behavior and enlarged cycle budgets, and no independent output validation or CPU/memory comparison accompanies the archive. Its claimed EP interrupt gating does not match this branch's shared peripheral handler. The report's proposed DMA zero-source address is a test hypothesis: the current DMA implementation rejects that address, but the archive alone does not establish hardware semantics. DSP56367 manual excerpts are background, not proof that every peripheral exists in the Xbox MCPX.

Do not publish firmware, private game data or the report's disassembly. Obtain a legally available test input and independently validate the oracle before adding those cases. Existing replay matches do not establish Dolby or 5.1 correctness.
