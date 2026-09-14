# Performance - Implemented

The mechanism exists in current `main`. It may still be experimental, disabled by default, or under qualification.

## Command processing

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Bulk Packet Processing|Hot-Path-PGRAPH-Bulk-Packet-Processing]] | Guarded batch shortcut | Processes admitted method arrays in bulk instead of scalar word dispatch. |
| [[Fast Fence Polling|Hot-Path-PGRAPH-Fast-Fence-Polling]] | Lock-bypass shortcut | Reads the busy-polled fence register without the general PGRAPH mutex route. |

## Host timing

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Windows QPC Conversion|Hot-Path-Windows-QPC-Conversion]] | Exact arithmetic shortcut | Uses exact multiplication when QPC frequency permits it instead of generic mul/div conversion. |
| [[Windows Short Waits|Hot-Path-Windows-Short-Waits]] | Heuristic wait shortcut | Uses a high-resolution timer route for eligible short waits instead of busy-spinning. |

## OpenGL

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Native S3TC Upload|Hot-Path-OpenGL-Native-S3TC]] | Capability shortcut | Uploads supported compressed textures directly instead of CPU-decompressing them first. |

## Vulkan

| Mechanism | Type | Main effect |
| --- | --- | --- |
| [[Bounded Vertex Uploads|Hot-Path-Vulkan-Bounded-Vertex-Uploads]] | Structural optimization | Uploads the vertex range the draw actually needs instead of unused leading data. |
| [[Clean Texture Stages|Hot-Path-Vulkan-Clean-Texture-Stages]] | Per-stage shortcut | Skips normal stage rebuild work when the existing binding remains valid. |
| [[Color-Download Folding|Hot-Path-Vulkan-Color-Download-Folding]] | Submission shortcut | Records eligible readback work in the active command buffer instead of a separate submit/wait. |
| [[Hybrid Ubershader|Hot-Path-Vulkan-Hybrid-Ubershader]] | Alternate execution path | Runs a general fragment path while exact specialization is prepared. |
| [[Shader Caching|Hot-Path-Vulkan-Shader-Caching]] | Cache | Reuses validated process or persistent shader artifacts instead of recompiling them. |
| [[Skip Unchanged Shader Work|Hot-Path-Vulkan-Unchanged-Shader-Work]] | Early-out shortcut | Retains a complete current shader/pipeline when all tracked dependencies still match. |
| [[Transient-Buffer Growth|Hot-Path-Vulkan-Transient-Buffer-Growth]] | Resource policy | Grows bounded staging resources to demand instead of forcing avoidable drains or oversized defaults. |
| [[Unchanged Scanout|Hot-Path-Vulkan-Unchanged-Scanout]] | Retained-result shortcut | Keeps the completed display image when the full scanout reuse key still matches. |

## Reading this page

Implemented does **not** mean universally enabled, default-on, or fully qualified. It only means the mechanism is in current `main`.

For experiment procedure, see [[Using Performance Controls|Using-Performance-Controls]] and [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]].
