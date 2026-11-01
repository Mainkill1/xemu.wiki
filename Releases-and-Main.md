# Releases and main
<!-- wiki-review: 2026-11-01; source=b71408480a3a979a9c584663e1d1f400904c8bb7; release-availability=see current summary -->

> Reviewed: **2026-11-01** · Source: [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7) · Availability: current main; release differences are explicit below.

| Identity | Source and availability |
| --- | --- |
| Latest stable checked | [v0.8.136-0-g458730bf5373](https://github.com/Mainkill1/xemu/releases/tag/v0.8.136-0-g458730bf5373), published2026-09-30; source[458730bf](https://github.com/Mainkill1/xemu/tree/458730bf5373f1f0d027450fef7443e3af7a3ae1) |
| Reviewed main | [b7140848](https://github.com/Mainkill1/xemu/tree/b71408480a3a979a9c584663e1d1f400904c8bb7), reviewed2026-11-01; build from this source or verify a matching prerelease |
| September wiki snapshot | [9a58e261](https://github.com/Mainkill1/xemu/tree/9a58e261c0934f756d0e880b35b5361dc6c0d854), dated2026-09-26; [historical status](Development-Status-2026-09-26) |
| October benchmark candidate | ee5ce48b versus instrumented upstream v0.8.136; [campaign identities](Measured-Results) |

## What the stable download includes

The latest stable contains mono one-channel resampling(#182), the DSP-JIT selection default(#183), Shader Browser removal(#268), tracked build versions(#269), PTIMER reconciliation(#267), removal of the issue149 workaround(#265), Def Jam interrupt/control decoupling(#271), and DOT_ZW depth replacement(#264). It also contains the earlier hybrid renderer, shader-cache layers, vertex freshness/version routes and controls discussed in [Implemented](Performance-Implemented).

## What requires later main

Auto-four voice workers(#200), decoded ADPCM cache(#187), descriptor/payload mapping reuse(#190/#275), completion-predicate repair(#305), callback-local CFG_FMT(#191), later GL cubemap/DMA fixes(#256/#298), depth-alias foundations(#282–#289), readiness work(#335/#336) and generated hard-FPU status extraction(#296) are **main only at this review**. [All 43 post-snapshot merges](Current-Change-Register) retain individual links, source and limits. [Stable-to-main comparison](https://github.com/Mainkill1/xemu/compare/458730bf5373f1f0d027450fef7443e3af7a3ae1...b71408480a3a979a9c584663e1d1f400904c8bb7).

An asset, branch or PR title alone does not establish availability. Match the program's version/source identity to the release. Explicit saved settings survive default changes; a fresh default describes a new configuration, not every upgraded profile. Process-startup choices require quitting and restarting xemu, rather than resetting the Xbox.

## Baselines are separate identities

The formal cycle baseline tag `baseline/cycle-01-start` resolves to9f618d6d (documentation alignment). Its accepted product foundation isbd1fecb9, with qualified binary sourcec17591d5. Upstreamv0.8.136 is another comparator used by particular studies. Keep candidate-versus-parent and cumulative-versus-fixed-baseline results distinct. [Baseline selection](https://github.com/Mainkill1/xemu/blob/b71408480a3a979a9c584663e1d1f400904c8bb7/docs/performance/baseline-selection.json).
