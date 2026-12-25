shader_type canvas_item;
// 유리구슬: 안쪽 그림을 동그랗게 자르고, 가장자리를 휘고, 상자마다 다른 유리를 씌운다
global uniform int look;  // 1 유화, 2 종이, 3 수채화, 4 인형, 5 밤, 6 카드
uniform vec3 tint = vec3(1.0);
uniform float smear = 0.0;  // 젖은 물감처럼 번짐
uniform float brush = 1.0;  // 붓 굵기
uniform float fog = 0.0;  // 김
uniform sampler2D ink : filter_linear;  // 김을 닦은 자리
uniform vec3 page = vec3(0.985, 0.975, 0.95);

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1137));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// 네 귀퉁이 가운데 가장 고른 쪽의 색을 고른다(구와하라). 색이 뭉친다
vec3 lump(sampler2D tex, vec2 texel, vec2 uv, float wide) {
	vec3 c = vec3(0.0);
	float low = 9.0;
	for (int q = 0; q < 4; q++) {
		vec2 dir = vec2(float(q % 2) * 2.0 - 1.0, float(q / 2) * 2.0 - 1.0) * texel * wide;
		vec3 m = vec3(0.0), s = vec3(0.0);
		for (int i = 0; i < 9; i++) {
			vec3 t = texture(tex, uv + dir * vec2(float(i % 3), float(i / 3))).rgb;
			m += t / 9.0;
			s += t * t / 9.0;
		}
		float e = dot(s - m * m, vec3(1.0));
		if (e < low) {
			low = e;
			c = m;
		}
	}
	return c;
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float turn = atan(p.y, p.x);
	vec2 uv = p * (1.0 - (look == 4 ? 0.10 : 0.07) * smoothstep(0.55, 1.0, r)) * 0.5 + 0.5;
	uv += smear * 0.035 * vec2(sin(uv.y * 21.0 + TIME * 2.0), cos(uv.x * 17.0 - TIME * 1.7));
	vec3 c = brush > 1.0 && look != 1 ? lump(TEXTURE, TEXTURE_PIXEL_SIZE, uv, 3.2) : texture(TEXTURE, uv).rgb;
	c *= tint;
	c = mix(c, vec3(0.80, 0.85, 0.88), fog * 0.72 * (1.0 - texture(ink, UV).a));
	float side = dot(p / max(r, 0.001), vec2(-0.75, -0.66));  // 빛은 왼쪽 위에서 온다
	float edge = 0.985;
	if (look == 2) {  // 구름 모양으로 오린 종이 테 두 겹
		for (int i = 0; i < 2; i++) {
			float hole = (i == 0 ? 0.918 : 0.962) - 0.034 * abs(sin(turn * (i == 0 ? 13.0 : 15.0) + float(i)));
			c *= 1.0 - 0.45 * smoothstep(hole - 0.07, hole, r + 0.012 * side);
			vec3 paper = (i == 0 ? vec3(0.208, 0.380, 0.608) : vec3(0.137, 0.290, 0.502)) * (1.0 + 0.10 * (noise(p * 190.0) - 0.5));
			c = mix(c, paper, smoothstep(hole - 0.003, hole + 0.003, r));
		}
	} else if (look == 3) {  // 종이까지 번지다 만다
		float n = (noise(p * 5.0) - 0.5) * 0.20 + (noise(p * 15.0) - 0.5) * 0.08;
		c = mix(c, page, smoothstep(0.78, 0.96, r + n));
		c *= 1.0 + 0.05 * (noise(p * 260.0) - 0.5);
		float ring = exp(-pow((r - 0.968 + 0.006 * (noise(p * 3.0) - 0.5)) / 0.009, 2.0)) * (0.60 + 0.35 * sin(turn * 1.5 + 1.0));
		c = mix(c, vec3(0.43, 0.51, 0.63), ring * 0.75);
		edge = 0.972;
	} else if (look == 6) {  // 굵은 테 하나, 가는 테 하나
		c = mix(c, vec3(0.957, 0.906, 0.796), smoothstep(0.946, 0.950, r) - smoothstep(0.957, 0.961, r));
		c = mix(c, vec3(0.106, 0.141, 0.220), smoothstep(0.967, 0.972, r));
		float arc = smoothstep(0.024, 0.019, abs(length(p - vec2(0.10, 0.12)) - 0.92)) * smoothstep(0.80, 0.81, side);
		c = mix(c, vec3(0.957, 0.906, 0.796), arc * 0.9);
	} else {
		c *= 1.0 - (look == 5 ? 0.66 : 0.52) * pow(smoothstep(0.62, 1.0, r), 2.2) * (0.75 + 0.35 * p.y);
		c += vec3(0.75, 0.85, 0.95) * ((look == 4 ? 0.52 : 0.38) * smoothstep(0.93, 0.985, r) * smoothstep(0.35, -0.9, p.y + p.x * 0.4));
	}
	if (look == 4) {  // 창문이 비친 자리와 아래쪽에 맺힌 빛
		vec2 s = mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * (p - vec2(-0.50, -0.56));
		c += 0.55 * smoothstep(1.0, 0.55, length(s / vec2(0.21, 0.066)));
		c += vec3(1.0, 0.93, 0.80) * 0.5 * exp(-pow((r - 0.93) / 0.012, 2.0)) * smoothstep(0.5, 0.95, dot(p / max(r, 0.001), vec2(0.72, 0.69)));
	} else if (look != 3 && look != 6) {
		c += (look == 2 ? 0.08 : 0.17) * smoothstep(0.17, 0.0, abs(length(p - vec2(0.12, 0.14)) - 0.98)) * smoothstep(0.55, 0.95, side);
	}
	COLOR = vec4(c, 1.0 - smoothstep(edge, edge + 0.013, r));
}
