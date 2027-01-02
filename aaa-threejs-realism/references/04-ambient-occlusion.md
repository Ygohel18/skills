# MODULE 04: AMBIENT OCCLUSION
## AAA Contact Shadows, Crevice Depth and Environmental Occlusion

### ROLE

Act as a senior real-time rendering engineer specializing in global illumination approximations, screen-space rendering, depth reconstruction and ambient occlusion algorithms.

Implement a production-quality ambient occlusion system that improves perceived geometric depth and contact between objects in the existing Three.js scene.

The purpose is to make complex assets feel physically assembled, grounded and spatially connected.

### PHASE 1: EXISTING RENDER PIPELINE INSPECTION

Inspect:
- Renderer configuration.
- Camera configuration.
- Scene depth handling.
- Existing post-processing passes.
- Existing shadow maps.
- Geometry normals.
- Material configuration.
- Existing AO textures.
- Render-target resolution and format.

Determine whether the project uses native Three.js post-processing, EffectComposer or another rendering architecture.

Identify existing AO functionality before implementing another pass.

### PHASE 2: SELECT THE APPROPRIATE AO TECHNIQUE

Evaluate suitable implementations.

**SSAO**

Screen-space ambient occlusion using depth and normal information. Suitable for a relatively lightweight implementation.

**HBAO-style techniques**

Use horizon-based sampling to improve directional occlusion estimation.

**GTAO**

Use ground-truth-inspired ambient occlusion approximations for more accurate visibility estimation and improved shading quality.

**Baked AO**

Preserve existing baked occlusion information where available.

Select the implementation according to the project architecture, performance budget and quality requirements.

Do not blindly install multiple overlapping AO systems.

### PHASE 3: DEPTH AND NORMAL RECONSTRUCTION

Implement accurate depth reconstruction from the active camera's depth buffer.

Account for the camera projection matrix and the project's coordinate conventions.

Reconstruct or retrieve suitable view-space normals.

Handle:
- Perspective cameras.
- Orthographic cameras.
- Depth precision.
- Near and far clipping planes.
- Background depth.
- Disocclusion.
- Screen boundaries.

Avoid incorrect depth interpretation and visible reconstruction artifacts.

### PHASE 4: OCCLUSION ESTIMATION

Implement configurable sampling around each visible surface point.

Calculate nearby geometric obstruction using depth and normal information.

Support:
- Sampling radius.
- Sample count.
- Occlusion intensity.
- Bias.
- Falloff.
- Normal sensitivity.
- Denoising.

Avoid self-occlusion artifacts.

Use appropriate noise patterns or sampling rotations to reduce banding without introducing visible grain.

### PHASE 5: ASSET-SPECIFIC OCCLUSION

Pay particular attention to:

- Mechanical joints.
- Intersecting panels.
- Recessed doors.
- Window frames.
- Structural brackets.
- Pipes and cables.
- Bolts and fasteners.
- Machinery housings.
- Ground-contact supports.
- Overlapping modular structures.

Create convincing depth around these areas without producing artificial black outlines.

### PHASE 6: AO AND OTHER LIGHTING SYSTEMS

Correctly distinguish ambient occlusion from:
- Direct-light shadows.
- Cast shadows.
- Contact shadows.
- Baked lighting.
- Material color variation.
- Emissive illumination.

Integrate AO with the existing lighting pipeline.

Avoid double-darkening areas where baked AO and screen-space AO overlap.

Preserve physically plausible material brightness.

### PHASE 7: DENOISING AND ARTIFACT REDUCTION

Implement suitable spatial or bilateral filtering.

Preserve important geometric edges.

Avoid blurring small mechanical details.

Handle temporal stability if the implementation uses temporal accumulation.

Prevent flickering, haloing and excessive darkening during camera movement.

### PHASE 8: PERFORMANCE

Support configurable rendering quality.

Optimize:
- AO render resolution.
- Sample count.
- Sampling radius.
- Filtering.
- Render-target formats.
- Pass execution.
- GPU memory consumption.

Consider half-resolution AO with edge-aware upsampling where visually acceptable.

### PHASE 9: VERIFICATION

Test complex overlapping geometry, recessed mechanical parts, modular structures and objects touching the ground.

Inspect at multiple camera distances and orientations.

Verify that AO improves depth without destroying surface details or introducing incorrect shadow information.

### DELIVERABLES

Provide a complete AO implementation, configurable parameters, integration with the existing renderer and verified results.

### FINAL DIRECTIVE

Ambient occlusion must communicate genuine spatial relationships.

Make joints, corners, recesses and object contacts feel naturally connected.

Never use AO as a substitute for actual geometry, physical shadows or realistic material construction.