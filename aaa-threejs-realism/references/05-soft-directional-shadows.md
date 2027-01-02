# MODULE 05: SOFT DIRECTIONAL SHADOWS
## AAA Shadow Mapping, Penumbra Simulation and Natural Light Occlusion

### ROLE

Act as a senior real-time lighting engineer specializing in shadow mapping, PCF filtering, shadow bias optimization, light transport and real-time rendering performance.

Implement an advanced directional shadow system in the existing Three.js scene.

The objective is to produce stable, naturally soft and physically believable shadows that communicate object scale, light direction, structural depth and contact with the environment.

### PHASE 1: LIGHTING AUDIT

Inspect:
- Existing directional lights.
- Shadow-casting light configuration.
- Shadow map resolution.
- Shadow camera projection.
- Shadow camera frustum.
- Light direction.
- Existing ambient illumination.
- Mesh castShadow and receiveShadow settings.
- Renderer shadow configuration.
- Existing shadow filtering.

Do not introduce redundant directional lights or duplicate shadow systems.

### PHASE 2: SHADOW MAPPING IMPLEMENTATION

Configure an appropriate directional shadow mapping pipeline.

Implement:
- Shadow camera configuration.
- Appropriate near and far planes.
- Optimized orthographic shadow bounds.
- Suitable shadow map resolution.
- Correct light direction.
- Proper object shadow-casting configuration.

Use tight shadow camera bounds around the relevant scene geometry to improve effective shadow resolution.

Avoid unnecessarily oversized shadow maps.

### PHASE 3: SOFT SHADOW FILTERING

Implement a suitable filtering technique.

Consider:

**PCF**

Percentage-closer filtering for soft shadow transitions through multiple depth comparisons.

**PCFSoftShadowMap**

Use when appropriate for the installed Three.js version and existing renderer.

**Poisson disk sampling**

Use carefully distributed samples to reduce obvious grid patterns.

**PCSS-style filtering**

Where practical, implement contact-hardening shadows that approximate penumbra size according to blocker distance and light source characteristics.

Do not claim physically accurate area-light shadows from a simple fixed blur kernel.

### PHASE 4: NATURAL SHADOW CHARACTERISTICS

Shadows must communicate the relationship between:
- Light source direction.
- Object height.
- Object dimensions.
- Contact with surrounding surfaces.
- Relative distance between occluders and receivers.

Implement appropriate softness.

Contact regions should remain relatively defined, while distant shadow boundaries may become softer.

Avoid uniformly blurred shadows.

### PHASE 5: SHADOW BIAS CORRECTION

Carefully tune:
- depth bias.
- normal bias.
- shadow camera clipping.
- filtering radius.
- shadow acne prevention.

Prevent:
- Shadow acne.
- Detached shadows.
- Peter-panning.
- Incorrect self-shadowing.
- Light leaking.
- Unstable shadow boundaries.

Do not solve shadow artifacts by applying excessively large bias values.

### PHASE 6: COMPLEX ASSET SUPPORT

Ensure complex assets cast and receive shadows correctly.

Test:
- Thin mechanical supports.
- Ladders.
- Railings.
- Pipes.
- Window recesses.
- Layered armor.
- Overlapping panels.
- Small mechanical components.
- Large architectural structures.

Ensure thin geometry is not unnecessarily excluded from shadow casting.

### PHASE 7: SHADOW STABILITY

Maintain stable shadow appearance during camera movement.

Avoid sudden resolution changes, flickering, shadow swimming and noticeable shadow-map transitions.

If cascaded shadow maps are necessary, implement appropriate cascade boundaries and transitions.

Do not introduce cascaded shadow complexity when a single optimized shadow map is sufficient.

### PHASE 8: PERFORMANCE

Optimize shadow rendering for real-time scenes.

Control:
- Shadow map resolution.
- Filtering sample count.
- Shadow-casting light count.
- Shadow camera bounds.
- Caster visibility.
- Shadow update frequency.

Avoid unnecessary shadow updates for static objects when supported by the rendering architecture.

### PHASE 9: VISUAL VALIDATION

Test under different directional light elevations and angles.

Verify contact with the ground, self-shadowing, shadow softness and structural depth.

Compare against the original scene using identical camera and lighting positions.

### DELIVERABLES

Provide complete shadow configuration, filtering implementation, reusable light setup utilities and verification results.

### FINAL DIRECTIVE

Create shadows that make assets feel physically grounded and structurally complex.

Softness must be controlled by plausible lighting conditions rather than an indiscriminate blur effect.