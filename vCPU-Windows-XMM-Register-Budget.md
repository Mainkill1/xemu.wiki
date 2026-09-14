# Windows XMM Register Budget

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Backend optimization  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-validated backend optimization candidate; not implemented or benchmarked.
>
> **Mechanism class:** Register-allocation and JIT-boundary policy — **not a shortcut**.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Primary file:** `tcg/i386/tcg-target.c.inc`.

## Why this is not a shortcut

The proposal does not bypass a maintained general emulation route under a narrow assumption. It expands the host register resources available to the normal TCG allocator by paying save/restore cost at the C-to-JIT boundary.

It belongs in the [[Performance Optimization Catalog|Performance-Optimization-Catalog]], not the shortcut-only list.

## Current Win64 constraint

The x86-64 allocation order exposes XMM0 through XMM5 on Windows. `XMM5` is reserved as `TCG_TMP_VEC`. Initialization explicitly reserves XMM6 through XMM15 because they are ABI-preserved registers and the current JIT entry/exit path does not save them.

The practical normal allocation budget is therefore:

```text
XMM0–XMM4: normal vector/FP allocation
XMM5: TCG temporary
XMM6–XMM15: reserved on Win64
```

The source contains an early comment calling XMM6–XMM15 caller-saved, but the later reservation comment describes the actual condition: they are call-saved/nonvolatile and xemu does not preserve them.

## Proposed backend experiment

Save a deliberately small selected set at the C-to-JIT boundary, expose those registers to the allocator, and restore them on every exit:

```mermaid
flowchart TD
    A[C code enters translated execution] --> B[Allocate enlarged JIT frame]
    B --> C[Save selected nonvolatile XMM registers]
    C --> D[Run chained translated blocks with larger register budget]
    D --> E{Exit to C/main loop/exception?}
    E --> F[Restore saved registers]
    F --> G[Release frame and return]
```

Illustrative boundary:

```asm
sub    rsp, enlarged_frame
movdqu [rsp + save_xmm6], xmm6
movdqu [rsp + save_xmm7], xmm7
; execute translated blocks
movdqu xmm6, [rsp + save_xmm6]
movdqu xmm7, [rsp + save_xmm7]
add    rsp, enlarged_frame
ret
```

Start with XMM6/XMM7 or another small subset. Do not expose XMM6–XMM15 all at once before measuring marginal spill reduction.

## Why it may help

Potential beneficiaries include:

- the hard-x87 path retaining multiple stack values;
- direct SSE arithmetic experiments;
- vectorized TCG operations;
- blocks with several simultaneously live scalar/vector temporaries;
- helper-adjacent code where nonvolatile low-128-bit values can survive C calls.

The trade is:

```text
save/restore bytes and instructions per C-to-JIT entry/exit
versus
dynamic spill/reload traffic avoided inside translated execution
```

Long chained runs may benefit. Workloads that repeatedly leave translated execution may lose.

## Important ABI and allocator boundaries

- XMM6–XMM15 low 128 bits are nonvolatile under Win64 and must be preserved for the C caller.
- Upper YMM/ZMM state has different volatility/ABI behavior; do not automatically allocate 256-bit values to newly exposed registers.
- Every normal and exceptional JIT exit must restore the saved state.
- Helper calls, signal/exception unwinding, long exits, and generated epilogues must agree on frame layout.
- Debug/unwind metadata must continue to describe the prologue/epilogue correctly where required.
- `TCG_TMP_VEC` remains reserved unless a separate design changes it.
- Global call-clobber declarations must match what helpers and the platform ABI actually preserve.

## Code and ownership map

| Area | Role |
| --- | --- |
| `tcg_target_reg_alloc_order[]` | Registers considered by normal allocation |
| `TCG_TMP_VEC` | Current XMM5 reservation |
| `tcg_target_init()` reserved-register setup | Reserves XMM6–XMM15 on Win64 |
| `tcg_target_qemu_prologue()` and return paths | C-to-JIT save/restore seam |
| TCG register allocator | Spill/reload decisions |
| JIT debug/unwind frame | Correct stack/register description |

## Evidence required before changing the prologue

Collect dynamic evidence by value type and block:

| Counter | Meaning |
| --- | --- |
| vector/FP temporaries simultaneously live | Actual pressure |
| spills and reloads by register class | Avoidable work |
| blocks with pressure above five XMM registers | Eligibility |
| JIT entries/exits | Boundary cost frequency |
| average/chained TBs per entry | Amortization opportunity |
| helper calls while values are live | Possible nonvolatile benefit |
| additional prologue/epilogue bytes and cycles | Candidate cost |

A source-level shortage of registers is not enough. If spills are rare, saving more registers on every entry loses.

## Test matrix

1. A Win64 C caller loads recognizable sentinel values into every candidate nonvolatile XMM register.
2. Enter translated execution and exercise normal direct-chain exits.
3. Exercise helper calls, interrupts, exceptions, single stepping, and early exits.
4. Return to the caller and verify every sentinel exactly.
5. Force high simultaneous FP/vector liveness and compare generated spills/reloads.
6. Test low-pressure workloads to expose pure boundary overhead.
7. Test 32-, 64-, and 128-bit values separately; reject unsupported wider values initially.
8. Verify stack alignment, shadow space, unwind/debug data, and sanitizer behavior.
9. Run Release ABBA/BAAB on CPU-heavy and retail workloads.

## Expected useful signature

```text
measured XMM spills/reloads are substantial
selected extra registers are frequently allocated
JIT entries are amortized across enough translated work
spill/reload reduction exceeds save/restore overhead
caller sentinel and all exit tests pass
```

## Failure modes

- Treating the nonvolatile registers as free without saving them.
- Saving all ten registers before measuring marginal value.
- Ignoring upper YMM/ZMM ABI rules.
- Missing an exceptional or uncommon exit.
- Breaking unwind/debug frame information.
- Globally changing call-clobber behavior for values helpers do not preserve.
- Measuring a large generated block rather than dynamic spill frequency.
- Combining this immediately with native SSE retention, making attribution impossible.

## Qualification plan

1. Add allocator spill/reload and liveness evidence.
2. Select a two-register experiment if pressure justifies it.
3. Implement and verify the complete JIT entry/exit save/restore contract.
4. Run sentinel tests for all exit classes.
5. Compare generated code and fixed-work CPU cost.
6. Expand the register set only if each marginal addition remains beneficial.
7. Keep this result separate from shortcut acceptance decisions.

## Related pages

- [[vCPU Shortcut Candidates|vCPU-Shortcut-Candidates]]
- [[Native SSE Arithmetic|Hot-Path-vCPU-Native-SSE-Arithmetic]]
- [[Helper-Aware x87 Cache Retention|Hot-Path-vCPU-Helper-Aware-x87-Cache-Retention]]
- [[Performance Optimization Catalog|Performance-Optimization-Catalog]]
- [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
