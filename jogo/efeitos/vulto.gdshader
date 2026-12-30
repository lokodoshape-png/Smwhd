shader_type canvas_item;
// o Riky atrás de alguma coisa: silhueta clara com contorno, para nunca perdê-lo de vista
uniform float a = 0.0;
void fragment() {
	float m = texture(TEXTURE, UV).a; float v = 0.0;
	for (int i = 0; i < 4; i++) { vec2 o = i == 0 ? vec2(1, 0) : (i == 1 ? vec2(-1, 0) : (i == 2 ? vec2(0, 1) : vec2(0, -1))); v = max(v, 1.0 - texture(TEXTURE, UV + o * TEXTURE_PIXEL_SIZE * 1.5).a); }
	vec3 c = texture(TEXTURE, UV).rgb; float l = dot(c, vec3(.3, .59, .11));
	vec3 r = mix(vec3(.28, .74, 1.0), vec3(.80, .97, 1.0), l);
	COLOR = vec4(mix(r, vec3(1.0), step(.5, v)), step(.5, m) * mix(.58, .95, step(.5, v)) * a);
}
