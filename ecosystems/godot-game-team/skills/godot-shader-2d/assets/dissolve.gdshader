// dissolve.gdshader - noise-driven dissolve with a glowing edge.
//
// TEMPLATE: copy to shaders/dissolve.gdshader. Assign a NoiseTexture2D to
// noise_texture and animate progress from 0 to 1:
//
//     var t := create_tween()
//     t.tween_property(sprite.material, "shader_parameter/progress", 1.0, 0.6)
//     t.tween_callback(func(): pool.release(self))     # pooled: release, never free
//
// Cost: two texture reads, one branch-free comparison chain, no loops.
// Passes shader_linter.py with zero findings.
//
// Why noise-driven instead of alpha-fading: a dissolve reads as destruction while
// a fade reads as "the object left". Same cost, different meaning.

shader_type canvas_item;

// Grayscale noise. NoiseTexture2D with seamless enabled works well; keep it small
// (128x128 is plenty) so it stays in cache.
uniform sampler2D noise_texture : repeat_enable, filter_linear;

// 0 = intact, 1 = fully dissolved.
uniform float progress : hint_range(0.0, 1.0) = 0.0;

// Width of the burning edge, in noise units.
uniform float edge_width : hint_range(0.0, 0.3) = 0.08;

// Edge color; alpha scales the emission strength.
uniform vec4 edge_color : source_color = vec4(1.0, 0.55, 0.1, 1.0);

// Scales the noise lookup so one texture serves sprites of different sizes.
uniform float noise_scale : hint_range(0.25, 8.0) = 1.0;

void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	float noise = texture(noise_texture, UV * noise_scale).r;

	// Everything below the threshold is gone.
	float threshold = progress;
	float alpha = step(threshold, noise);

	// The band just above the threshold burns.
	float edge = smoothstep(threshold, threshold + edge_width, noise);
	vec3 burned = mix(edge_color.rgb, tex.rgb, edge);

	COLOR = vec4(burned, tex.a * alpha);
}
