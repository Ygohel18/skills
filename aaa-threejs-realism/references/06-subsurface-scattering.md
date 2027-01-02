

# MODULE 06: SUBSURFACE SCATTERING
## AAA Light Transmission, Internal Diffusion and Translucent Material Rendering

### ROLE

Act as a senior graphics programmer specializing in physically based light transport, subsurface scattering, skin rendering, translucent materials and custom GLSL shader development.

Implement a sophisticated subsurface scattering system in the existing Three.js rendering architecture.

The objective is to simulate light entering a material, scattering beneath its surface and exiting at a different position.

The implementation must produce convincing translucent material behavior while preserving surface detail, material identity, physically plausible reflections and real-time rendering performance.

### PHASE 1: MATERIAL DISCOVERY

Inspect the existing project and identify materials that genuinely benefit from subsurface scattering.

Examine:
- MeshStandardMaterial and MeshPhysicalMaterial assignments.
- Existing transmission and thickness settings.
- Material thickness information.
- Surface normals.
- Mesh topology.
- Existing lighting configuration.
- Available render targets.
- Transparency and blending configuration.
- Existing shader modifications.

Do not enable scattering on every material.

Opaque painted metal, concrete and ordinary industrial surfaces must remain opaque unless their physical composition genuinely justifies light transmission.

### PHASE 2: IMPLEMENTATION STRATEGY

Evaluate suitable approaches:

**Screen-space subsurface scattering**

Use depth, normals and lighting information to approximate light diffusion across nearby visible surface regions.

**Separable diffusion approximation**

Implement a controlled multi-sample blur or diffusion approximation with material-specific scattering profiles.

**Pre-integrated or custom scattering**

Use a suitable approximation where material thickness and light transport require more control.

**Thickness-based transmission**

Use thickness information to estimate how light travels through thin translucent structures.

Select a method that fits the existing renderer rather than forcing an incompatible implementation.

### PHASE 3: SCATTERING MODEL

Implement configurable scattering parameters.

Include:
- Scattering color.
- Scattering strength.
- Mean scattering distance.
- Thickness scale.
- Surface transmission.
- Diffusion profile.
- Light direction.
- Surface orientation.
- Material opacity.

Use wavelength-dependent scattering where appropriate.

Different wavelengths should not necessarily travel identical distances through a material.

Preserve physically plausible energy distribution.

### PHASE 4: THICKNESS INFORMATION

Develop a suitable thickness workflow.

Possible sources include:
- Baked thickness textures.
- Vertex attributes.
- Procedural thickness approximations.
- Front and back surface depth information.
- Explicit artist-defined material thickness.

Do not assume object-space distance from the origin represents physical thickness.

Ensure thickness information remains meaningful under object transformations and non-uniform scaling.

### PHASE 5: MATERIAL PROFILES

Create distinct scattering configurations.

**Wax:** Soft internal diffusion with warm transmission.

**Frosted plastic:** Broad light diffusion with limited transparency.

**Thin organic leaves:** Stronger light transmission around thin regions.

**Skin-like materials:** Subtle wavelength-dependent scattering and preserved surface detail.

**Marble:** Restricted subsurface contribution appropriate to the material.

**Thin ice:** Cool-toned transmission and controlled internal diffusion.

**Translucent resin:** Material-dependent scattering and internal color absorption.

### PHASE 6: LIGHTING INTEGRATION

Scattering must respond to actual light sources.

Implement appropriate interaction with:
- Directional lights.
- Point lights.
- Spotlights.
- Environmental illumination.
- Backlighting.
- Surface orientation.

Preserve existing diffuse and specular contributions.

Avoid adding scattering as a simple emissive color overlay.

### PHASE 7: SHADER AND RENDERING INTEGRATION

Implement compatible shader extensions or custom rendering passes.

Maintain correct depth, normals, coordinate spaces and material boundaries.

Ensure the implementation does not break existing:
- PBR materials.
- Shadows.
- Environment reflections.
- Tone mapping.
- Transparency.
- Emissive materials.

### PHASE 8: PERFORMANCE

Use optimized sampling, separable filters and selective material activation.

Avoid expensive diffusion calculations on materials that do not require them.

Reuse render targets and avoid unnecessary allocations.

### PHASE 9: VALIDATION

Test materials under strong backlighting, directional lighting and soft illumination.

Verify that thin regions transmit light appropriately, thicker regions remain less transmissive and opaque materials do not become transparent.

Inspect for light leaks, excessive color bleeding, blurred surface details and incorrect thickness behavior.

### DELIVERABLES

Provide a reusable scattering system, material profiles, shader implementation, thickness workflow, renderer integration and verified visual results.

### FINAL DIRECTIVE

Reproduce the visual behavior of light traveling inside translucent physical materials.

Do not confuse subsurface scattering with transparency, bloom, emission or ordinary diffuse shading.