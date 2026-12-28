shader_type canvas_item;
// Contornos lisos no estilo xBRZ: le a arte na grade original de pixels e arredonda as diagonais no proprio sprite
uniform float liga = 0.0;
float dif(vec4 a, vec4 b) { vec3 d = a.rgb * a.a - b.rgb * b.a; float y = dot(abs(d), vec3(.35, .5, .25)); return y * 1.2 + abs(a.a - b.a) * 1.4; }
vec4 pre(sampler2D t, vec2 p, vec2 g) { vec4 c = textureLod(t, (p + .5) * g, 0.0); return c; }
void fragment() {
	vec2 tam = 1.0 / TEXTURE_PIXEL_SIZE; vec4 cor;
	{ // borda do pixel com no maximo um ponto de tela de transicao: nitido parado e em movimento
		vec2 pt = UV * tam; vec2 w = max(fwidth(pt), vec2(1e-4)); vec2 b = floor(pt - .5); vec2 f = clamp((pt - .5 - b - .5) / min(w, vec2(1.0)) + .5, 0.0, 1.0);
		if (abs(tam.x - 4080.0) > 1.0) { cor = textureLod(TEXTURE, (floor(pt) + .5) * TEXTURE_PIXEL_SIZE, 0.0); }
		else {
			vec4 A = textureLod(TEXTURE, (b + .5) * TEXTURE_PIXEL_SIZE, 0.0); vec4 B = textureLod(TEXTURE, (b + vec2(1.5, .5)) * TEXTURE_PIXEL_SIZE, 0.0); vec4 C = textureLod(TEXTURE, (b + vec2(.5, 1.5)) * TEXTURE_PIXEL_SIZE, 0.0); vec4 D = textureLod(TEXTURE, (b + 1.5) * TEXTURE_PIXEL_SIZE, 0.0);
			A.rgb *= A.a; B.rgb *= B.a; C.rgb *= C.a; D.rgb *= D.a; vec4 r = mix(mix(A, B, f.x), mix(C, D, f.x), f.y); cor = r.a > .003 ? vec4(r.rgb / r.a, r.a) : vec4(0.0);
		}
	}
	if (liga > .5 && tam.x > 90.0) {
		float k = abs(tam.x - 4080.0) < 1.0 ? 2.0 : abs(tam.x - 4092.0) < 1.0 ? 3.0 : tam.x > 4000.0 || (tam.x > 3000.0 && tam.y < 400.0) || abs(tam.x - 192.0) < .6 || abs(tam.x - 288.0) < .6 ? 3.0 : 0.0;
		if (k > 0.0) {
			vec2 g = k * TEXTURE_PIXEL_SIZE; vec2 p = UV / g; vec2 b = floor(p); vec2 f = p - b; vec2 s = vec2(f.x > .5 ? 1.0 : -1.0, f.y > .5 ? 1.0 : -1.0); vec2 q = abs(f - .5);
			vec4 Eo = pre(TEXTURE, b, g); vec4 F = pre(TEXTURE, b + vec2(s.x, 0.0), g); vec4 H = pre(TEXTURE, b + vec2(0.0, s.y), g); vec4 I = pre(TEXTURE, b + s, g);
			vec4 C = pre(TEXTURE, b + vec2(s.x, -s.y), g); vec4 G = pre(TEXTURE, b + vec2(-s.x, s.y), g); vec4 B = pre(TEXTURE, b + vec2(0.0, -s.y), g); vec4 D = pre(TEXTURE, b + vec2(-s.x, 0.0), g);
			vec4 F4 = pre(TEXTURE, b + vec2(2.0 * s.x, 0.0), g); vec4 H5 = pre(TEXTURE, b + vec2(0.0, 2.0 * s.y), g); vec4 I4 = pre(TEXTURE, b + s + vec2(s.x, 0.0), g); vec4 I5 = pre(TEXTURE, b + s + vec2(0.0, s.y), g);
			float hf = dif(Eo, C) + dif(Eo, G) + dif(I, F4) + dif(I, H5) + 4.0 * dif(H, F); float ei = dif(H, D) + dif(H, I5) + dif(F, I4) + dif(F, B) + 4.0 * dif(Eo, I);
			cor = Eo;
			if (hf < ei && dif(Eo, F) + dif(Eo, H) > .10) {
				vec4 n = dif(Eo, F) <= dif(Eo, H) ? F : H; float fg = dif(F, G); float hc = dif(H, C); float lim = q.x + q.y;
				float d = lim - .5; if (fg * 2.0 <= hc) { d = max(d, q.x * .5 + q.y - .5 + .02); } if (hc * 2.0 <= fg) { d = max(d, q.x + q.y * .5 - .5 + .02); }
				float aa = max(fwidth(p.x) * .75, .02); float m = smoothstep(-aa, aa, d - .0);
				vec4 z = vec4(Eo.rgb * Eo.a, Eo.a); vec4 w = vec4(n.rgb * n.a, n.a); vec4 r = mix(z, w, m); cor = r.a > .003 ? vec4(r.rgb / r.a, r.a) : vec4(Eo.rgb, 0.0);
			}
		}
	}
	COLOR = cor * COLOR;
}
