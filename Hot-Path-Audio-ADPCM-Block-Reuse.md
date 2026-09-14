# ADPCM Decoded-Block Reuse

<!-- PERFORMANCE_LIFECYCLE_START -->
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Type:** Content-keyed reuse  
> **State:** Source-backed; runtime value is not established.
<!-- PERFORMANCE_LIFECYCLE_END -->


> **Status:** Source-backed per-voice cache candidate; not implemented and not benchmarked.
>
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579`
>
> **Scope:** MCPX APU ADPCM fetching and block decoding across sample-fetch callbacks.

Current code avoids decoding the same ADPCM block more than once inside one `voice_get_samples()` call, but that decoded block is local to the call. Resampler callbacks and later sample requests can re-enter the fetcher and decode the same encoded block again.

## Why this is applicable

The current fetch routine keeps a local block index and local decoded-sample storage. That is useful only until the function returns.

The ADPCM decoder treats blocks as independently decodable. A per-voice cache can therefore retain the most recently decoded block across callbacks without requiring the entire stream to be decoded ahead of time.

This is distinct from [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]]. Span processing reduces source-address translation and format dispatch; this candidate avoids the decode itself when the same encoded block is requested again.

## Why it may help

The opportunity should appear when:

- the resampler requests source in callback-sized pieces that revisit one block;
- small pitch ratios consume a block over multiple callbacks;
- loop or boundary behavior causes a recently decoded block to be requested again;
- multiple sample requests land within the same independently decodable block.

Potentially avoided work includes nibble interpretation, predictor updates, step-index calculation and output sample expansion.

## Current flow

```mermaid
flowchart TD
    A[voice_get_samples call] --> B[Create local decoded-block cache state]
    B --> C[Determine current ADPCM block]
    C --> D{Same block already decoded in this call?}
    D -->|Yes| E[Reuse local decoded samples]
    D -->|No| F[Fetch encoded words]
    F --> G[Decode block]
    G --> H[Store in local buffer]
    H --> E
    E --> I[Copy requested samples]
    I --> J[Function returns and local cache disappears]
```

## Candidate flow

```mermaid
flowchart TD
    A[Need ADPCM samples for voice] --> B[Resolve current encoded block and decode configuration]
    B --> C[Fetch or compare encoded block bytes]
    C --> D{Per-voice cache key and bytes match?}
    D -->|Yes| E[Reuse retained decoded samples]
    D -->|No| F[Decode encoded block]
    F --> G[Replace retained encoded and decoded block]
    G --> E
    E --> H[Consume samples at current block position]
    H --> I[Advance playback/loop/completion state normally]
```

## Cache identity

A matching guest address is not enough. Guest memory can be rewritten in place.

A conservative first key should include:

- voice identity/lifetime generation;
- source mode and decode format;
- block address or logical block index;
- channel/decode configuration that affects output;
- the encoded block bytes themselves.

For these small blocks, storing and comparing the encoded bytes may be simpler and safer than introducing a hash plus collision handling.

## Lifetime and invalidation

Invalidate or replace the retained block when:

- voice is reset, stopped or reused;
- source/format/channel configuration changes;
- a different encoded block is requested;
- encoded bytes at the same address differ;
- snapshot restore replaces voice or memory state;
- teardown destroys the APU worker state.

Looping back to the same unchanged block should be allowed to hit after loop state is handled by the caller.

## Emulation boundary

The cache must not change:

- decoded sample values or order;
- current block/sample position;
- loop transitions;
- voice completion;
- notifications;
- resampler history;
- guest-memory visibility.

Only the repeated decode operation is skipped.

## Secondary finite-domain opportunity

The decoder's step transition depends on 89 possible step indices and 16 nibble values: 1,424 combinations. A table could precompute the signed delta contribution and next step index while retaining predictor addition and saturation in order.

That is a separate, smaller experiment. Cross-callback block reuse should be tested first because a hit eliminates the complete block decode rather than making each decode slightly cheaper.

## Seen in the wild

**General codec precedent:** compressed audio and texture systems often cache independently decodable blocks when consumers revisit them. The xemu implementation must be stricter than a media-file decoder because guest memory can mutate in place; byte validation or equivalent invalidation is required.

This page does not claim the physical MCPX caches decoded blocks.

## Evidence and counters

```text
adpcm_sample_requests
adpcm_block_requests
adpcm_block_decodes
adpcm_block_cache_hits
adpcm_block_cache_byte_mismatches
adpcm_block_cache_config_mismatches
adpcm_decoded_samples_reused
adpcm_decode_cpu_ns
```

Key measures:

```text
block hit ratio
blocks decoded per output sample
CPU time per decoded output sample
```

A near-zero hit ratio would disprove the usefulness of the retained cache for the tested workload.

## Risks

- Reusing data after guest memory changed at the same address.
- Failing to include a decode-affecting configuration field.
- Reusing a block across voice reuse or snapshot restore.
- Incorrect block-position handling after a hit.
- Hiding a loop/completion transition inside the cache helper.
- Enlarging every voice object substantially for a rarely used codec.
- Comparing more bytes than simply decoding would cost on low-hit workloads.

## Qualification

1. Add pure block-decode reference tests.
2. Force multiple callbacks to consume one block and prove hit behavior.
3. Rewrite encoded bytes in place at the same guest address and prove a miss.
4. Change format/channel state without moving the address and prove a miss.
5. Exercise block/page/SGE boundaries, loops, completion and notification paths.
6. Exercise voice reset/reuse and snapshot restore.
7. Compare exact decoded samples and downstream mixed output.
8. Measure hit ratio, decode count and audio-thread CPU with acceptance counters disabled.
9. Evaluate the 1,424-entry transition table only as an independent follow-up.

## Disposition

**Applicable and independently testable.** Keep it separate from span-based fetching and mono-resampler work so decode reuse can be attributed directly.

## Related pages

- [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
- [[Span-Based Audio Fetch|Hot-Path-Audio-Span-Based-Fetch]]
- [[Mono Resampling|Hot-Path-Audio-Mono-Resampling]]
- [[MCPX APU & Audio|MCPX-APU-and-Audio]]

<!-- UNPROVEN_FULL_REFERENCE_START -->
## Full technical reference

> **Primary reference:** This subject page is the design and research reference for **ADPCM Block Reuse**. Pull requests are implementation/test history only.  
> **Lifecycle:** [[Performance - Unproven|Performance-Unproven]] · **Mechanism:** Content-keyed decoded-block cache  
> **Reviewed source:** `322986f4c5502b3fa887a9605ac8cd88e9b2c579` · **Acceptance class:** intended exact or behavior-preserving for its admitted scope

### 1. Scope

Retain one or more decoded Xbox ADPCM blocks across sample callbacks when the encoded bytes and decode configuration still match.

This entry remains **Unproven**: the source path and opportunity are concrete, but no accepted xemu runtime result has established that the candidate improves representative workloads. The page defines what must be bypassed, what remains mandatory, and how the hypothesis can be rejected.

### 2. Source seams

| File / function | Role |
| --- | --- |
| `hw/xbox/mcpx/apu/vp/vp.c` | voice_get_samples() and the callback-driven sample path |
| `hw/xbox/mcpx/apu/vp/adpcm.h` | independent block decoder and predictor/index rules |

### 3. Current execution path

```mermaid
flowchart TD
    N0["Resampler requests source frames"]
    N1["voice_get_samples resolves guest data"]
    N0 --> N1
    N2["Read compressed block words"]
    N1 --> N2
    N3["Decode block into a callback-local array"]
    N2 --> N3
    N4["Consume requested samples"]
    N3 --> N4
    N5["Discard decoded array on return"]
    N4 --> N5
```

### 4. Candidate execution path

```mermaid
flowchart TD
    N0["Resolve current compressed block"]
    N1["Compare encoded bytes and decode key"]
    N0 --> N1
    N2["Cache hit: reuse decoded samples"]
    N1 --> N2
    N3["Cache miss: decode and replace cache"]
    N2 --> N3
    N4["Consume using current playback position"]
    N3 --> N4
```

### 5. Why it may help

The existing function already avoids decoding the same block twice inside one call, but the local cache dies when the callback returns. Callback-sized requests can revisit the same block because resampling, looping, or small output requests do not necessarily consume a whole compressed block. The candidate therefore removes a complete decode, not merely a branch inside the decoder.

### 6. Work removed

- Repeated ADPCM nibble expansion for the same bytes
- Repeated step-index and predictor evolution for an independently decodable block
- Repeated temporary block initialization

### 7. Work that remains mandatory

- Guest-memory validation
- Playback position and loop handling
- Completion notifications
- Resampler phase/history
- Decode work when any encoded byte or format input changed

### 8. Implementation sketch

```c
typedef struct ADPCMBlockCache {
    bool valid;
    hwaddr guest_addr;
    uint8_t encoded[XBOX_ADPCM_BLOCK_BYTES];
    int16_t decoded[XBOX_ADPCM_DECODED_SAMPLES];
    uint32_t format_key;
} ADPCMBlockCache;

if (cache->valid && cache->format_key == format_key &&
    memcmp(cache->encoded, encoded, sizeof(cache->encoded)) == 0) {
    stats.adpcm_block_hits++;
    samples = cache->decoded;
} else {
    xbox_adpcm_decode_block(encoded, cache->decoded);
    memcpy(cache->encoded, encoded, sizeof(cache->encoded));
    cache->format_key = format_key;
    cache->valid = true;
    stats.adpcm_block_decodes++;
    samples = cache->decoded;
}
```

The sketch defines the intended boundary; it is not a complete patch and does not replace source review, ownership design, or focused tests.

### 9. Correctness contract

- A hit must produce the exact same PCM sample sequence as a fresh decode of the current encoded bytes.
- A guest address alone is not a content identity; bytes must be compared or covered by an authoritative invalidation generation.
- Loop and block transitions must continue to use current playback state rather than cached cursor state.

### 10. State, ownership, invalidation, and fallback

The cache belongs to the voice-processing owner. It is invalidated on voice format changes, voice reuse, reset, snapshot restore, and any transition where the decoder key changes. A byte comparison on each candidate hit is intentionally conservative and avoids inventing a new guest-memory write-notification system.

The maintained reference path remains the fallback whenever admission, capability, lifetime, or validation is uncertain. A fast result with an unproven dependency is not acceptable as an exact optimization.

### 11. Advantages

- Removes whole-block decode work on repeated callback access
- Exact output is straightforward to differential-test
- Small bounded cache per active voice
- No title-specific policy required if equivalence is proven

### 12. Costs and failure modes

- Byte comparison may cost more than decoding for rarely reused blocks
- Additional per-voice state and snapshot/reset handling
- Incorrect cache key can replay stale audio
- Benefit depends on callback/block reuse frequency

### 13. Evidence counters

Counters must be cheap, subsystem-owned, and snapshotted outside the hot loop. Record at least:

- adpcm_blocks_requested
- adpcm_block_decodes
- adpcm_block_cache_hits
- encoded_bytes_compared
- samples_served_from_cache
- voice_worker_cpu_us
- audio_deadline_misses

A local reduction is not enough. Evidence must connect route reachability and removed work to fixed guest progress, CPU/GPU time where applicable, and p95/p99 behavior.

### 14. Qualification matrix

- Decode every legal nibble pattern around predictor saturation boundaries
- Compare cached and fresh output bit-for-bit
- Exercise callbacks that split one block across many requests
- Loop across block boundaries
- Rewrite bytes at the same guest address
- Change voice format and channel mode
- Save and restore snapshots with a partially consumed block

Correctness runs may use validation layers, detailed comparisons, and fault injection. Performance acceptance must use optimized Release builds with matching symbols and minimal instrumentation.

### 15. Acceptance rule

Promote when route counters show meaningful cross-callback reuse, output remains bit-identical, and Release measurements reduce voice-processing cost or deadline misses without lifecycle regressions.

### 16. Rejection rule

Reject or redesign if hits are rare, byte comparison dominates, stale audio survives a same-address rewrite, or snapshot/voice reuse can observe another voice's decoded block.

### 17. Related architecture and history

[[MCPX-APU-and-Audio|MCPX-APU-and-Audio]] · [[Performance-Unproven|Performance-Unproven]] · [[Hot-Path-Audio-Span-Based-Fetch|Hot-Path-Audio-Span-Based-Fetch]] · [[Hot-Path-Audio-Mono-Resampling|Hot-Path-Audio-Mono-Resampling]]

PR pages may be linked as supporting evidence, but they are not substitutes for this reference.
<!-- UNPROVEN_FULL_REFERENCE_END -->
