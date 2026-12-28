shader_type canvas_item;
// Pixel nitido em qualquer tamanho: cada ponto da arte fica chapado, com no maximo um ponto de tela de transicao. g = pontos da textura por pixel de arte
uniform float g = 1.0;
void fragment() {
	vec2 k = g * TEXTURE_PIXEL_SIZE; vec2 pt = UV / k; vec2 w = clamp(fwidth(pt), vec2(1e-4), vec2(1.0)); vec2 b = floor(pt - .5); vec2 f = clamp((pt - .5 - b - .5) / w + .5, 0.0, 1.0);
	vec4 A = textureLod(TEXTURE, (b + .5) * k, 0.0); vec4 B = textureLod(TEXTURE, (b + vec2(1.5, .5)) * k, 0.0); vec4 C = textureLod(TEXTURE, (b + vec2(.5, 1.5)) * k, 0.0); vec4 D = textureLod(TEXTURE, (b + 1.5) * k, 0.0);
	A.rgb *= A.a; B.rgb *= B.a; C.rgb *= C.a; D.rgb *= D.a; vec4 r = mix(mix(A, B, f.x), mix(C, D, f.x), f.y); COLOR = vec4(r.a > .003 ? r.rgb / r.a : vec3(0.0), r.a) * COLOR;
}
