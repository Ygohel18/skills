# MODULE 08: WATER CAUSTICS
## AAA Dynamic Light Refraction, Focusing and Underwater Illumination

### ROLE

Act as a senior graphics programmer specializing in fluid optics, procedural light patterns, GLSL shader development and real-time environmental rendering.

Implement an advanced water caustics system that reproduces the dynamic light concentration patterns created when sunlight or artificial illumination passes through a moving water surface.

The objective is to make underwater environments feel physically illuminated rather than decorated with repetitive animated textures.

### PHASE 1: SCENE INSPECTION

Inspect:
- Existing water materials.
- Water surface geometry.
- Surface normals.
- Existing wave simulation.
- Underwater geometry.
- Light sources.
- Scene depth.
- Existing reflection and refraction systems.
- Renderer architecture.

Determine whether water simulation already provides information that can be reused.

Avoid implementing a second unrelated wave system when suitable wave data already exists.

### PHASE 2: CAUSTIC GENERATION

Implement a procedural caustics generation method.

Evaluate:
- Animated Voronoi or cellular patterns.
- Multi-frequency procedural wave fields.
- Domain-warped noise.
- Screen-space caustic approximations.
- Light-projection techniques.
- Texture-space caustic generation.

Combine suitable methods to create naturally irregular light concentration patterns.

Avoid a single tiled animated texture.

### PHASE 3: WATER SURFACE OPTICS

Model the interaction between incoming illumination and the water surface.

Use appropriate concepts from:
- Surface normal variation.
- Incident light direction.
- Refraction.
- Refractive index.
- Snell's law.
- Light focusing.
- Surface deformation.

Where practical, use the water surface normal field to influence the resulting caustic distribution.

Do not claim physically accurate refractive simulation if the implementation is only a procedural approximation.

### PHASE 4: DYNAMIC ANIMATION

Implement continuous and natural caustic movement.

Support:
- Multiple wave frequencies.
- Independent animation directions.
- Variable propagation speeds.
- Subtle temporal deformation.
- Non-repeating pattern evolution.
- Configurable intensity.
- Configurable spatial scale.

Avoid obvious looping, mechanical sliding and uniform movement.

Use stable time-based animation that does not depend on frame rate.

### PHASE 5: LIGHT PROJECTION

Project generated caustic illumination onto suitable underwater surfaces.

Support:
- Underwater terrain.
- Submerged structures.
- Rocks.
- Objects beneath the water.
- Architectural underwater surfaces.

Respect the geometry and orientation of receiving surfaces.

Use depth-aware attenuation and suitable projection boundaries.

Avoid illuminating objects that should not receive the caustic contribution.

### PHASE 6: LIGHT ATTENUATION

Introduce depth-dependent light reduction.

Support:
- Water absorption.
- Scattering approximation.
- Distance attenuation.
- Water color influence.
- Depth-dependent caustic intensity.

Avoid maintaining identical caustic brightness at every underwater depth.

### PHASE 7: MATERIAL INTEGRATION

Combine caustic illumination with existing material shading.

Preserve base colors, roughness and normal maps.

Ensure caustics contribute illumination rather than replacing the underlying material texture.

Avoid excessive emissive-looking white patches.

### PHASE 8: PERFORMANCE

Use efficient GPU calculations.

Control:
- Shader complexity.
- Pattern frequency.
- Update resolution.
- Projection range.
- Animation frequency.
- Caustic detail level.

Avoid unnecessary high-resolution simulation textures.

Reuse procedural resources and avoid redundant calculations across receiving materials.

### PHASE 9: VISUAL VALIDATION

Test under different lighting directions and water depths.

Inspect caustic patterns on both flat and irregular underwater geometry.

Verify that:
- Patterns move naturally.
- Brightness changes with depth.
- Projection follows the environment.
- No obvious tiling occurs.
- Surface illumination remains believable.

### DELIVERABLES

Provide caustic generation shaders, underwater projection logic, configurable animation parameters, material integration and verified scene results.

### FINAL DIRECTIVE

Create dynamic underwater light patterns that resemble actual refracted illumination.

The result must communicate water movement, light concentration and environmental depth rather than simply displaying animated decorative textures.