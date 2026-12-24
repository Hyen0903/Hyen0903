shader_type canvas_item;
// 유리구슬: 안쪽 그림을 동그랗게 자르고, 가장자리를 휘고, 한 가지 빛으로 묶는다
uniform vec3 tint = vec3(1.0);
uniform float smear = 0.0;  // 젖은 물감처럼 번짐
uniform bool brush = false;  // 굵은 붓질
uniform float fog = 0.0;  // 김
uniform sampler2D ink : filter_linear;  // 김을 닦은 자리

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	vec2 uv = p * (1.0 - 0.10 * smoothstep(0.55, 1.0, r)) * 0.5 + 0.5;
	uv += smear * 0.035 * vec2(sin(uv.y * 21.0 + TIME * 2.0), cos(uv.x * 17.0 - TIME * 1.7));
	vec3 c = texture(TEXTURE, uv).rgb;
	if (brush) {  // 네 귀퉁이 가운데 가장 고른 쪽의 색을 고른다(구와하라). 색이 뭉쳐 붓 자국이 된다
		float low = 9.0;
		for (int q = 0; q < 4; q++) {
			vec2 dir = vec2(float(q % 2) * 2.0 - 1.0, float(q / 2) * 2.0 - 1.0) * TEXTURE_PIXEL_SIZE * 2.6;
			vec3 m = vec3(0.0), s = vec3(0.0);
			for (int i = 0; i < 9; i++) {
				vec3 t = texture(TEXTURE, uv + dir * vec2(float(i % 3), float(i / 3))).rgb;
				m += t / 9.0;
				s += t * t / 9.0;
			}
			float e = dot(s - m * m, vec3(1.0));
			if (e < low) {
				low = e;
				c = m;
			}
		}
	}
	c = mix(c, vec3(dot(c, vec3(0.3, 0.6, 0.1))), 0.12) * tint;
	c = mix(c, vec3(0.80, 0.85, 0.88), fog * 0.72 * (1.0 - texture(ink, UV).a));
	c *= 1.0 - 0.62 * pow(smoothstep(0.62, 1.0, r), 2.2) * (0.75 + 0.35 * p.y);
	c += vec3(0.75, 0.85, 0.95) * (0.42 * smoothstep(0.93, 0.985, r) * smoothstep(0.35, -0.9, p.y + p.x * 0.4));
	float shine = smoothstep(0.17, 0.0, abs(length(p - vec2(0.12, 0.14)) - 0.98)) * smoothstep(0.55, 0.95, dot(normalize(p + vec2(0.0001)), normalize(vec2(-0.75, -0.66))));
	c += shine * 0.34;
	COLOR = vec4(c, 1.0 - smoothstep(0.985, 1.0, r));
}
