shader_type canvas_item;
// 재료 한 장을 놓인 자리의 공기에 맞춘다. 원화마다 다른 밝기와 빛깔을 배경 쪽으로 끌어당겨 사진을 오려 붙인 티를 줄인다
uniform vec3 air = vec3(0.6);  // 지평선 색
uniform vec3 soil = vec3(0.5);  // 발밑 색
uniform vec3 light = vec3(1.0);
uniform float haze = 0.0;  // 멀수록 공기에 묻힌다
uniform float root = 0.0;  // 발밑이 땅에 섞이는 정도
uniform int wave = 0;  // 1 바람에 눕기, 2 소용돌이
varying vec4 tone;  // 노드에 준 색과 투명도

void vertex() {
	tone = COLOR;
}

void fragment() {
	vec2 uv = UV;
	if (wave == 2) {
		for (int i = 0; i < 3; i++) {
			vec2 c = vec2(0.24 + float(i) * 0.27, 0.22 + 0.16 * float(i % 2));
			vec2 d = uv - c;
			float a = 2.6 * exp(-dot(d, d) * 70.0) * (1.0 + 0.4 * sin(TIME * 0.7 + float(i)));
			uv = c + mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * d;
		}
	} else if (wave == 1) {
		uv.x += 0.02 * sin(uv.y * 14.0 - TIME * 2.2) * (0.6 + 0.4 * sin(TIME * 0.6));
	}
	vec4 c = texture(TEXTURE, uv);
	c.rgb = mix(c.rgb, vec3(dot(c.rgb, vec3(0.3, 0.6, 0.1))), 0.14 + haze * 0.5) * light;
	c.rgb = mix(c.rgb, air, haze);
	c.rgb = mix(c.rgb, soil, root * smoothstep(0.80, 1.0, uv.y));
	COLOR = c * tone;
}
