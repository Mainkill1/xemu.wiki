# MCPX overlay and a retracted boot theory

**Evidence: Xbox observed in Bunnie's experiment notebook.** [Bunnie's original Xbox notes](https://www.bunniestudios.com/bunnie/proj/anatak/xboxmod.html) retain an early boot-decryption interpretation and explicitly mark it wrong. Replacing the top boot bytes in all four external-flash copies with NOPs did not prevent booting; the MCPX overlay explained why those flash bytes were not the executing code.

Preserve the experiment, the original interpretation, and the later retraction as separate records. A flash dump or disassembly is not interchangeable with a bus-observed instruction fetch.

**Proposed test:** trace reset-vector mapping and the overlay-disable transition separately from external-flash contents. Record which device supplies each fetch rather than inferring execution from a static image.

See also [[Firmware, Boot & ROM|Firmware-Boot-and-ROM]] and [[Memory & DMA|Memory-and-DMA]].
