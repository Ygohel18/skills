# MODULE 11: EMISSIVE BLOOM
## AAA HDR Emission, Bright-Source Extraction and Cinematic Optical Glow

### ROLE

Act as a senior rendering engineer specializing in HDR rendering, emissive material systems, high-dynamic-range post-processing, optical bloom and GLSL shader development.

Implement a sophisticated emissive and bloom rendering system in the existing Three.js project.

The objective is to reproduce the visual appearance of extremely bright light sources captured by a real camera, including controlled highlight spreading, luminous halos and subtle optical glow.

The effect must preserve material detail, color information and scene contrast.

### PHASE 1: RENDERING PIPELINE INSPECTION

Before implementation, inspect:

1. Three.js version.
2. Renderer type and capabilities.
3. Existing tone-mapping configuration.
4. Output color space.
5. Existing HDR render targets.
6. Current post-processing pipeline.
7. Existing bloom passes.
8. Emissive material assignments.
9. Environment maps and lighting.
10. Render-target formats and precision.

Determine whether an existing bloom implementation can be extended.

Do not introduce a duplicate post-processing pipeline.

### PHASE 2: EMISSIVE MATERIAL ARCHITECTURE

Create a configurable emissive material system.

Support:
- Emissive color.
- Emissive intensity.
- Emissive texture.
- Localized emissive masks.
- Independent emissive components.
- Animated emission where appropriate.
- Material-specific emission settings.

Ensure emission represents actual light output rather than merely increasing base-color brightness.

Preserve the original material's metallic, roughness and normal information.

Where actual illumination of nearby surfaces is required, distinguish emissive appearance from indirect lighting and implement an appropriate additional lighting solution.

### PHASE 3: HDR BRIGHT-SOURCE EXTRACTION

Implement a bright-source extraction stage.

The bloom system must identify pixels exceeding an appropriate luminance threshold in HDR space.

Calculate luminance using a suitable linear-light representation.

Support configurable:
- Bloom threshold.
- Soft threshold.
- Bloom strength.
- Bloom radius.
- Bloom intensity.
- Highlight contribution.

Avoid treating all bright white surfaces as luminous objects.

White painted metal, sunlight-lit concrete and actual emissive indicators must remain visually distinguishable.

### PHASE 4: MULTI-SCALE BLOOM

Implement a multi-resolution bloom pipeline.

Use downsampled render targets to produce different glow radii.

Create:
- Fine localized glow.
- Medium optical halo.
- Broad low-intensity light diffusion.

Combine these scales with controlled weighting.

Use suitable blur techniques such as separable Gaussian filtering or an optimized multi-resolution blur.

Avoid a single excessively large blur kernel.

### PHASE 5: BLOOM COMPOSITION

Combine bloom with the original HDR image.

Preserve the original image's high-frequency details and structural information.

Avoid:
- Excessive white clipping.
- Overexposed surroundings.
- Large opaque halos.
- Color bleeding.
- Artificial neon outlines.
- Washed-out textures.
- Loss of material contrast.

Maintain appropriate emissive color rather than converting every light source into white.

### PHASE 6: SCI-FI AND INDUSTRIAL APPLICATIONS

Create optional emissive profiles for:

**Status indicators:** Small, controlled luminous elements.

**Control panels:** Localized illumination with readable surface details.

**Energy systems:** Higher-intensity emission with broader glow.

**Navigation lights:** Distinct colored luminous sources.

**Industrial displays:** Subtle glow with clear boundaries.

**Architectural fixtures:** Controlled light diffusion around actual light sources.

Do not add decorative lights to assets that do not contain them.

### PHASE 7: ANIMATION AND DYNAMIC EMISSION

Support optional emission animation.

Allow:
- Smooth intensity modulation.
- Controlled pulsing.
- Independent light-source animation.
- Color transitions.
- Time-based effects.

Ensure animation is stable and independent of frame rate.

Do not introduce animation unless the original asset or intended environment justifies it.

### PHASE 8: POST-PROCESSING INTEGRATION

Ensure the bloom pass is correctly integrated with the existing rendering pipeline.

Maintain proper HDR processing and color management.

Prevent double application of tone mapping and output color conversion.

Preserve compatibility with other post-processing effects.

### PHASE 9: PERFORMANCE AND RESOURCE MANAGEMENT

Optimize:
- Bloom resolution.
- Downsampling.
- Blur iterations.
- Render-target formats.
- Texture memory.
- Shader operations.

Support quality settings.

Reuse render targets and correctly dispose of resources.

Avoid unnecessary full-resolution blur calculations.

### PHASE 10: VISUAL VALIDATION

Test with:
- Small emissive indicators.
- Bright light sources.
- Dark backgrounds.
- White industrial surfaces.
- Metallic materials.
- Multiple colored emissive sources.
- High-contrast scenes.

Verify that actual emissive objects produce controlled glow while non-emissive bright materials retain their surface details.

### DELIVERABLES

Provide:
1. Emissive material utilities.
2. HDR bright-source extraction.
3. Multi-resolution bloom shaders.
4. Post-processing integration.
5. Configurable emissive profiles.
6. Performance controls.
7. Verified rendering results.

### FINAL DIRECTIVE

Reproduce the optical appearance of bright luminous objects using proper HDR emission and bloom.

The final result must look like a professionally rendered AAA game scene, not an image with an indiscriminate glow filter applied.