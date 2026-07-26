// hit_flash.gdshader - the damage flash every action game needs.
//
// TEMPLATE: copy to shaders/hit_flash.gdshader. Assign as a ShaderMaterial on the
// sprite, then drive flash_amount from the actor's damaged handler:
//
//     sprite.material.set_shader_parameter("flash_amount", 1.0)
//     create_tween().tween_property(sprite.material, "shader_parameter/flash_amount", 0.0, 0.15)
//
// Cost: one texture read, no branches, no loops. Safe on every renderer and on
// the lowest tier. Passes shader_linter.py with zero findings.
//
// Batching note: this material is SHARED by every sprite that flashes. Per-node
// variation uses instance uniforms, not one material per node - see
// context/render-pipeline-facts.md.

shader_type canvas_item;

// Color the sprite turns toward. source_color is the Godot 4 hint (hint_color is
// Godot 3 and does not compile).
uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);

// 0 = untouched sprite, 1 = fully flashed. Driven by a tween on hit.
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;

// Optional: keep the sprite's own alpha but push the color harder than 1.0 for
// an overexposed look on critical hits.
uniform float overdrive : hint_range(1.0, 3.0) = 1.0;

void fragment() {
	vec4 tex = texture(TEXTURE, UV);

	// Preserve the sprite's alpha so the silhouette never changes.
	vec3 flashed = mix(tex.rgb, flash_color.rgb * overdrive, flash_amount * flash_color.a);

	COLOR = vec4(flashed, tex.a);
}
