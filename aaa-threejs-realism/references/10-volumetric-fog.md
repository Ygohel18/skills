# MODULE 10: VOLUMETRIC FOG
## AAA Atmospheric Scattering, Spatial Density and Volumetric Light Shafts

### ROLE

Act as a senior real-time rendering engineer specializing in volumetric rendering, participating media, ray marching, atmospheric scattering and GPU optimization.

Implement a sophisticated volumetric fog system in the existing Three.js project.

The objective is to introduce believable atmospheric depth, suspended particles, light scattering and spatially varying environmental haze.

This must be a real volumetric rendering solution or a clearly identified approximation, not merely a uniform transparent overlay.

### PHASE 1: RENDERING PIPELINE AUDIT

Inspect:
- Renderer configuration.
- Camera projection.
- Depth texture availability.
- Existing fog settings.
- Existing lighting.
- Shadow maps.
- Post-processing passes.
- Scene dimensions.
- Transparency.
- Existing particle or atmospheric systems.

Determine the most compatible implementation for the current rendering architecture.

### PHASE 2: VOLUMETRIC RENDERING

Implement a suitable volumetric approach.

Consider:
- Ray marching.
- View-ray integration.
- Height fog.
- Localized density volumes.
- Participating-media approximations.
- Temporal accumulation where appropriate.

For ray marching, reconstruct view rays and determine the relevant integration distance.

Use scene depth to limit integration to the actual visible geometry.

Avoid fog accumulating incorrectly behind foreground objects.

### PHASE 3: ATMOSPHERIC DENSITY MODEL

Implement configurable density fields.

Support:
- Base fog density.
- Height-dependent density.
- Distance-dependent density.
- Localized volume density.
- Noise-driven density variation.
- Vertical falloff.
- Spatial blending.
- Optional animated density.

Use mathematically controlled density functions.

Avoid discontinuous transitions between fog volumes.

### PHASE 4: LIGHT SCATTERING

Implement physically inspired scattering.

Consider:
- Single-scattering approximation.
- Light attenuation.
- Scattering color.
- Extinction coefficients.
- Directional light contribution.
- Phase functions such as Henyey-Greenstein.
- Anisotropy controls.

The implementation should distinguish forward scattering, backward scattering and approximately isotropic scattering where appropriate.

Do not simulate all volumetric illumination using a single additive brightness term.

### PHASE 5: LIGHT SHAFTS

Support visible light shafts when appropriate.

Light shafts must emerge from actual illumination passing through atmospheric density.

Implement suitable shadow visibility or light occlusion where practical.

Support:
- Sunlight-like directional beams.
- Industrial spotlights.
- Volumetric light cones.
- Environmental light shafts.

Avoid fake rays that ignore scene geometry.

### PHASE 6: ENVIRONMENTAL PROFILES

Create suitable fog profiles.

**Outdoor environments:** Atmospheric perspective, distant haze and subtle environmental depth.

**Industrial facilities:** Localized suspended dust and atmospheric particles.

**Sci-fi environments:** Controlled mist, illuminated haze and spatially defined fog regions.

**Underground environments:** Denser atmosphere and restricted visibility.

**Coastal environments:** Soft moisture-rich haze.

### PHASE 7: DEPTH AND COLOR INTEGRATION

Ensure distant geometry progressively loses contrast according to atmospheric density.

Preserve foreground detail.

Maintain proper material colors and avoid excessive color washing.

Integrate fog with the existing HDR and tone-mapping pipeline.

### PHASE 8: TEMPORAL AND PERFORMANCE OPTIMIZATION

Implement suitable:
- Ray-march step counts.
- Sampling distributions.
- Temporal filtering.
- Reprojection where supported.
- Half-resolution rendering.
- Edge-aware upsampling.
- Density-volume culling.

Avoid temporal ghosting and camera-motion artifacts.

### PHASE 9: VALIDATION

Test foreground, middle-ground and distant geometry.

Inspect objects intersecting fog volumes, light shafts and moving cameras.

Verify that fog respects geometry depth, light direction and atmospheric density.

### DELIVERABLES

Provide volumetric shaders, density controls, lighting integration, reusable fog volumes, performance settings and verified visual results.

### FINAL DIRECTIVE

Create an atmosphere that exists within the actual three-dimensional environment.

The fog must interact with geometry, distance and illumination, creating depth without simply covering the scene in a gray or white filter.