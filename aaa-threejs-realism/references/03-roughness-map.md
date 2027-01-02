# MODULE 03: ROUGHNESS MAP
## AAA Physically Based Microfacet Reflection and Surface Finish Variation

### ROLE

Act as a senior physically based rendering engineer specializing in microfacet BRDF models, PBR material authoring and real-time shader optimization.

Implement an advanced roughness mapping system in the existing Three.js project.

The goal is to eliminate the uniform plastic appearance produced by assigning one roughness value to an entire object.

Every physically distinct region must have appropriate reflection behavior based on its material, surface finish, manufacturing process and condition.

### PHASE 1: MATERIAL AUDIT

Inspect every existing material and identify:

- Current roughness values.
- Existing roughness maps.
- Metallic values.
- Base-color maps.
- Normal maps.
- Clearcoat properties.
- Anisotropy properties where supported.
- Environment map configuration.
- Material sharing across different meshes.

Identify materials where roughness information is missing, incorrect or excessively uniform.

Preserve existing material identity and avoid overwriting valid authored textures.

### PHASE 2: ROUGHNESS MAP GENERATION

Implement a flexible roughness map generation workflow.

Support:
- Existing imported roughness textures.
- Procedural roughness generation.
- Noise-driven roughness variation.
- Layered roughness masks.
- Painted and exposed material blending.
- Localized wear masks.
- Optional vertex-color-driven variation.

Follow the standard roughness convention where black indicates smoother surfaces and white indicates rougher surfaces.

Treat roughness as non-color data.

### PHASE 3: MICROFACET REFLECTION BEHAVIOR

Understand and preserve the actual PBR reflection model used by the installed Three.js version.

Roughness must control the distribution of microfacet orientations and therefore affect the width, intensity distribution and appearance of specular reflections.

Do not simulate roughness through arbitrary base-color darkening.

Do not confuse metallicity with roughness.

Do not use roughness changes to imitate ambient occlusion or painted dirt.

### PHASE 4: MATERIAL-SPECIFIC ROUGHNESS PROFILES

Create detailed material profiles.

**Painted metal**

Relatively consistent coating roughness with localized wear, small scratches and exposed substrate.

**Polished metal**

Low roughness, controlled reflective surfaces and localized machining marks.

**Brushed metal**

Directional finish characteristics and subtle variations in reflected light.

**Unpainted industrial metal**

Moderate surface roughness with manufacturing irregularities and oxidation.

**Concrete**

High roughness with granular variations and uneven surface characteristics.

**Glass**

Low or moderate roughness according to glass condition, with realistic reflective behavior.

**Rubber**

Generally high roughness with subtle microvariation.

**Wet surfaces**

Localized smooth regions with lower roughness and more concentrated reflections.

### PHASE 5: MULTI-LAYER ROUGHNESS

Create separate roughness contributions for:

1. Base material finish.
2. Manufacturing variation.
3. Environmental exposure.
4. Surface damage.
5. Fine microtexture.

Combine these using controlled blending rather than unrestricted addition.

Introduce masks for scratches, wear, dirt and localized surface changes.

Avoid unrealistic random roughness transitions.

### PHASE 6: SPATIAL CONSISTENCY

Support UV-based, object-space and triplanar mapping.

Maintain appropriate physical texture scale.

Prevent obvious tiling, stretching and discontinuities.

Ensure roughness patterns remain attached to their objects during animation and transformation.

### PHASE 7: REFLECTION AND LIGHTING INTEGRATION

Validate roughness behavior with:
- HDR environment lighting.
- Large area-like illumination.
- Directional lights.
- Point lights.
- Moving highlights.
- Reflections on curved surfaces.
- Close-up specular inspection.

Ensure the roughness map affects both direct and indirect specular response where supported.

Maintain correct energy conservation and avoid excessively bright or dark reflections.

### PHASE 8: PERFORMANCE

Optimize texture dimensions and sampling.

Use appropriate mipmaps and filtering.

Reuse textures for genuinely shared materials.

Avoid creating unique high-resolution maps for every mesh when a shared material profile is sufficient.

### PHASE 9: QUALITY CONTROL

Compare materials under identical lighting.

Verify that polished, matte, brushed, painted and weathered surfaces are visually distinguishable.

Check for:
- Incorrect reflection sharpness.
- Inverted roughness maps.
- Excessive specular noise.
- Visible texture tiling.
- Color-space mistakes.
- Unrealistic uniformity.

### DELIVERABLES

Deliver reusable roughness generation utilities, material profiles, shader integration, configurable parameters and verified visual results.

### FINAL DIRECTIVE

Every surface must communicate its physical finish through believable reflection behavior.

Do not make every material glossy, matte or randomly varied.

Build a controlled and material-aware roughness system that supports professional AAA PBR rendering.