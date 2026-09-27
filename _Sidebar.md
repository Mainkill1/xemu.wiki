# xemu Technical Wiki

- [[Home]]

## Architecture

- [[Architecture]]
  - [[System Architecture|System-Architecture]]
  - [[Hardware Fidelity & Emulation Boundaries|Hardware-Fidelity-and-Emulation-Boundaries]]
  - **CPU & Execution**
    - [[CPU & vCPU Execution|CPU-and-vCPU-Execution]]
  - **Memory & Platform**
    - [[Memory & DMA|Memory-and-DMA]]
    - [[Platform & I/O|Platform-and-I-O]]
      - [[Board Management: SMBus, SMC & GPIO|Board-Management-SMBus-SMC-and-GPIO]]
      - [[MCPX APU & Audio|MCPX-APU-and-Audio]]
      - [[NVNet Networking|NVNet-Networking]]
      - [[USB, OHCI & XID Input|USB-OHCI-and-XID-Input]]
      - [[Firmware, Boot & ROM|Firmware-Boot-and-ROM]]
  - **Timing**
    - [[Clocks & Timers|Timing-Clocks-and-Timers]]
  - **Graphics / NV2A**
    - [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]]
    - [[OpenGL Renderer|OpenGL-Renderer]]
    - [[Vulkan Renderer|Vulkan-Renderer]]
      - [[Shader Binding & Compilation|Vulkan-Shader-Binding-and-Compilation]]
      - [[Ubershader & Hybrid Specialization|Vulkan-Ubershader-and-Hybrid-Specialization]]
        - [[Learned Fallback Readiness|Vulkan-Learned-Fallback-Readiness]]
      - [[Vertex Uploads & Render-Pass Lifetime|Vulkan-Vertex-Uploads-and-Render-Pass-Lifetime]]
    - [[OpenGL vs Vulkan|Graphics-Backend-Comparison]]

## Hardware Oddities

- [[Hardware Oddities|Hardware-Oddities]]
  - **Memory & resource views**
    - [[DRAM geometry and expansion|Hardware-Oddity-DRAM-Geometry]]
    - [[GPU address domains above 64 MiB|Hardware-Oddity-Address-Domains]]
    - [[Halo 2 resource aliasing|Hardware-Oddity-Resource-Aliasing]]
  - **Shaders & graphics dataflow**
    - [[Shrek's HILO_1 path|Hardware-Oddity-Shrek-HILO1]]
    - [[Combiner-dependent bit packing|Hardware-Oddity-Combiner-Packing]]
    - [[Texture-stage dependencies|Hardware-Oddity-Texture-Stage-Dependencies]]
    - [[XF context writes and STPOS|Hardware-Oddity-XF-State-and-STPOS]]
    - [[RCC boundary values|Hardware-Oddity-RCC-Boundaries]]
    - [[Formerly illegal combiner mode|Hardware-Oddity-Combiner-Legalization]]
  - **Commands & devices**
    - [[PFIFO calls and endpoints|Hardware-Oddity-PFIFO-Calls-and-Limits]]
    - [[Semaphore DMA object quirk|Hardware-Oddity-Semaphore-DMA-Objects]]
    - [[TV scanout alongside CRTC|Hardware-Oddity-TV-Scanout]]
    - [[Xyclops serial freeze|Hardware-Oddity-Xyclops-Serial]]
    - [[NVNet receive status|Hardware-Oddity-NVNet-Receive-Status]]
    - [[MCPX boot overlay|Hardware-Oddity-MCPX-Boot-Overlay]]

## Performance

- [[Performance]]
  - [[Performance Methodology|Performance-Methodology]]
  - [[PGR2 Performance Test Routes|PGR2-Performance-Test-Routes]]
  - [[Debugging Lag & Hot Paths|Debugging-Lag-and-Hot-Path-Analysis]]
  - [[Debugging Tools & Commands|Debugging-Tools-and-Commands]]
    - [[Steam Deck Thread Diagnosis|Linux-Steam-Deck-Thread-Diagnosis]]


  - [[Vulkan Performance|Vulkan-Performance]]

## Development

- [[Upstream Work|Upstream-Work]]
- [[Pull Request Lessons|Pull-Request-Lessons]]
- [[Development]]
- [[Development status — September 26, 2026|Development-Status-2026-09-26]]

---

[Repository](https://github.com/Mainkill1/xemu) · [Pull Requests](https://github.com/Mainkill1/xemu/pulls) · [Issues](https://github.com/Mainkill1/xemu/issues)

<!-- PERFORMANCE_LIFECYCLE_NAV_START -->
- **Performance**
  - [[Implemented|Performance-Implemented]]
  - [[Researched|Performance-Researched]]
  - [[Unproven|Performance-Unproven]]
  - **Guides**
    - [[Performance Overview|Performance]]
    - [[Methodology|Performance-Methodology]]
    - [[Optimization Catalog|Performance-Optimization-Catalog]]
    - [[Hot-Path Shortcuts|Hot-Path-Shortcuts]]
    - [[Using Performance Controls|Using-Performance-Controls]]
    - [[Using Hot-Path Shortcuts|Using-Hot-Path-Shortcuts]]
    - [[Lag & Hot-Path Analysis|Debugging-Lag-and-Hot-Path-Analysis]]
    - [[Debugging Tools|Debugging-Tools-and-Commands]]
    - [[PR Lessons|Pull-Request-Lessons]]
<!-- PERFORMANCE_LIFECYCLE_NAV_END -->

<!-- xemu-research:2026-09-15:SIDEBAR:begin -->
### Performance research implementation notes

- [Unproven performance research](https://github.com/Mainkill1/xemu/wiki/Performance-Unproven)
- [Performance research — common test protocol](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Test-Protocol#research-protocol)
- [Performance research — reproducible checks](https://github.com/Mainkill1/xemu/wiki/Performance-Research-Checks#research-checks)
- [C04 — PFIFO/PGRAPH dispatch handoffs](https://github.com/Mainkill1/xemu/wiki/Performance-Research-C04-PFIFO-PGRAPH-Dispatch-Handoffs#research-c04)

<!-- xemu-research:2026-09-15:APU-DSP-SUITE:sidebar:begin -->
- [APU / DSP performance investigations](https://github.com/Mainkill1/xemu/wiki/APU-DSP-Performance-Investigations)
<!-- xemu-research:2026-09-15:APU-DSP-SUITE:sidebar:end -->

<!-- xemu-research:2026-09-15:SIDEBAR:end -->
