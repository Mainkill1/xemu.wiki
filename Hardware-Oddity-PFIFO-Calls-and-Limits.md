# PFIFO calls, payloads, and endpoints

**Evidence: NVIDIA-family reverse engineering, not yet an Xbox endpoint measurement.** The [envytools DMA-pusher documentation](https://envytools.readthedocs.io/en/latest/hw/fifo/dma-pusher.html) describes one active-subroutine flag and one return-address slot. Calling while active and returning while inactive have distinct errors; this is not a recursive call stack. Ring reuse is directed by software jumps, and control-looking words inside a method payload remain data.

The same document's prose and pseudocode do not agree on the exact DMA endpoint comparison; its pseudocode faults when dma_get is greater than or equal to dma_limit. Do not silently choose one reading as NV2A truth.

**Proposed test:** issue a nested call, orphan return, control-looking payload word, ring-boundary packet, and jump at each side of the DMA endpoint. Record parser state, error code, GET position, and recovery, not only whether a frame appeared.

See also [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]] and [[Memory & DMA|Memory-and-DMA]].
