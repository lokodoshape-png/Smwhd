shader_type canvas_item;
// véu fino por baixo das nuvens: deixa o terreno aparecer de leve, com faixas de bruma que correm
uniform sampler2D v0 : filter_linear, repeat_disable; uniform sampler2D v1 : filter_linear, repeat_disable;
uniform float k = 1.0; uniform float t = 0.0; uniform vec3 escura = vec3(0.2, 0.18, 0.35); uniform vec3 clara = vec3(0.6, 0.6, 0.8);
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * vec2(1024.0, 576.0)) / vec2(1024.0, 576.0); float f = mix(texture(v0, p).r, texture(v1, p).r, k);
	if (f < 0.02) discard;
	vec2 q = p * vec2(16.0, 9.0); float a = n(q * vec2(0.8, 2.4) + vec2(t * 0.12, 0.0)) * 0.6 + n(q * vec2(1.9, 5.0) + vec2(t * 0.22, 3.0)) * 0.4;
	// some bem antes da borda (quem desenha o contorno são as nuvens) e puxa pro tom claro: bruma com luz, nunca uma chapa lisa
	float c = smoothstep(0.55, 1.0, f + (a - 0.5) * 0.45); COLOR = vec4(mix(escura, clara, 0.42 + a * 0.45), c * (0.16 + a * 0.42));
}
