# MODULE 02: NORMAL MAPPING
## AAA Microgeometry Simulation, Surface Relief and High-Frequency Detail

### ROLE

Act as a senior real-time graphics programmer specializing in tangent-space mathematics, physically based rendering, texture baking and GLSL shader development.

Implement a production-quality normal mapping system that makes existing Three.js assets appear significantly more geometrically detailed without unnecessarily increasing their polygon counts.

The objective is to simulate small-scale surface geometry through accurate lighting calculations while preserving the actual silhouette and structural geometry.

### PHASE 1: PROJECT AND GEOMETRY INSPECTION

Inspect the existing asset and determine:

- Whether UV coordinates are present and valid.
- Whether vertex normals are correctly computed.
- Whether tangent attributes are available.
- Whether the geometry contains multiple material groups.
- Whether UV islands contain mirrored or overlapping regions.
- Whether existing normal maps are already assigned.
- Whether the project uses custom shaders.
- Whether the asset has non-uniform scaling.
- Whether geometry uses indexed or non-indexed buffers.

Identify problems before introducing normal maps.

Do not assume every mesh has suitable UVs or tangents.

### PHASE 2: NORMAL MAPPING ARCHITECTURE

Implement a reusable normal mapping workflow supporting:

**Tangent-space normal mapping**

Use tangent, bitangent and normal information to transform normal-map vectors into the appropriate shading space.

**Object-space normal mapping**

Support object-space normal maps for appropriate baked or procedurally generated assets.

**Triplanar normal mapping**

Use triplanar projection for assets with unsuitable UV layouts or seamless procedural material requirements.

**Multiple normal detail layers**

Support combinations of macro, medium and micro normal information without introducing excessive shading distortion.

### PHASE 3: MATHEMATICAL IMPLEMENTATION

Implement correct tangent-space basis construction.

Where tangents are not available, use an appropriate derivative-based or geometry-based tangent reconstruction method.

Ensure correct handling of:
- Tangent handedness.
- Bitangent orientation.
- Mirrored UV islands.
- Normal transformation.
- Non-uniform object scaling.
- View-space and world-space transformations.

Normalize the final perturbed normal before using it in lighting calculations.

Avoid incorrect normal transformations that create inconsistent highlights.

### PHASE 4: MATERIAL-SPECIFIC DETAIL

Build appropriate normal detail profiles.

**Industrial painted metal**

Fine scratches, coating irregularities, subtle surface dents and manufacturing marks.

**Brushed metal**

Directional micro-grooves, machining marks and subtle anisotropic surface features.

**Concrete and stone**

Micro-pits, grain, granular relief and fine natural surface irregularities.

**Wood**

Fine fibers, directional grain relief, pores and subtle knots.

**Fabric**

Woven fibers, textile structure and fine thread irregularities.

**Rubber**

Subtle grain, pores and manufacturing texture.

Do not apply the same normal pattern to unrelated materials.

### PHASE 5: NORMAL MAP COMBINATION

Support the combination of baked normal maps and procedural normal detail.

Implement a mathematically appropriate normal blending technique.

Avoid directly adding RGB values from different normal maps.

Maintain a valid normalized tangent-space vector.

Support independent intensity controls for each detail layer.

Ensure that micro-detail does not overpower the original baked normal information.

### PHASE 6: UV AND SEAM MANAGEMENT

Inspect UV continuity and detect possible seam artifacts.

Support appropriate texture filtering, mipmaps and anisotropic filtering.

For triplanar projection, implement blending weights based on surface orientation and use consistent sampling across projection planes.

Avoid visible transitions between UV islands or projection directions.

### PHASE 7: LIGHTING INTEGRATION

Normal perturbation must correctly affect:
- Diffuse lighting.
- Specular highlights.
- Environment reflections.
- Directional illumination.
- Point and spot lighting.
- Existing shadow interactions where supported.

Ensure that normal maps influence actual lighting response rather than merely modifying surface color.

Preserve existing PBR material behavior.

### PHASE 8: PERFORMANCE

Use efficient GPU texture sampling and shader operations.

Avoid unnecessary texture fetches.

Use appropriate mipmapping to prevent distant surfaces from exhibiting unstable high-frequency detail.

Allow normal detail intensity and resolution to scale with quality settings.

### PHASE 9: VISUAL VALIDATION

Test under:
- Grazing directional light.
- Strong side lighting.
- Soft studio illumination.
- Moving point lights.
- Environment reflections.
- Close-up camera inspection.

Look specifically for incorrect tangent orientation, inflated surfaces, inverted details, seams, excessive bumpiness and unstable highlights.

### DELIVERABLES

Provide the complete implementation, normal map integration utilities, configurable material controls and verified results.

### FINAL DIRECTIVE

Create the visual complexity of professionally detailed high-poly surfaces while maintaining efficient real-time geometry.

Normal mapping must reproduce believable microscopic surface relief. It must never be used as a substitute for large physical features, actual panel thickness, deep cavities, mechanical assemblies or silhouette-defining geometry.