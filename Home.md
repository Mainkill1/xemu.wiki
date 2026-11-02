# xemu: current features and engineering reference
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> Reviewed: **2026-11-01** · Source: [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) · Availability: current main; release differences are explicit below.

Start here to see what this fork contains, how to use it, and what the recorded results establish.

| Need | Start here |
| --- | --- |
| Which download contains a feature? | [Latest stable versus main](Releases-and-Main) |
| What exists now, and why? | [Current status](Current-Status) · [Implemented mechanisms](Performance-Implemented) |
| How do I configure it? | [Performance controls and defaults](Using-Performance-Controls) |
| What improved or regressed? | [Measured results and limitations](Measured-Results) |
| What changed since September? | [Complete current change register](Current-Change-Register) |
| What remains experimental or removed? | [Research and retired work](Research-and-Retired-Work) |
| How does xemu work? | [Architecture](Architecture) · [System](System-Architecture) · [Graphics](NV2A-Graphics-Architecture) · [Audio](MCPX-APU-and-Audio) · [CPU](CPU-and-vCPU-Execution) |
| How do I investigate or contribute? | [Development](Development) · [Methodology](Performance-Methodology) · [Upstream work](Upstream-Work-In-Need) |
| How do I test GP/EP processing offline? | [Experimental DSP capture, replay and fuzzing tools](DSP-Capture-Replay-and-Differential-Testing) (PR #384; not merged) |
| Is there executable proof for starting HLE work? | [Public DSP XISO, 100 replays and native arithmetic comparison](HLE-Readiness-and-Public-DSP-XISO-Proof) (experimental branches) |
| Can DSP and native candidates be compared concurrently? | [Live shadow coverage, fallback/fault controls and OpenAL loopback](DSP-HLE-Shadow-Mode-and-OpenAL-Evaluation) (experimental branches) |
| Which fork changes are worth offering upstream? | [Contribution candidates: PR, summary and measured benefits](Upstream-Contribution-Candidates) |

The latest stable checked is **v0.8.136-0-g458730bf5373**, published September 30. November main contains later audio, depth foundations, testing and CPU work; these are not automatically present in that download. [Release details](Releases-and-Main).

Implementation is valuable for correctness, reliability, compatibility and diagnosis as well as speed. Measured gains belong to their exact builds and scenes. The October comparison includes a substantial Windows PGR2 gain **and a Deck PGR2 regression**; it does not benchmark November main. [Read the complete outcome](Measured-Results).

## History and specialist reference

Keep the dated [September 26 status](Development-Status-2026-09-26), [PR lessons](Pull-Request-Lessons), [hardware observations](Hardware-Oddities) and [fidelity boundaries](Hardware-Fidelity-and-Emulation-Boundaries) for their original evidence and reasoning. Their old recommendations do not override the current register. [Wiki maintenance and publication](Wiki-Maintenance) describes how current pages are reviewed.
