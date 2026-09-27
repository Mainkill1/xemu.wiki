# The formerly illegal combiner mode

**Evidence: NVIDIA vendor implementation history, not yet an Xbox measurement.** The [NV_register_combiners issues and revision history](https://registry.khronos.org/OpenGL/extensions/NV/NV_register_combiners.txt) explains that an earlier specification prohibited combining certain dot-product outputs with the summed output. Hardware could perform it, the driver never rejected it, applications used it, and the specification was changed.

The same API text avoids guaranteeing exact arithmetic precision. Its mention of NV10 nine-bit signed fixed-point arithmetic is **not** proof that every NV2A intermediate has that format.

**Proposed test:** submit the historically prohibited combination through raw NV2A state and compare outputs. Pair it with precision-sensitive payload shaders, such as [[combiner-dependent bit packing|Hardware-Oddity-Combiner-Packing]], to locate packing, rounding, and clamp points.

See also [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]].
