# ADPCM Decoded-Block Reuse

<!-- PERFORMANCE_CLASSIFICATION_START -->
> **Mechanism class:** Content-keyed cache / reuse — not a shortcut
>
> **Why:** A decoded block can survive callback boundaries when encoded bytes and decode configuration still match.
>
> **General/reference route:** Decode the current block again.
>
> **Validity basis:** Fresh encoded-byte comparison, format/configuration, playback position, loops, completion, and per-voice lifetime.
>
> **Safety note:** Address equality alone is insufficient; cache validity is the primary proof.
<!-- PERFORMANCE_CLASSIFICATION_END -->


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
