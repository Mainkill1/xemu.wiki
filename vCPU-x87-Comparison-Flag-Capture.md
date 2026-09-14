# x87 Comparison Flag Capture

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Instruction-selection optimization  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-validated code-generation candidate; not implemented or benchmarked.
>
> **Mechanism class:** Host instruction-selection optimization — **not a shortcut**.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Primary files:** `tcg/i386/tcg-target.c.inc`, `target/i386/ops_fpu.h`.

## Why this is not a shortcut

The proposal changes how the same host flags are captured after a native floating-point comparison. It does not bypass a general emulation route based on an assumption, retained state, or compatibility policy.

It is a focused backend micro-optimization and belongs in the broader [[Performance Optimization Catalog|Performance-Optimization-Catalog]].

## Current source behavior

The x86 TCG backend emits the hard-FPU comparison operation approximately as:

```asm
comiss/comisd sourceA, sourceB
pushf
pop    result_register
```

The x87 comparison consumer then retains only three flags:

```c
res &= 0x45;  /* CF, PF, ZF */
res <<= 8;    /* map into guest C0/C2/C3 status positions */
```

Most of the captured host flags are discarded.

```mermaid
flowchart LR
    A[COMISS/COMISD] --> B[PUSHF to stack]
    B --> C[POP full flags into GPR]
    C --> D[Mask 0x45]
    D --> E[Shift into guest x87 status]
```

## Candidate sequences

### LAHF candidate

```asm
comisd xmmA, xmmB
lahf
movzx  result, ah
and    result, 0x45
```

`LAHF` captures the low status flags containing CF, PF, and ZF, but forces use of AH/RAX and may create extra moves, partial-register dependencies, or allocator constraints.

### SETcc candidate

```text
SETB  -> CF
SETP  -> PF
SETE  -> ZF
combine into 0x45 layout
```

This avoids stack traffic and AH but may require more instructions and temporaries.

### Existing PUSHF/POP

The current route remains the reference. Modern cores may handle the pair efficiently enough that a replacement does not win after register-allocation effects.

## Why it may help

Potentially removed work:

- store/load through the architectural stack pointer;
- full-flags capture when only three bits are needed;
- stack-engine or dependency cost around `PUSHF`/`POP`;
- code-size or scheduling constraints of the current pair.

Potentially added work:

- forced RAX/AH allocation;
- moves to/from the desired result register;
- partial-register merging concerns;
- several `SETcc` instructions and bit assembly;
- additional spills under register pressure.

This is why source instruction count alone cannot select the winner.

## Code and ownership map

| Area | Role |
| --- | --- |
| `tcg/i386/tcg-target.c.inc::OP_f32_f64(com)` | Emits comparison and flags capture |
| `target/i386/ops_fpu.h::gen_fcom_*()` | Masks `0x45` and maps flags to guest x87 status |
| TCG register allocator | Determines RAX/result-register moves and spills |
| host capability setup | Determines whether LAHF is admitted in the active mode |

## Correctness contract

For ordered greater-than, less-than, equal, and unordered comparisons, the candidate must produce the same three-bit mapping as the reference:

| Relation | ZF | PF | CF | Guest result |
| --- | ---: | ---: | ---: | --- |
| greater | 0 | 0 | 0 | C3/C2/C0 = 000 |
| less | 0 | 0 | 1 | 001 |
| equal | 1 | 0 | 0 | 100 |
| unordered | 1 | 1 | 1 | 111 |

Also test:

- positive/negative zero;
- infinities;
- quiet and signaling NaNs where supported by the current hard-FPU contract;
- single and double precision;
- destination register aliases and high register pressure;
- surrounding code that uses RAX/AH;
- exception/status behavior retained by the current comparison route.

## Evidence required

| Counter/measurement | Purpose |
| --- | --- |
| dynamic hard-FPU comparison count | Reachability |
| hot guest PCs/blocks | Concentration |
| current vs candidate code bytes | Code-size effect |
| spills/reloads and forced moves | Allocator cost |
| stack-memory operations | Work removed |
| host sample weight | Runtime cost |
| exact guest status mismatches | Correctness |

Create a small generated-code benchmark with the same allocator constraints as TCG. A standalone hand-written instruction loop may hide the RAX pressure that determines the actual result.

## Expected useful signature

```text
comparisons execute frequently
candidate captures 0x45 exactly
stack flag round-trip disappears
additional RAX/temporary spills remain lower than removed cost
fixed guest work improves repeatably
```

## Failure modes

- Assuming fewer source instructions means faster generated code.
- Ignoring LAHF availability/capability handling in 64-bit mode.
- Forcing RAX and increasing spills in hot blocks.
- Creating partial-register stalls or extra zero-extension work.
- Mishandling unordered NaN comparisons.
- Measuring only a synthetic loop without TCG register pressure.
- Giving this micro-optimization priority over helper/conversion paths without dynamic evidence.

## Qualification plan

1. Count dynamic hard-FPU comparisons and identify hot blocks.
2. Generate current, LAHF, and SETcc variants under realistic register pressure.
3. Compare exact guest status bits across ordered/unordered inputs.
4. Inspect code size, moves, spills, and host samples.
5. Run Release ABBA/BAAB on a workload with verified reachability.
6. Retain the current PUSHF/POP route if the result is neutral or host-dependent.

## Related pages

- [[vCPU Shortcut Candidates|vCPU-Shortcut-Candidates]]
- [[Windows XMM Register Budget|vCPU-Windows-XMM-Register-Budget]]
- [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]]
- [[Performance Optimization Catalog|Performance-Optimization-Catalog]]
