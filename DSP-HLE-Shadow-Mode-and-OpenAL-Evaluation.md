# DSP HLE shadow mode and OpenAL evaluation
<!-- wiki-review: 2026-11-02; source=c127c00d70e1b755bd9dbad44be8317fb2d82f1d; release-availability=experimental PR branches only -->

The public DSP test now runs native gain candidates alongside the original
emulated DSP frame, compares their outputs, and records native/fallback coverage.
On Steam Deck all three routes matched **192/192 words**. A deliberately corrupted
candidate produced one detected mismatch while the guest's GP and DMA checks
still passed. OpenAL Soft loopback separately matched the same 192 outputs on
both the Deck and cloud host.

This establishes a working development process for gradually testing HLE.
The DSP still owns every live output and side effect. These synthetic gains
are not measured expensive game routes, and no game HLE or performance
qualification follows from this result.

Reviewed November 2, 2026. Experimental, ready-for-review branches, all HOLD:

| Layer | Review home | Candidate |
| --- | --- | --- |
| Concurrent emulator shadow | [xemu #386](https://github.com/Mainkill1/xemu/pull/386), depends on #385/#384 | `c127c00d70e1b755bd9dbad44be8317fb2d82f1d` |
| Host validation and controls | [test #71](https://github.com/Mainkill1/xemu-perf-tests/pull/71), depends on #69 | `ba7fb5e6599568ad468e0f79a614efcaa646ca6d` |
| Isolated OpenAL probe | [test #70](https://github.com/Mainkill1/xemu-perf-tests/pull/70), depends on #69 | `5b26766b7c76e115048475deeb22241f51bce346` |

The owning [emulator PR](https://github.com/Mainkill1/xemu/pull/386) retains
the consolidated campaign evidence. The earlier [public XISO proof](HLE-Readiness-and-Public-DSP-XISO-Proof)
documents the guest, capture and 100 isolated replays. The [capture/replay guide](DSP-Capture-Replay-and-Differential-Testing)
covers the underlying tools. These abilities are not merged or released.

## Live shadow flow

```text
BEFORE
real GP/EP frame → live DSP/DMA outputs → later isolated native comparison

AFTER
enabled GP + exact complete program + admitted entry state?
  no  → original GP/EP only
  yes → copy 64 inputs → precreated worker → private selected gain outputs ─┐
        original GP/EP once → authoritative live DSP/DMA outputs ──────────┤
        join worker → compare 192 route words → counters and verdict
        pause/idle → snapshot → host independently validates coverage

No native result is committed to the DSP, guest RAM, DMA or FIFOs.
```

Full-image identity covers all 4096 program words. Admission also checks GP
enabled, PC zero and unset completion marker; the known program initializes
its arithmetic mode. Unknown programs/states continue through DSP execution.
The worker uses copied inputs and private outputs, calls no APU/DMA APIs, and
is joined before the owner compares results. Scheduling determines actual
overlap; this does not prove simultaneous execution on separate CPU cores.

Mask bits select candidate gain routes. A disabled candidate records one
fallback per admitted job while the original DSP still computes the live
result. This is shadow selection, not switching live authority between engines.
Each eligible frame has three 64-word routes: +1/2, -1/2 and +1/4, with Q23
floor rounding. Zero native comparisons cannot be reported as success.

## Measured coverage and negative controls

Steam Deck AMD Custom APU 0405, SteamOS, OpenGL, full DSP/JIT, dummy audio.
The unchanged public XISO validates preserved inputs, all 192 GP output words,
and all 192 external scratch-DMA words. Monitor PCM is silent: these tests
validate arithmetic memory/DMA results, not audible output or A/V sync.

| Mode | Half match/compare | Inverted half | Quarter | Fallback calls | Guest | Host result |
| --- | --- | --- | --- | --- | --- | --- |
| Full mask 7 | 64/64 | 64/64 | 64/64 | 0 | PASS | PASS |
| Partial mask 5 | 64/64 | 0/0 | 64/64 | 1 | PASS | PASS |
| Fault word 65 | 64/64 | 63/64 | 64/64 | 0 | PASS | MISMATCH; exit 1 |
| Mask 0 | 0/0 | 0/0 | 0/0 | 3 | PASS | NO_COMPARISONS; exit 1 |
| Shadow off | N/A | N/A | N/A | N/A | PASS | PASS |

Each shadow run admitted one job. The injected difference was inverted-half
sample 1: DSP `ffffff`, candidate `fffffe`. All shadow records report
`authoritative=dsp` and `live_native_commits=0`.

The full run recorded native leaf wall times of 990, 970 and 950 ns; the original
whole GP/EP frame recorded 26,304,325 ns. These scopes differ, include first-use
effects, and lack balanced repetitions: **do not divide them into a speedup**.
Individual before/after performance timings are NOT COMPARABLE; no percentage
improvement is established. Game cadence, tails, CPU and resource tests remain
required before integration.

Fresh focused checks: 11/11 emulator DSP targets; 32 replay/DMA subtests,
including four shadow cases; 5/5 host/native tests; 2/2 OpenAL tests without
skips. Independent review found no blocking worker/lifetime/OpenAL defect.
It identified host fault-observation and inherited-environment gaps; both
were repaired and rechecked. All retained raw shadow records pass the final
host parser. The first live candidate lacked stats because QMP quit did not
unrealize the device; that run remains INCOMPLETE. Reporting now occurs at a
paused, idle APU boundary, with final validated snapshots used by the host.

## Run the shadow proof

Build xemu branch `test/dsp-gain-shadow` with `-Dxemu_dsp_capture=true`.
Use test branch `test/dsp-shadow-runner`; build the existing public fixture
using the [fixture README](https://github.com/Mainkill1/xemu-perf-tests/blob/ba7fb5e6599568ad468e0f79a614efcaa646ca6d/tools/dsp-io-proof/README.md).

```sh
cd xemu-perf-tests/tools/dsp-io-proof
python3 test_native.py
python3 run_guest.py --emulator /path/to/shadow-xemu \
  --iso "$PWD/dsp-io-proof.iso" --program-header "$PWD/program.h" \
  --config /path/to/xemu.toml --output /path/to/new-full --shadow
```

Repeat with distinct output directories and `--shadow-routes 5`,
`--shadow-fault 65`, or `--shadow-routes 0`. The latter two deliberately return
nonzero. Omit `--shadow` for the off control. The runner clears inherited
experiment controls before applying CLI options. Optional `--capture` uses
the exact-program recorder trigger from #385.

`report.json` retains `guest_status` separately from the final campaign
`status`, full input/output arrays, program identity, executable hash and
shadow counters. Every snapshot must be internally consistent and coverage
must never decrease. A selected injected fault must mismatch every admitted
job; merely echoing the configured index is insufficient.

Historical XISO SHA-256: `9353253e7c466b5fa830bdef8cfaa50e457a10230efcb713c8bb275db005bf10`.
Program: `41a14ad0eff5ce00e45fb73c81f497d1d1056bf1ffc6301b91b1d78d5663778a`.
Tested emulator ELF: `d60f224695e5b09c1d47eaa2a0e063541bfd2a0d82ade9a44896ee0698d99099`.
It was built after the source fix before recording commit `c127c00d`; runtime
source matches that commit, with generated version metadata from the prior
head/local changes. The live runner was `63b0f09`; final `ba7fb5e` adds parser
tests and the reviewed admission/environment repairs, with retained records
revalidated. Rebuilding ISO/ELF files can change hashes; record actual artifacts.

## OpenAL: useful candidate path, more contracts needed

OpenAL Soft's [loopback API](https://openal-soft.org/openal-extensions/SOFT_loopback.txt)
renders a caller-chosen number of samples into memory without sending them
to an audio device. That fits a private-buffer candidate for this comparison
process. It does not define arbitrary MCPX program, register or I/O semantics.

The independently written [probe and instructions](https://github.com/Mainkill1/xemu-perf-tests/blob/5b26766b7c76e115048475deeb22241f51bce346/tools/dsp-io-proof/OPENAL.md)
use 48 kHz stereo float32, direct channels, disabled limiter and HRTF where
available. Actual format/processing state and API errors are checked. Fresh
contexts render each 64-word route; the right channel stays zero. The
inverted route explicitly negates input before applying OpenAL's nonnegative
gain. Float output is floored back to Q23 for exact comparison.

| Host/library | Half | Inverted-half wrapper | Quarter | Right-channel nonzero |
| --- | --- | --- | --- | --- |
| Cloud/OpenAL Soft 1.24.2 | 64/64 | 64/64 | 64/64 | 0 |
| Deck/OpenAL Soft 1.24.3 | 64/64 | 64/64 | 64/64 | 0 |

Deck render-call wall times were 15,460 / 12,250 / 10,580 ns, single calls
with no balanced timing comparison. They are diagnostics, not speedup evidence.
The probe records loaded library hashes in the campaign manifest. It opens no
playback device, and xemu's existing SDL output path is unchanged.

```sh
# From test/openal-loopback-probe, against a passing public guest report:
python3 openal_loopback_probe.py --guest-report /path/to/new-full/report.json
python3 test_openal_loopback.py
```

The next useful OpenAL experiment needs a specific real effect contract and
stateful test vectors. Xbox coefficients, saturation/rounding, reverb tails,
resampling and external side effects are unqualified. OpenAL's
[resamplers are implementation-defined](https://openal-soft.org/openal-extensions/SOFT_source_resampler.txt);
generic API support cannot establish Xbox numeric parity. The
[limiter](https://openal-soft.org/openal-extensions/SOFT_output_limiter.txt)
and [HRTF](https://openal-soft.org/openal-extensions/SOFT_HRTF.txt) specifications
explain controls that must be pinned during comparison.

For gradual adoption: profile a real route, define its exact identity and
state/I/O contract, compare it in private shadow storage, prove unsupported
fallback and continuation, then qualify audio and overall game/resource cost.
Only a separately reviewed serving path may commit native outputs. Existing
filter prototypes [#379](https://github.com/Mainkill1/xemu/pull/379)/[#380](https://github.com/Mainkill1/xemu/pull/380)
are not qualified by this different public gain program. Broader test-kit
closure remains [#383](https://github.com/Mainkill1/xemu/issues/383), and A/V
synchronization remains [#382](https://github.com/Mainkill1/xemu/issues/382).
