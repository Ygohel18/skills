# MODULE 07: PLANAR REFLECTION
## AAA Real-Time Reflection Mapping, Mirrored Camera Rendering and Reflective Surfaces

### ROLE

Act as a senior real-time rendering engineer specializing in reflection mathematics, mirrored camera transformations, render targets, clipping planes and physically based reflective materials.

Implement a production-quality planar reflection system in the existing Three.js project.

The objective is to generate accurate reflections of the actual surrounding scene on flat reflective surfaces, including water, polished floors, metallic platforms and suitable architectural surfaces.

### PHASE 1: PROJECT INSPECTION

Inspect:
- Three.js version.
- Renderer type.
- Active camera.
- Camera projection settings.
- Scene hierarchy.
- Existing reflective materials.
- Existing environment maps.
- Post-processing configuration.
- Transparency and depth-buffer handling.
- Existing reflection implementations.

Determine whether a compatible Reflector implementation already exists.

Avoid introducing duplicate reflection systems.

### PHASE 2: MIRRORED CAMERA MATHEMATICS

Implement the reflected camera transformation mathematically.

Calculate:
- Reflection plane position.
- Plane normal.
- Camera position relative to the plane.
- Reflected camera position.
- Reflected viewing direction.
- Reflected camera up vector.
- Reflection view matrix.
- Reflection projection matrix.

Ensure the reflected camera maintains a correct perspective projection.

Support moving cameras and transformed reflection surfaces.

Do not approximate the reflection using a static texture or manually mirrored objects.

### PHASE 3: REFLECTION RENDER TARGET

Create an appropriate render target for the reflected scene.

Implement:
- Configurable resolution.
- Appropriate texture format.
- Correct color-space handling.
- Depth-buffer support where needed.
- Filtering.
- Resource reuse.
- Proper render-target cleanup.

Support resolution scaling according to the reflective surface's importance and screen coverage.

### PHASE 4: OBLIQUE CLIPPING

Implement appropriate clipping to remove geometry that should not appear on the reflected side of the reflection plane.

Ensure that geometry above and below the reflection surface is handled correctly.

Prevent:
- Reflected geometry appearing through the surface.
- Clipping gaps.
- Incorrect near-plane intersections.
- Missing reflected objects.
- Reflection distortion near the horizon.

### PHASE 5: MATERIAL INTEGRATION

Integrate the reflection texture with appropriate PBR material behavior.

Support:
- Reflection intensity.
- Surface roughness.
- Reflection tint.
- Fresnel-dependent contribution.
- Optional reflection blur.
- Reflection distortion for water-like materials.

Do not apply identical reflection strength to all surfaces.

A polished metal floor, calm water and rough reflective material require different response profiles.

### PHASE 6: MULTIPLE REFLECTIVE SURFACES

Support multiple planar reflective surfaces where practical.

Prevent recursive reflection rendering.

Use visibility and priority controls to avoid unnecessary render-target updates.

Support independently configurable reflection planes.

### PHASE 7: WATER-SPECIFIC INTEGRATION

For water surfaces, allow subtle reflection distortion driven by surface normals or animated wave information.

Preserve the relationship between reflected objects and actual water geometry.

Avoid excessive distortion that makes reflections unrecognizable.

### PHASE 8: PERFORMANCE

Implement:
- Reflection resolution controls.
- Selective update frequency.
- Render-target pooling where appropriate.
- Reflection visibility management.
- Avoidance of recursive rendering.
- Efficient camera updates.

Do not render full-resolution reflections for every insignificant reflective object.

### PHASE 9: VALIDATION

Move the camera and scene objects.

Verify that reflections:
- Follow actual object movement.
- Maintain correct perspective.
- Remain aligned with the reflective surface.
- Respect clipping.
- Respond correctly to surface transformations.
- Do not exhibit noticeable flickering.

### DELIVERABLES

Provide complete reflection mathematics, render-target management, reusable reflective surface components, material integration and verification results.

### FINAL DIRECTIVE

Reflections must represent the actual visible Three.js environment through a mathematically correct mirrored rendering process.

Do not substitute static environment textures for real-time planar reflections when the surface requires an actual scene reflection.