shader_type canvas_item;
// 그림의 결. 색이 이어지는 방향을 넓게 모아 두면 유화 상자의 붓이 그쪽으로 눕는다

float lum(sampler2D tex, vec2 uv) {
	return dot(texture(tex, uv).rgb, vec3(0.3, 0.59, 0.11));
}

void fragment() {
	vec2 sum = vec2(cos(UV.x * 5.0 + sin(UV.y * 4.0) * 2.0), sin(UV.y * 6.0 + UV.x * 3.0)) * 0.0004;  // 밋밋한 데의 결
	const float d = 3.0 / 720.0;
	for (int i = 0; i < 49; i++) {
		vec2 at = UV + (vec2(float(i % 7), float(i / 7)) - 3.0) * 7.0 / 720.0;
		vec2 g = vec2(lum(TEXTURE, at + vec2(d, 0.0)) - lum(TEXTURE, at - vec2(d, 0.0)), lum(TEXTURE, at + vec2(0.0, d)) - lum(TEXTURE, at - vec2(0.0, d)));
		sum -= vec2(g.x * g.x - g.y * g.y, 2.0 * g.x * g.y) / 49.0;
	}
	COLOR = vec4(normalize(sum) * 0.5 + 0.5, 0.0, 1.0);
}
