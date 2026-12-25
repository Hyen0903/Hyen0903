shader_type canvas_item;
// 유화 상자: 유리 안 그림을 통째로 한 붓으로 다시 그린다
uniform sampler2D grain : filter_linear;  // 붓이 눕는 방향
uniform float brush = 1.0;  // 붓 굵기

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1137));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// 굵은 획부터 잔획까지 네 번 덧칠한다. 획은 그림의 결을 따라 눕고, 밑칠과 색이 다른 데만 다시 칠한다
vec3 strokes(sampler2D tex, vec2 uv) {
	vec3 c = texture(tex, uv).rgb;
	for (int l = 0; l < 4; l++) {
		float s = (l == 0 ? 30.0 : l == 1 ? 17.0 : l == 2 ? 9.5 : 5.5) / 720.0 * brush;
		vec2 home = floor(uv / s);
		float top = -1.0;
		float wet = 0.0;
		vec3 paint = c;
		for (int i = 0; i < 9; i++) {
			vec2 id = home + vec2(float(i % 3), float(i / 3)) - 1.0;
			vec2 key = id + float(l) * 31.0;
			float order = hash(key + 5.0);
			if (order < top) continue;
			vec2 at = (id + 0.5 + (vec2(hash(key), hash(key + 11.0)) - 0.5) * 0.6) * s;
			vec2 flow = texture(grain, at).rg * 2.0 - 1.0;
			float a = 0.5 * atan(flow.y, flow.x) + (hash(key + 17.0) - 0.5) * 0.5;
			vec2 d = (uv - at) / s;
			d = vec2(cos(a) * d.x + sin(a) * d.y, cos(a) * d.y - sin(a) * d.x) / vec2(1.2, 0.40);
			float hair = noise(vec2(d.x * 0.9, d.y * 4.5) + key * 3.0);
			float cover = smoothstep(0.0, 0.9 / (s * 720.0) * 3.0, 0.72 + 0.45 * hair - abs(d.y * d.y * d.y) - d.x * d.x * d.x * d.x);
			if (cover < 0.5 && cover <= wet) continue;
			vec3 q = texture(tex, at).rgb;
			if (l > 0 && dot(abs(q - c), vec3(1.0)) < 0.10 + 0.06 * float(l)) continue;
			top = cover < 0.5 ? top : order;
			wet = cover;
			// 물감이 도톰해서 빛 받는 쪽이 밝다
			float edge = d.y * (sin(a) * 0.55 - cos(a) * 0.75);
			paint = q * (1.0 + 0.13 * (hair - 0.5) + 0.10 * edge + 0.09 * (hash(key + 23.0) - 0.5));
		}
		c = mix(c, paint, wet);
	}
	return c;
}

void fragment() {
	COLOR = vec4(strokes(TEXTURE, UV), 1.0);
}
