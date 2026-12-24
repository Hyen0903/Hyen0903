shader_type canvas_item;
// 그림 한 장만 움직인다. swirl: 소용돌이, 아니면 바람에 눕기
uniform bool swirl = false;
uniform float power = 1.0;

void fragment() {
	vec2 uv = UV;
	if (swirl) {
		for (int i = 0; i < 3; i++) {
			vec2 c = vec2(0.24 + float(i) * 0.27, 0.22 + 0.16 * float(i % 2));
			vec2 d = uv - c;
			float a = power * 2.6 * exp(-dot(d, d) * 70.0) * (1.0 + 0.4 * sin(TIME * 0.7 + float(i)));
			uv = c + mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * d;
		}
	} else {
		uv.x += 0.02 * sin(uv.y * 14.0 - TIME * 2.2) * (0.6 + 0.4 * sin(TIME * 0.6));
	}
	COLOR = texture(TEXTURE, uv);
}
