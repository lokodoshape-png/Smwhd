shader_type canvas_item;
// chão do mapa: apagado onde a fase está fechada, sem cor onde falta vencer, colorido e claro onde já venceu.
// ao vencer, uma onda de luz sai do portal e acende o chão por onde passa
uniform sampler2D v0 : filter_linear, repeat_disable; uniform sampler2D v1 : filter_linear, repeat_disable;
uniform float k = 1.0; uniform vec3 tom = vec3(0.62, 0.66, 0.9); uniform float t = 0.0; uniform vec2 origem = vec2(0.5); uniform float escuro = 1.0;
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	vec2 q = floor(UV * vec2(512.0, 288.0)); vec2 a = texture(v0, UV).rg; vec2 b = texture(v1, UV).rg; float d = distance(UV * vec2(1.78, 1.0), origem * vec2(1.78, 1.0));
	float o = clamp((k * 1.7 - min(d * 1.5, 0.7)) / 0.3 + (h(q) - 0.5) * 0.25 * step(0.01, k) * step(k, 0.99), 0.0, 1.0); vec2 g = mix(a, b, o);
	vec4 c = texture(TEXTURE, UV);
	float l = smoothstep(0.38, 0.62, g.g + (h(q) - 0.5) * 0.26); l = floor(l * 4.0 + 0.5) / 4.0;
	// escuridão: o chão vira quase preto, com fumaça que se mexe na borda e uma brasa vermelha no limite
	vec2 z = q / vec2(512.0, 288.0) * vec2(1.78, 1.0); float fumo = n(z * 16.0 + vec2(t * 0.10, t * 0.22)) * 0.6 + n(z * 38.0 + vec2(-t * 0.16, t * 0.40)) * 0.4;
	float cru = g.r * escuro + (fumo - 0.5) * 0.42; float fe = smoothstep(0.40, 0.62, cru); fe = floor(fe * 4.0 + 0.5) / 4.0; float brasa = smoothstep(0.30, 0.46, cru) * (1.0 - smoothstep(0.46, 0.66, cru)) * smoothstep(0.02, 0.2, g.r) * escuro;
	float y = dot(c.rgb, vec3(0.3, 0.55, 0.15)); vec3 triste = mix(vec3(y), c.rgb, 0.42) * tom;
	vec3 negro = vec3(y) * vec3(0.20, 0.155, 0.215) + vec3(0.012, 0.004, 0.014) + vec3(0.16, 0.012, 0.02) * smoothstep(0.62, 0.80, fumo) * y;
	float borda = max(l * (1.0 - l) * 4.0, o * (1.0 - o) * 4.0 * smoothstep(0.05, 0.7, abs(a.g - b.g) + abs(a.r - b.r))) * step(k, 0.98) * step(0.02, k); // faixa de luz enquanto a cor volta
	vec3 r = mix(mix(triste, min(c.rgb * 1.05, vec3(1.0)), l), negro, fe) + vec3(0.62, 0.06, 0.05) * floor(brasa * 4.0 + 0.5) / 4.0 * 0.55;
	COLOR = vec4(r + vec3(1.0, 0.9, 0.5) * borda * 0.5, c.a);
}
