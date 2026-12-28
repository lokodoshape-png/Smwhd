shader_type canvas_item;
// Acabamento da imagem: foco (perto e longe desfocados), luzes, brilho, cor do mundo e vinheta.
uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec3 amb = vec3(1.0);
uniform vec4 luz[12];
uniform vec3 lcor[12];
uniform int nl = 0;
uniform float asp = 1.78;
uniform vec3 clara = vec3(1.0);
uniform vec3 escura = vec3(0.0);
uniform float brilho = 0.6;
uniform float foco = 0.0;
uniform float vinheta = 0.24;
vec3 am(vec2 u, float l, vec2 px) { vec2 p = exp2(l) * px * 0.5; return (textureLod(tela, u + vec2(p.x, p.y), l).rgb + textureLod(tela, u + vec2(-p.x, p.y), l).rgb + textureLod(tela, u + vec2(p.x, -p.y), l).rgb + textureLod(tela, u - p, l).rgb) * 0.25; }
void fragment() {
	vec2 uv = SCREEN_UV;
	float d = (smoothstep(0.10, 0.0, uv.y) * 0.4 + smoothstep(0.93, 1.0, uv.y) * 0.6) * foco;
	vec3 c = textureLod(tela, uv, 0.0).rgb;
	if (d > 0.02) c = mix(c, am(uv, d * 2.4, SCREEN_PIXEL_SIZE), min(1.0, d * 3.0));
	vec3 b = am(uv, 3.0, SCREEN_PIXEL_SIZE) * 0.4 + am(uv, 4.6, SCREEN_PIXEL_SIZE) * 0.35 + am(uv, 6.0, SCREEN_PIXEL_SIZE) * 0.25;
	vec3 l = amb;
	for (int i = 0; i < nl; i++) { float k = max(0.0, 1.0 - length((uv - luz[i].xy) * vec2(asp, 1.0)) / luz[i].z); l += lcor[i] * k * k * luz[i].w; }
	float cl = smoothstep(0.42, 0.85, max(c.g, c.b)) * step(c.r, c.b * 1.12 + 0.02); // agua, ceu e neve recebem o brilho, mas nao a cor da luz
	l = min(l, amb + vec3(0.62)); l = mix(l, vec3(dot(l, vec3(0.2, 0.5, 0.3))), cl * 0.92);
	c *= l;
	c += max(b * l - vec3(0.50), vec3(0.0)) * brilho * 0.8 + b * l * 0.08 * brilho;
	c = mix(c, 0.72 + 0.28 * (1.0 - exp(-(c - 0.72) / 0.28)), step(0.72, c));
	float g = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(g), c, 1.04);
	c = mix(c, c * c * (3.0 - 2.0 * clamp(c, 0.0, 1.0)), 0.10);
	c = c * mix(vec3(1.0), clara, smoothstep(0.25, 0.9, g)) + escura * (1.0 - smoothstep(0.0, 0.5, g));
	vec2 v = uv - 0.5; c *= 1.0 - vinheta * smoothstep(0.25, 0.95, dot(v, v) * 2.0);
	COLOR = vec4(c, 1.0);
}
