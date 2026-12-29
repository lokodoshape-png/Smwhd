shader_type canvas_item;
// chão do mapa: triste onde a fase ainda não foi vencida, colorido e claro onde já foi
uniform sampler2D v0 : filter_linear, repeat_disable; uniform sampler2D v1 : filter_linear, repeat_disable;
uniform float k = 1.0; uniform vec3 tom = vec3(0.62, 0.66, 0.9); uniform float t = 0.0;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 g = mix(texture(v0, UV).rg, texture(v1, UV).rg, k);
	vec4 c = texture(TEXTURE, UV); vec2 q = floor(UV * vec2(512.0, 288.0));
	float l = smoothstep(0.38, 0.62, g.g + (h(q) - 0.5) * 0.26); l = floor(l * 4.0 + 0.5) / 4.0;
	float y = dot(c.rgb, vec3(0.3, 0.55, 0.15)); vec3 triste = mix(vec3(y), c.rgb, 0.42) * tom;
	float borda = l * (1.0 - l) * 4.0 * step(k, 0.98) * step(0.02, k); // faixa de luz enquanto a cor volta
	COLOR = vec4(mix(triste, min(c.rgb * 1.05, vec3(1.0)), l) + vec3(1.0, 0.9, 0.5) * borda * 0.5, c.a);
}
