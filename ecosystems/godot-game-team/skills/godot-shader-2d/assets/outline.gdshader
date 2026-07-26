// outline.gdshader - dynamic sprite outline (selection, hover, danger).
//
// TEMPLATE: copy to shaders/outline.gdshader.
//
// EXPECTED LINTER RESULT: H10 (many texture reads) at the default threshold of 4.
// An outline is inherently a neighborhood operation: it needs the sprite plus one
// read per direction. That is a real cost, not a mistake, so it is declared here
// instead of hidden - run the linter with --max-texture-reads 6 for outline
// shaders, and keep the effect off the lowest tier if the capture says so.
//
// Requirement: the sprite must have padding around the artwork, or the outline is
// clipped by the texture edge. In the import settings, or by authoring 2 px of
// transparent margin. This is the most common "the outline is cut off" cause.

shader_type canvas_item;

uniform vec4 outline_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);

// Width in pixels. Converted to UV space with TEXTURE_PIXEL_SIZE so one material
// works for sprites of any size.
uniform float outline_width : hint_range(0.0, 8.0) = 1.0;

// 0 = outline only outside the silhouette, 1 = also tint the sprite edge.
uniform float inner_blend : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	vec2 offset = TEXTURE_PIXEL_SIZE * outline_width;

	// Four cardinal reads: the cheapest outline that still looks closed.
	float up = texture(TEXTURE, UV + vec2(0.0, -offset.y)).a;
	float down = texture(TEXTURE, UV + vec2(0.0, offset.y)).a;
	float left = texture(TEXTURE, UV + vec2(-offset.x, 0.0)).a;
	float right = texture(TEXTURE, UV + vec2(offset.x, 0.0)).a;

	float neighbors = max(max(up, down), max(left, right));

	// Outline lives where the sprite is transparent but a neighbor is not.
	float outline = clamp(neighbors - tex.a, 0.0, 1.0);

	vec3 rgb = mix(tex.rgb, outline_color.rgb, max(outline, tex.a * inner_blend * outline_color.a));
	float alpha = max(tex.a, outline * outline_color.a);

	COLOR = vec4(rgb, alpha);
}
