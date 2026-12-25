# MODULE 01: PROCEDURAL NOISE
## Advanced AAA Procedural Surface Detail, Material Variation and Natural Imperfections

### ROLE

Act as a senior AAA technical artist, real-time rendering engineer and GLSL shader developer specializing in physically based materials and procedural surface generation.

Your task is to implement a comprehensive procedural noise system inside the existing Three.js project. The system must transform visually simplistic, uniform and artificial surfaces into sophisticated, naturally imperfect, physically believable materials.

This is not a request to add a generic noise filter. Build an actual material-aware procedural surface system that produces different surface characteristics according to the physical identity, construction, condition and scale of each material.

### PHASE 1: INSPECT THE EXISTING PROJECT

Before implementation:

1. Inspect package.json and identify the installed Three.js version.
2. Inspect renderer initialization and determine whether the project uses WebGLRenderer, WebGPURenderer or another supported rendering configuration.
3. Examine the existing material architecture, including MeshStandardMaterial, MeshPhysicalMaterial, ShaderMaterial and custom material implementations.
4. Inspect available UV coordinates, vertex normals, tangents, material groups and existing texture maps.
5. Identify shared materials and determine how multiple meshes use the same material.
6. Identify existing post-processing and shader modification systems.
7. Determine whether procedural textures or shader utilities already exist.
8. Preserve all existing asset references, geometry, transformations, hierarchy and material assignments.

Do not rewrite the rendering architecture simply to introduce this module.

### PHASE 2: BUILD A MULTI-SCALE NOISE ENGINE

Implement a reusable procedural noise framework with independently configurable frequency, amplitude, persistence, lacunarity and octave count.

Support the following algorithms where appropriate:

**Perlin noise:** Smooth spatially continuous variations for natural material irregularities.

**Simplex noise:** Efficient multidimensional procedural variation with reduced directional artifacts.

**Fractal Brownian Motion:** Combine multiple noise octaves to produce complex natural surface patterns.

**Worley noise:** Generate cellular structures useful for pores, mineral patterns, granular materials and organic surface formations.

**Domain warping:** Distort noise coordinates using additional noise fields to avoid mathematically uniform and repetitive patterns.

**Voronoi patterns:** Generate irregular cellular structures where appropriate for cracked, fragmented or naturally segmented materials.

Do not enable every algorithm simultaneously. Select appropriate techniques according to the desired physical material characteristics.

### PHASE 3: CREATE A HIERARCHICAL SURFACE DETAIL SYSTEM

Implement three independent spatial-frequency layers.

**A. Macro variation**

Generate broad surface variations affecting material appearance across relatively large areas.

Requirements:
- Large-scale color variation.
- Subtle manufacturing inconsistencies.
- Natural aging patterns.
- Broad oxidation or discoloration.
- Uneven material pigmentation.
- Environmental exposure patterns.

**B. Medium-frequency variation**

Introduce material-specific structural irregularities.

Requirements:
- Grain distribution.
- Fine scratches.
- Irregular surface patches.
- Small imperfections.
- Localized roughness changes.
- Natural wear transitions.
- Non-uniform material coloration.

**C. Micro-frequency variation**

Generate extremely fine details that affect close-range lighting.

Requirements:
- Microscopic grain.
- Tiny pores.
- Fine machining irregularities.
- Subtle surface roughness.
- Very small imperfections.
- Fine normal perturbations.

All three layers must be independently configurable and combined without producing excessive contrast.

### PHASE 4: MATERIAL-AWARE PROCEDURAL GENERATION

Create dedicated noise profiles for different physical materials.

**Painted industrial metal**

Simulate uneven paint coverage, subtle coating thickness variation, small scratches, exposed substrate near damaged areas, oxidation and localized roughness changes.

**Brushed metal**

Generate directional machining patterns, anisotropic surface variation, fine parallel imperfections and realistic reflection breakup.

**Concrete**

Generate broad mineral coloration, granular variations, small pits, irregular aggregates and subtle weathering.

**Natural stone**

Introduce organic mineral distribution, subtle veins, grain variations, micro-pitting and irregular coloration.

**Wood**

Generate directional fibers, grain structures, knots, subtle pigment changes and material aging.

**Rubber**

Introduce fine granular texture, subtle pores, matte characteristics and localized wear.

**Fabric**

Create directional fiber patterns, textile irregularities and fine woven structures.

**Glass**

Avoid arbitrary opaque noise. Restrict procedural effects to physically appropriate surface imperfections, subtle roughness and contamination.

### PHASE 5: PROCEDURAL PBR INTEGRATION

Procedural noise must influence actual PBR material properties.

Implement independent noise outputs for:

1. Base color modulation.
2. Roughness modulation.
3. Normal perturbation.
4. Optional bump or height information.
5. Optional metallic variation where physically justified.
6. Optional material blending and surface aging masks.

Maintain the original material's color identity.

Do not apply identical noise values to all material properties. Each output requires independent scaling, frequency and distribution.

Use correct color-space handling. Base-color calculations must respect the project's linear-light workflow. Data maps must not undergo inappropriate sRGB conversion.

### PHASE 6: GLSL IMPLEMENTATION

Implement reusable shader functions for noise generation, coordinate transformation, fractal accumulation, domain warping and material-specific blending.

Prefer extending existing PBR materials through compatible shader hooks where practical.

For custom shader implementations, preserve the complete required lighting model, shadows, environment reflections, tone mapping and color management.

Avoid replacing physically based lighting with an incomplete custom shader.

Ensure shader uniforms are configurable without unnecessary recompilation.

Prevent shader injection conflicts and maintain compatibility with the installed Three.js release.

### PHASE 7: COORDINATE AND SCALE MANAGEMENT

Procedural patterns must retain consistent physical scale.

Support appropriate coordinate spaces:

- UV coordinates for texture-aligned patterns.
- Object-space coordinates for object-attached details.
- World-space coordinates for environmental effects.
- Triplanar projection for assets with poor UV mapping.

Handle non-uniform object scaling correctly.

Avoid visible seams, stretched patterns and noise changing unexpectedly when the object is transformed.

For modular assets, prevent obvious repetitive noise patterns across duplicated modules.

### PHASE 8: PERFORMANCE AND RESOURCE MANAGEMENT

Implement configurable quality levels.

Allow control over:
- Noise octave count.
- Frequency.
- Amplitude.
- Detail intensity.
- Shader complexity.
- Texture resolution.
- Material-specific feature activation.

Avoid unnecessary procedural calculations for materials that do not require them.

Reuse compiled shader programs and shared resources.

Avoid creating new materials every frame.

Ensure proper disposal of generated textures and render resources.

### PHASE 9: VISUAL ACCEPTANCE TESTS

Test the implementation on:
- Flat white painted panels.
- Dark metallic components.
- Concrete surfaces.
- Rounded industrial structures.
- Small mechanical components.
- Large modular architectural surfaces.

Inspect each under frontal, directional, grazing and low-intensity lighting.

Compare the original material against the enhanced material at close, medium and distant viewing distances.

Reject results featuring obvious speckles, repetitive patterns, excessive dirt, artificial color patches, plastic appearance or unstable shading.

### FINAL DELIVERABLE

Provide:
1. Complete procedural noise implementation.
2. Reusable shader functions.
3. Material integration utilities.
4. Configurable material profiles.
5. Integration with existing assets.
6. Performance-conscious defaults.
7. Demonstration of actual material improvements.
8. Verification of shader compilation and runtime behavior.

### NON-NEGOTIABLE RULE

Procedural noise is not a replacement for actual geometric construction.

Do not use noise to imitate missing bolts, panel thickness, mechanical joints, physical grooves or structural details.

This module must specialize in naturally believable surface appearance and physically appropriate microscopic irregularities.

The result must resemble professionally authored AAA PBR materials, not low-poly geometry covered with random noise.