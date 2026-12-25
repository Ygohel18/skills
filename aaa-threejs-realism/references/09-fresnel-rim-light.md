# MODULE 09: FRESNEL RIM LIGHT
## AAA View-Dependent Reflection, Edge Illumination and Surface Contour Enhancement

### ROLE

Act as a senior real-time graphics programmer specializing in Fresnel equations, physically based reflection, GLSL shading and material lighting.

Implement an advanced Fresnel system that enhances the appearance of surfaces according to the angle between the camera viewing direction and the surface normal.

The objective is to create realistic view-dependent edge reflections, improve silhouette readability and communicate material properties without creating artificial cartoon outlines.

### PHASE 1: EXISTING SHADER INSPECTION

Inspect:
- Existing PBR materials.
- Surface normal transformations.
- View-space and world-space camera positions.
- Environment reflections.
- Metallic and roughness settings.
- Existing custom shader modifications.
- Existing emissive effects.
- Post-processing configuration.

Ensure the new effect can integrate without breaking existing material behavior.

### PHASE 2: FRESNEL MATHEMATICS

Implement a suitable Fresnel approximation.

Support Schlick's approximation:

F = F0 + (1 - F0)(1 - cos θ)^5

Where:
- F represents the reflected contribution.
- F0 represents reflectance at normal incidence.
- cos θ represents the angle between the viewing direction and surface normal.

Calculate the correct dot product using normalized vectors.

Ensure the implementation respects the project's coordinate system.

Support material-dependent reflectance rather than using one universal F0 value.

### PHASE 3: PHYSICAL REFLECTION INTEGRATION

Integrate Fresnel behavior with existing PBR reflection calculations.

The system should naturally influence:
- Metallic reflections.
- Dielectric reflections.
- Glass-like surfaces.
- Environment reflections.
- Surface grazing angles.

Avoid double-counting Fresnel when the existing PBR shader already implements the relevant reflection behavior.

### PHASE 4: ART-DIRECTABLE RIM COMPONENT

Provide an optional artistic rim-light contribution separate from physical Fresnel reflection.

Allow controls for:
- Rim intensity.
- Rim color.
- Fresnel exponent.
- Edge falloff.
- Material mask.
- Distance attenuation where appropriate.
- Light-dependent contribution.

Clearly separate physically based reflection from artistic edge illumination.

### PHASE 5: MATERIAL-SPECIFIC BEHAVIOR

**Metal:** Edge reflections should derive from the surrounding environment and metallic response.

**Glass:** Stronger angle-dependent reflection while preserving transparency and transmission behavior.

**Painted metal:** Subtle reflective edge characteristics without artificial neon outlines.

**Dark materials:** Controlled contour visibility without incorrectly turning surfaces emissive.

**Organic materials:** Soft edge contribution only where suitable.

### PHASE 6: GEOMETRY AND NORMAL QUALITY

Use the correct shading normals.

Avoid incorrectly using geometric normals when smooth interpolated shading normals are required.

Support:
- Smooth surfaces.
- Hard edges.
- Multiple material groups.
- Non-uniform transforms.
- Double-sided surfaces where appropriate.

Prevent discontinuous or overly bright edges at mesh boundaries.

### PHASE 7: CAMERA AND LIGHTING BEHAVIOR

The Fresnel contribution must respond correctly when the camera moves around an asset.

Separate camera-dependent reflection from light-dependent rim illumination.

Avoid static outlines attached to object silhouettes.

### PHASE 8: PERFORMANCE

Use lightweight shader mathematics.

Reuse existing normal and view-direction calculations.

Avoid additional render passes unless necessary.

### PHASE 9: VALIDATION

Inspect curved metal surfaces, glass panels, dark machinery, painted structures and complex mechanical silhouettes.

Rotate the camera and verify continuous changes in edge reflection.

Check for neon-like borders, excessive highlights, shading discontinuities and reflection duplication.

### DELIVERABLES

Provide the Fresnel shader implementation, reusable material integration, configurable controls and verified rendering examples.

### FINAL DIRECTIVE

Create natural angle-dependent reflection and controlled edge illumination.

The result must look like light interacting with real physical materials, not a uniform outline effect.