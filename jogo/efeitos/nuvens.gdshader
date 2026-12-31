shader_type canvas_item;
// nuvens de chuva da neblina: a figura guarda só o tom (contorno + 5 degraus); a cor vem do mundo.
// o corpo deixa ver o cenário, o contorno fica firme e o clarão do raio (cor.g) acende primeiro o topo. cor.b = ponto do próprio raio ou da chuva
uniform vec3 escura = vec3(0.2, 0.18, 0.35); uniform vec3 clara = vec3(0.6, 0.6, 0.8);
varying vec4 m;
void vertex() { m = COLOR; }
void fragment() {
	vec4 c = texture(TEXTURE, UV); vec3 raio = mix(clara, vec3(0.86, 0.93, 1.0), 0.65);
	if (m.b > 0.5) { COLOR = vec4(mix(mix(clara, vec3(0.35, 0.62, 1.0), 0.7), vec3(1.0), m.r), m.a); }
	else {
		vec3 cor = mix(escura * 0.78, mix(escura, clara, 0.66), pow(smoothstep(0.1, 0.95, c.r), 1.1)); float corpo = mix(0.90, 0.97, c.r);
		if (c.r < 0.1) { cor = escura * 0.55; corpo = 1.0; }
		cor = mix(cor, mix(raio, vec3(1.0), c.r * 0.7), m.g * (0.18 + 0.72 * c.r) * step(0.1, c.r));
		COLOR = vec4(cor, c.a * m.a * corpo);
	}
}
