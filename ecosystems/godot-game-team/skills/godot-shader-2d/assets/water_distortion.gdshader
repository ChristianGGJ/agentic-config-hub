// water_distortion.gdshader - screen-reading refraction for water, heat, and
// shockwaves.
//
// TEMPLATE: copy to shaders/water_distortion.gdshader and assign it to a ColorRect
// or a Sprite2D covering the distorted area.
//
// REQUIRED SETUP (context/render-pipeline-facts.md):
//   1. Godot 4 removed the builtin SCREEN_TEXTURE. The screen read is a uniform
//      carrying hint_screen_texture (declared below).
//   2. In 2D, a BackBufferCopy node must sit BEFORE this item in draw order so
//      there is a back buffer to read. Without it the read returns garbage or
//      nothing. VERIFY the exact requirement against the installed 4.5 build.
//   3. Each screen read costs bandwidth: the budget allows 2 full-screen passes
//      (context/performance-budgets.md). This shader is one of them.
//
// Cost: two texture reads, no loops, no branches. Passes shader_linter.py with
// zero findings.

shader_type canvas_item;

// The screen read. repeat_disable + filter_linear avoid edge artifacts when the
// distortion samples outside the visible area.
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;

// Scrolling noise that drives the distortion. A seamless NoiseTexture2D.
uniform sampler2D noise_texture : repeat_enable, filter_linear;

// Distortion strength in screen UV units. Values above ~0.02 read as "broken
// glass" rather than water.
uniform float strength : hint_range(0.0, 0.05) = 0.01;

// Scroll speed of the noise, in UV units per second.
uniform float speed : hint_range(0.0, 2.0) = 0.25;

// Tiling of the noise across the surface.
uniform float noise_scale : hint_range(0.5, 8.0) = 2.0;

// Water tint applied after refraction; alpha controls how much tint is mixed.
uniform vec4 tint : source_color = vec4(0.5, 0.8, 1.0, 0.25);

void fragment() {
	// Two scrolling lookups from ONE texture read: offset the second axis by a
	// constant so the distortion does not look like a single sliding sheet.
	vec2 noise_uv = UV * noise_scale + vec2(TIME * speed, TIME * speed * 0.5);
	vec2 noise = texture(noise_texture, noise_uv).rg;

	// Center the noise around zero so it pushes both ways.
	vec2 offset = (noise - vec2(0.5)) * 2.0 * strength;

	vec3 refracted = texture(screen_texture, SCREEN_UV + offset).rgb;
	vec3 tinted = mix(refracted, tint.rgb, tint.a);

	COLOR = vec4(tinted, 1.0);
}
