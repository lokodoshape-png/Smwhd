shader_type canvas_item;
// neblina das partes trancadas: nuvem em blocos de pixel, que anda devagar e some quando a fase abre
uniform sampler2D v0 : filter_linear, repeat_disable; uniform sampler2D v1 : filter_linear, repeat_disable;
uniform float k = 1.0; uniform float t = 0.0; uniform vec3 escura = vec3(0.2, 0.18, 0.35); uniform vec3 clara = vec3(0.6, 0.6, 0.8);
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * vec2(512.0, 288.0)) / vec2(512.0, 288.0); vec2 q = p * vec2(16.0, 9.0);
	float f = mix(texture(v0, p).r, texture(v1, p).r, k);
	if (f < 0.02) discard;
	float a = n(q * 0.9 + vec2(t * 0.05, 0.0)) * 0.55 + n(q * 2.1 - vec2(t * 0.08, t * 0.02)) * 0.3 + n(q * 4.6 + vec2(t * 0.1, 0.0)) * 0.15;
	float c = smoothstep(0.36, 0.60, f + (a - 0.5) * 0.42); c = floor(c * 5.0 + 0.5) / 5.0;
	float l = floor(smoothstep(0.25, 0.75, a + (n(q * 0.9 + vec2(t * 0.05, 0.12)) - n(q * 0.9 + vec2(t * 0.05, -0.12))) * 0.5) * 5.0 + 0.5) / 5.0;
	COLOR = vec4(mix(escura, clara, l), c);
}
