shader_type canvas_item;
// Filtros de tela: 1 CRT, 2 retro amarelado, 3 portatil verde, 4 VHS, 5 pixel grande, 6 cores vivas, 7 preto e branco
uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear;
uniform int modo = 0;
float azar(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float bayer(vec2 p) { ivec2 q = ivec2(mod(p, 4.0)); int m[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5}; return (float(m[q.x + q.y * 4]) + .5) / 16.0 - .5; }
void fragment() {
	vec2 uv = SCREEN_UV; vec2 px = SCREEN_PIXEL_SIZE; vec2 res = 1.0 / px; float alt = res.y; vec3 c;
	if (modo == 1) {
		// linhas presas aos pixels da tela (passo inteiro): sem ondas nem faixas tortas em nenhuma resolucao, e sem entortar a imagem, para o toque cair no lugar certo
		float P = max(3.0, floor(alt / 270.0 + .5)); vec2 e = vec2(px.x * alt / 2600.0, 0.0);
		c = vec3(texture(tela, uv + e).r, texture(tela, uv).g, texture(tela, uv - e).b);
		vec3 g = vec3(0.0); for (int i = -2; i <= 2; i++) { g += texture(tela, uv + vec2(float(i) * px.x * alt / 300.0, 0.0)).rgb; } g /= 5.0; c = c * .93 + g * .08;
		float y = mod(floor(FRAGCOORD.y), P) / P; float s = .5 + .5 * cos((y + .5 / P) * 6.2831853); float lum = clamp(dot(c, vec3(.3, .6, .1)), 0.0, 1.0); c *= 1.0 - s * mix(.34, .12, lum);
		float t = floor(mod(floor(FRAGCOORD.x / max(1.0, floor(alt / 540.0))), 3.0) + .5); c *= vec3(t < .5 ? 1.07 : .965, abs(t - 1.0) < .5 ? 1.07 : .965, t > 1.5 ? 1.07 : .965);
		c *= 1.12; vec2 b = abs(uv - .5) * 2.0; c *= 1.0 - .30 * pow(clamp(max(b.x, b.y), 0.0, 1.0), 9.0) - .16 * dot(b * b, b * b) * .5;
		vec2 asp = vec2(res.x / alt, 1.0); vec2 cn = max(b * asp - (asp - .07), 0.0); c *= 1.0 - smoothstep(.066, .072, length(cn));
	} else if (modo == 2) {
		c = texture(tela, uv).rgb; float l = dot(c, vec3(.3, .59, .11)); c = mix(c, vec3(l) * vec3(1.12, .96, .68), .52); c = c * vec3(1.04, .97, .78) * .88 + vec3(.085, .062, .025);
		c += (azar(floor(uv * res / 2.0) + floor(TIME * 12.0)) - .5) * .05; vec2 b = uv * (1.0 - uv); c *= mix(.62, 1.05, clamp(pow(b.x * b.y * 15.0, .35), 0.0, 1.0));
	} else if (modo == 3) {
		float k = max(2.0, floor(alt / 216.0)); vec2 q = floor(uv * res / k); c = texture(tela, (q + .5) * k * px).rgb; float l = pow(dot(c, vec3(.32, .56, .12)), .82) + bayer(q) * .16; int i = int(clamp(floor(l * 4.0), 0.0, 3.0));
		vec3 pal[4] = {vec3(.07, .16, .09), vec3(.20, .38, .20), vec3(.52, .66, .24), vec3(.80, .88, .52)}; c = pal[i]; vec2 f = fract(uv * res / k); c *= (f.x < 1.01 / k || f.y < 1.01 / k) ? .93 : 1.0;
	} else if (modo == 4) {
		float y = uv.y; float tr = step(.985, azar(vec2(floor(y * 90.0), floor(TIME * 9.0)))) * .008; float faixa = smoothstep(.0, .03, abs(fract(TIME * .11) - y)); uv.x += (azar(vec2(floor(y * alt / 3.0), floor(TIME * 24.0))) - .5) * .0011 + tr + (1.0 - faixa) * .006 * sin(y * 400.0);
		float s = 2.6 * px.x * alt / 720.0; vec3 a = texture(tela, uv + vec2(s, 0.0)).rgb; vec3 m = texture(tela, uv).rgb; vec3 b = texture(tela, uv - vec2(s * 1.4, 0.0)).rgb; c = vec3(a.r, m.g, b.b); float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, .84) * vec3(1.03, .99, 1.04) + vec3(.035, .025, .05);
		c += (azar(floor(uv * res / 2.0) + fract(TIME) * 91.0) - .5) * .085; c *= .95 + .05 * cos(uv.y * alt * 1.57); c += (1.0 - faixa) * .06;
	} else if (modo == 5) {
		float k = max(2.0, floor(alt / 240.0)); vec2 q = floor(uv * res / k); c = texture(tela, (q + .5) * k * px).rgb; c = floor(c * 15.0 + .5 + bayer(q) * .9) / 15.0;
	} else if (modo == 6) {
		c = texture(tela, uv).rgb; float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, 1.34); c = mix(c, c * c * (3.0 - 2.0 * c), .42);
	} else {
		c = texture(tela, uv).rgb; float l = dot(c, vec3(.3, .59, .11)); l = mix(l, l * l * (3.0 - 2.0 * l), .5); c = vec3(l); c += (azar(floor(uv * res / 2.0) + floor(TIME * 12.0)) - .5) * .05; vec2 b = uv * (1.0 - uv); c *= mix(.55, 1.06, clamp(pow(b.x * b.y * 15.0, .35), 0.0, 1.0));
	}
	COLOR = vec4(c, 1.0);
}
