# Combiner-dependent bit packing

**Evidence: original Xbox shader source.** Rich Geldreich published the attribute-packing shader for his 2003 Gladiator demonstration. It writes material/gloss fields into BA and a packed normal into RG, then uses lookup textures to decode those values in later lighting passes. He states that the packing depends on Xbox combiner precision.

This is one render-target word carrying several logical fields, not hardware multiple-render-target support. A host translation can look visually close while changing a bit consumed by a later lookup.

**Proposed test:** reconstruct the shader without treating the source text as a precision oracle. Sweep inputs around quantization boundaries; compare raw 32-bit render-target words with hardware before comparing decoded images. Record intermediate clamping, rounding, and packing separately.

Source: [Geldreich's original shader and notes](https://sites.google.com/site/richgel99/the-early-history-of-deferred-shading-and-lighting/xbox-1-g-buffer-attribute-packing-pixel-shader).

See also [[NV2A Graphics Architecture|NV2A-Graphics-Architecture]] and [[The formerly illegal combiner mode|Hardware-Oddity-Combiner-Legalization]].
