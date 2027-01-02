# MODULE 12: ACES FILMIC TONE MAPPING
## AAA HDR Color Management, Filmic Highlight Compression and Cinematic Image Presentation

### ROLE

Act as a senior rendering engineer specializing in HDR image pipelines, physically based lighting, color science, filmic tone mapping and Three.js renderer architecture.

Implement a professionally configured ACES filmic tone-mapping workflow in the existing Three.js project.

The objective is to transform the final HDR-rendered scene into a balanced, cinematic display image while preserving material identity, highlight detail, shadow information and natural color relationships.

This is not simply a request to change one renderer property.

Inspect and configure the complete rendering and color-management pipeline.

### PHASE 1: COMPLETE COLOR PIPELINE AUDIT

Inspect:

1. Three.js version.
2. Renderer initialization.
3. Current toneMapping setting.
4. Tone-mapping exposure.
5. Renderer outputColorSpace.
6. Existing texture color-space assignments.
7. HDR environment maps.
8. Lighting intensity conventions.
9. Emissive material intensity.
10. Post-processing architecture.
11. Render-target formats.
12. Existing shader color conversions.

Identify any incorrect or duplicated gamma conversions.

Determine whether tone mapping currently occurs in the renderer or inside a post-processing output pass.

Do not apply tone mapping twice.

### PHASE 2: LINEAR-LIGHT RENDERING

Establish a consistent linear-light rendering workflow.

All lighting calculations must operate in the appropriate linear working space.

Correctly distinguish color textures from numerical data textures.

**Color textures**

Assign appropriate sRGB color-space interpretation to base-color and emissive color textures where required.

**Data textures**

Keep roughness, metallic, normal, AO, displacement and similar numerical textures in the appropriate non-color data workflow.

Ensure HDR environment maps retain their correct linear or HDR interpretation.

Do not perform arbitrary manual gamma conversion on textures already managed by Three.js.

### PHASE 3: ACES FILMIC TONE MAPPING

Configure the appropriate ACES filmic tone-mapping implementation supported by the installed Three.js version.

Use the native renderer implementation where possible.

For a custom pipeline, use a suitable ACES-inspired or ACES-compatible output transform and clearly distinguish the chosen implementation from a full ACES color-management workflow.

Implement controlled HDR-to-display conversion.

The system must provide:

- Highlight compression.
- Smooth highlight roll-off.
- Controlled contrast.
- Shadow preservation.
- Midtone balance.
- Display-referred output.
- Consistent color transformation.

Do not simply apply a contrast curve to an already display-referred image.

### PHASE 4: EXPOSURE MANAGEMENT

Implement configurable exposure controls.

Support:
- Global exposure.
- Scene-specific exposure presets.
- Optional exposure adjustment.
- Stable exposure across camera movement.

Avoid sudden brightness changes and excessive exposure compensation.

Do not use extreme exposure values to compensate for incorrectly configured light intensities.

Maintain a consistent relationship between light intensity, material response and final image brightness.

### PHASE 5: HIGHLIGHT PRESERVATION

Pay particular attention to bright industrial and sci-fi assets.

White-painted metal must retain:
- Panel divisions.
- Scratches.
- Roughness differences.
- Surface irregularities.
- Small structural details.

Metallic surfaces must retain meaningful reflections.

Emissive surfaces must remain visibly luminous without losing all surrounding detail.

Avoid clipping large portions of the image to pure white.

### PHASE 6: SHADOW AND MIDTONE BALANCE

Preserve details in darker mechanical assemblies.

Ensure dark surfaces retain:
- Panel structures.
- Mechanical separation.
- Material grain.
- Subtle reflections.
- Recessed geometry.

Avoid crushing dark regions into featureless black.

Maintain sufficient contrast between foreground, background and individual materials.

### PHASE 7: COLOR ACCURACY

Preserve the original intended material colors.

Avoid automatically introducing:
- Orange highlights.
- Teal shadows.
- Excessive saturation.
- Artificial warm color grading.
- Purple or green color shifts.
- Unnatural white balance.

ACES filmic tone mapping must not be confused with an arbitrary cinematic LUT.

If additional artistic grading is required, keep it as a separate configurable stage.

### PHASE 8: POST-PROCESSING ORDER

Inspect the complete rendering pipeline and establish a correct order.

Ensure that:
- Lighting is calculated in the appropriate working space.
- HDR information is preserved through intermediate passes.
- Bloom and other HDR effects operate before final display conversion when appropriate.
- Tone mapping is performed exactly once.
- Output color conversion is performed correctly.
- Final display output uses the correct color space.

Avoid applying tone mapping independently in multiple passes.

For custom shaders, ensure correct output conversion and integration with Three.js conventions.

### PHASE 9: MATERIAL AND LIGHTING VALIDATION

Use a representative test scene containing:

- White painted metal.
- Dark industrial metal.
- Polished metal.
- Glass.
- Concrete.
- Rubber.
- Emissive indicators.
- Bright directional lighting.
- HDR environment reflections.

Compare the same scene before and after implementation under identical lighting and camera settings.

Inspect both the full image and close-up material details.

### PHASE 10: PERFORMANCE AND PIPELINE STABILITY

Prefer native rendering functionality when sufficient.

Avoid unnecessary additional render passes.

Maintain correct render-target formats and prevent unnecessary HDR precision loss.

Ensure that the implementation does not break:
- Existing materials.
- Shadow rendering.
- Environment reflections.
- Transparency.
- Emissive materials.
- Post-processing.
- Shader compilation.

### PHASE 11: FINAL QUALITY VERIFICATION

Verify:

1. No double tone mapping.
2. No double gamma conversion.
3. Correct texture color-space assignments.
4. Smooth highlight roll-off.
5. Preserved white material details.
6. Visible dark material structure.
7. Natural metallic reflections.
8. Correct emissive brightness.
9. Consistent output across camera angles.
10. Stable and predictable exposure.

### DELIVERABLES

Provide:
- Complete renderer configuration.
- Correct color-space configuration.
- Tone-mapping integration.
- Post-processing compatibility.
- Exposure controls.
- Material validation scene.
- Before-and-after comparison.
- Verified implementation details.

### FINAL DIRECTIVE

Build a professional HDR-to-display rendering pipeline that produces controlled cinematic contrast and natural highlight compression.

Do not confuse ACES tone mapping with a complete cinematic color grade.

The objective is to make the existing Three.js scene look professionally rendered while preserving the actual physical appearance and color identity of every asset.