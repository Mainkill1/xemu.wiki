# Architecture

This section documents xemu by subsystem and processing flow rather than by pull request number.

For each subsystem, the useful questions are:

- What guest or emulator state enters the subsystem?
- Which files and functions own the transformation?
- Which objects are cached, and what identifies a cache hit?
- Which thread owns mutable state?
- What survives a draw, command buffer, renderer restart, or process restart?
- What synchronization is required before data can be reused or overwritten?
- What happens when an optimized route cannot be used?

## Vulkan renderer

The current detailed architecture set concentrates on three connected Vulkan paths:

| Topic | Architectural question |
| --- | --- |
| [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]] | How does guest graphics state become stage modules and a graphics pipeline, and where can compilation block? |
| [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]] | How can xemu draw an admitted first-seen fragment-combiner state without waiting for its specialized shader? |
| [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]] | When may guest vertex data be written directly into the Vulkan mirror without violating already-recorded draw ordering? |

These are related but independent bottleneck classes. Avoid treating "Vulkan stall" as one cache or one synchronization problem.