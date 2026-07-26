// crt.gdshader - full-screen CRT pass (scanlines, vignette, slight curvature tint).
//
// TEMPLATE: copy to shaders/postfx/crt.gdshader. Assign to a ColorRect that covers
// the screen, on a dedicated CanvasLayer above gameplay, with a BackBufferCopy
// earlier in draw order (see the chain example and the validator's rule W6).
//
// This is ONE of the two full-screen passes the budget allows
// (context/performance-budgets.md). Adding a second means merging or dropping
// something.
//
// Cost: one screen read, no loops, no branches on varying values. Passes
// shader_linter.py with zero findings.

shader_type canvas_item;

// Godot 4 removed the builtin SCREEN_TEXTURE: the read is a uniform with the hint.
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;

// Scanline density in lines across the screen height. 180-360 reads as CRT at 720p.
uniform float scanline_count : hint_range(0.0, 720.0) = 240.0;

// How dark the scanline gaps get. Above ~0.3 the image loses too much light.
uniform float scanline_strength : hint_range(0.0, 0.6) = 0.15;

// Vignette darkening at the corners.
uniform float vignette_strength : hint_range(0.0, 1.0) = 0.25;

// Slight warm/cool tint of the phosphor. Alpha scales how much tint is applied.
uniform vec4 phosphor_tint : source_color = vec4(1.0, 0.98, 0.95, 0.15);

// Global effect amount, so the whole pass can be faded out for a low-spec or
// accessibility setting without unloading the material.
uniform float amount : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec3 base = texture(screen_texture, SCREEN_UV).rgb;

	// Scanlines: a cheap sine over screen Y, no texture read.
	float lines = sin(SCREEN_UV.y * scanline_count * 3.14159265);
	float scan = 1.0 - scanline_strength * (0.5 + 0.5 * lines);

	// Vignette from squared distance to centre - no sqrt needed.
	vec2 centered = SCREEN_UV - vec2(0.5);
	float dist2 = dot(centered, centered);
	float vignette = 1.0 - vignette_strength * dist2 * 4.0;

	vec3 tinted = mix(base, base * phosphor_tint.rgb, phosphor_tint.a);
	vec3 result = tinted * scan * clamp(vignette, 0.0, 1.0);

	COLOR = vec4(mix(base, result, amount), 1.0);
}
