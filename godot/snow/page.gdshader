shader_type canvas_item;
// 유리 뒤의 바탕. 상자마다 책상이 다르다
global uniform int look;
uniform vec3 page = vec3(0.17, 0.21, 0.22);
uniform float ratio = 1.78;

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1137));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * vec2(ratio, 1.0);
	vec2 grid = FRAGCOORD.xy;
	float weave = noise(grid * 0.55) - 0.5 + (noise(p * 3.0) - 0.5) * 0.7;
	vec3 c = page * (1.0 + (look == 3 || look == 6 ? 0.035 : 0.14) * weave);
	vec2 mid = ratio > 1.0 ? vec2(ratio * 0.24, 0.45) : vec2(ratio * 0.5, 0.28);
	if (look == 4) {
		c *= 1.25 - 0.55 * length(p - mid);
		for (int i = 0; i < 12; i++) {  // 멀리서 흐려진 트리 전구
			vec2 k = vec2(float(i), 3.0);
			vec2 at = vec2(hash(k) * ratio, hash(k + 9.0) * 0.8);
			float size = 0.02 + 0.045 * hash(k + 4.0);
			float kind = hash(k + 14.0);
			c += smoothstep(size, size * 0.86, length(p - at)) * (0.05 + 0.11 * hash(k + 2.0)) * (kind < 0.4 ? vec3(1.0, 0.68, 0.32) : kind < 0.75 ? vec3(1.0, 0.42, 0.28) : vec3(0.55, 0.8, 0.5));
		}
	} else if (look == 5) {
		c *= 1.0 + 1.0 * exp(-dot(p - mid, p - mid) * 7.0);
	}
	COLOR = vec4(c, 1.0);
}
