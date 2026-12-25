shader_type canvas_item;
// 재료 한 장을 놓인 자리의 공기에 맞추고, 받은 상자의 화풍으로 그린다
global uniform int look;  // 1 유화, 2 종이, 3 수채화, 4 인형, 5 밤, 6 카드
global uniform vec3 over;  // 하늘에서 내려오는 빛
global uniform vec3 under;  // 발치에 고이는 빛
uniform sampler2D lamps : filter_linear, repeat_disable, hint_default_black;  // 불빛만 모은 그림
uniform vec2 away = vec2(0.0);  // 가장 센 불빛에서 멀어지는 쪽. 0이면 화풍마다 정해 둔 쪽
global uniform float yaw;  // 유리를 돌린 각도
uniform sampler2D other : filter_linear_mipmap, repeat_disable;  // 하늘의 뒤쪽 폭. 없으면 앞쪽을 뒤집어 잇는다
uniform bool paired = false;
uniform float top = 0.62;  // 땅 그림이 시작하는 높이
uniform int role = 3;  // 0 하늘이나 벽, 1 먼 풍경, 2 땅, 3 재료, 4 받침대
uniform vec3 air = vec3(0.6);  // 지평선 색
uniform vec3 soil = vec3(0.5);  // 발밑 색
uniform vec3 light = vec3(1.0);
uniform float haze = 0.0;  // 멀수록 공기에 묻힌다
uniform float root = 0.0;  // 발밑이 땅에 섞이는 정도
uniform int wave = 0;  // 1 바람에 눕기, 2 소용돌이
uniform vec2 px = vec2(1.0);  // 화면 한 점이 그림 몇 점인가. 가로가 음수면 뒤집힌 그림
uniform float mid = 0.5;  // 그림의 평균 밝기
uniform vec3 deep = vec3(0.09, 0.15, 0.30);  // 인형 상자의 하늘: 위, 가운데
uniform vec3 pale = vec3(0.45, 0.58, 0.76);
uniform bool indoor = false;
uniform bool snowy = false;  // 위에 눈이 앉는 자리
varying vec4 tone;  // 노드에 준 색과 투명도

const vec3 GRAY = vec3(0.3, 0.59, 0.11);
const vec3 INK[6] = {vec3(0.957, 0.906, 0.796), vec3(0.725, 0.204, 0.161), vec3(0.184, 0.380, 0.282), vec3(0.125, 0.204, 0.353), vec3(0.875, 0.655, 0.247), vec3(0.560, 0.702, 0.749)};

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1137));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}

float noise(vec2 p) {
	vec2 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec3 vivid(vec3 c, float k) {
	return clamp(mix(vec3(dot(c, GRAY)), c, k), 0.0, 1.0);
}

float fold(float x) {  // 그림을 뒤집어 가며 옆으로 잇는다
	return 1.0 - abs(mod(x, 2.0) - 1.0);
}

// 원판에 깔린 땅. 한 장을 네 방향에서 새로 그린 것처럼 깔고, 돌리는 동안 이웃한 방향으로 넘어간다
vec3 quarter(sampler2D tex, vec2 q, float tall, float k, float a, float lod) {
	const vec3 DISC = vec3(0.40, 0.13, 0.80);  // 가로 반지름, 세로 반지름, 가운데 높이. Piece의 RX, RING과 같다
	vec2 d = vec2((q.x - 0.5) / DISC.x, (top + q.y * tall - DISC.z) / DISC.y);
	d = vec2(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a));
	float y = (DISC.z + DISC.y * d.y - top) / tall;
	return textureLod(tex, vec2(fold(0.5 + DISC.x * d.x + mod(k, 4.0) * 0.37), 0.14 + 0.85 * fold((y - 0.14) / 0.85)), lod + abs(sin(a))).rgb;
}

// uv에서 화면으로 off만큼 옮긴 자리를 r만큼 흐려서 읽는다. 그림 밖은 투명하다. 유리를 돌리면 하늘과 땅과 받침대는 여기서 돈다
vec4 at(sampler2D tex, vec2 texel, vec2 uv, vec2 off, float r) {
	vec2 q = uv + off * px * texel;
	float lod = log2(max(r * abs(px.y), 1.0));
	if (role == 0) {
		float x = q.x - yaw / PI;
		vec2 s = vec2(fold(x), q.y);
		return vec4(paired && mod(x, 2.0) > 1.0 ? textureLod(other, s, lod).rgb : textureLod(tex, s, lod).rgb, 1.0);
	}
	if (role == 2) {
		float k = floor(yaw / PI * 2.0 + 0.5), a = yaw - k * PI * 0.5, tall = texel.x / texel.y;
		vec4 rim = textureLod(tex, vec2(fold(q.x - yaw / PI), q.y), lod);
		vec3 body = quarter(tex, q, tall, k, a, lod);
		float next = smoothstep(0.35, 0.65, abs(a) / PI * 2.0);
		if (next > 0.0) body = mix(body, quarter(tex, q, tall, k + sign(a), a - sign(a) * PI * 0.5, lod), next);
		return vec4(mix(rim.rgb, body, smoothstep(0.10, 0.24, q.y)), rim.a * smoothstep(0.0, max(texel.y, r * abs(px.y) * texel.y), q.y));
	}
	if (role == 4) {  // 무늬만 원통을 따라 돌고, 명암과 테두리는 제자리에 있다
		float wide = mix(0.362, 0.474, smoothstep(0.2, 0.81, q.y));
		float x = (q.x - 0.5) / wide;
		float bow = 1.0 - min(x * x, 1.0);
		float band = smoothstep(0.0, 0.02, q.y - 0.225 - 0.075 * bow) * smoothstep(0.0, 0.02, 0.79 + 0.035 * bow - q.y);
		vec4 c = textureLod(tex, q, lod);
		float s = fold(0.5 + (asin(clamp(x, -1.0, 1.0)) + yaw) / PI * 1.5) * 2.0 - 1.0;
		return vec4(mix(c.rgb, textureLod(tex, vec2(0.5 + s * wide * 0.93, q.y), lod).rgb * (0.45 + 0.60 * sqrt(bow)), band), c.a);
	}
	vec4 c = textureLod(tex, q, lod);
	vec2 e = smoothstep(vec2(0.0), max(texel, r * abs(px) * texel), q) * smoothstep(vec2(0.0), max(texel, r * abs(px) * texel), 1.0 - q);
	return vec4(c.rgb, c.a * e.x * e.y);
}

// 둘레로 r만큼 불린 윤곽. 안쪽과 먼 바깥은 재 볼 것도 없다
float grow(sampler2D tex, vec2 texel, vec2 uv, float a, float r) {
	if (a > 0.65) return 1.0;
	if (at(tex, texel, uv, vec2(0.0), r + 1.5).a < 0.01) return 0.0;
	for (int i = 0; i < 12; i++) {
		float t = float(i) * 0.5236;
		a = max(a, at(tex, texel, uv, vec2(cos(t), sin(t)) * r, 1.0).a);
	}
	return smoothstep(0.35, 0.65, a);
}

void vertex() {
	tone = COLOR;
	if (role > 0 && role < 4 && (look == 2 || look == 6)) {  // 테두리와 그림자가 나갈 자리
		vec2 more = 30.0 * abs(px);
		VERTEX += sign(VERTEX) * more;
		UV += sign(UV - 0.5) * more * TEXTURE_PIXEL_SIZE;
	}
}

void fragment() {
	vec2 uv = UV;
	vec2 texel = TEXTURE_PIXEL_SIZE;
	vec4 dye = tone;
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
	vec2 p = uv / texel / px;  // 화면 점으로 잰 자리
	vec2 sky = p - vec2(yaw / PI / texel.x / px.x, 0.0);  // 하늘과 같이 도는 자리
	vec4 c = at(TEXTURE, texel, uv, vec2(0.0), 1.0);
	float g = dot(c.rgb, GRAY);
	vec3 amb = role == 4 ? mix(vec3(1.0), under, 0.75) : mix(over, under, smoothstep(0.12, 0.80, SCREEN_UV.y));
	vec3 pool = role == 4 ? vec3(0.0) : texture(lamps, SCREEN_UV).rgb * 2.5;  // 겹친 빛이 넘치지 않게 어둡게 모아 둔 것
	bool open_sky = role == 0 && !indoor;
	pool *= (look == 5 ? 1.1 : 0.40 + 1.1 * clamp(1.0 - dot(amb, GRAY), 0.0, 1.0)) * (open_sky ? mix(0.3, 2.2, smoothstep(0.70, 0.95, g)) : 1.0);  // 어두울수록 잘 보이고, 하늘에서는 달과 구름만 받는다
	float fade = (open_sky ? 0.65 : role == 2 ? 0.45 : 0.0) * clamp(length(amb - 1.0) * 1.3, 0.0, 1.0);  // 하늘과 땅은 제 색을 놓고 그때의 색을 입는다
	pool /= max(1.0, max(pool.r, max(pool.g, pool.b)) / 0.95);
	vec3 lum = amb + pool;
	float peak = max(lum.r, max(lum.g, lum.b));
	lum *= peak > 1.0 ? (1.18 - 0.18 * exp(-3.0 * (peak - 1.0))) / peak : 1.0;  // 불이 여럿이어도 색은 남는다
	bool near_lamp = away != vec2(0.0);
	vec3 raw = c.rgb;
	float raw_a = c.a;
	vec3 base = c.rgb;  // 앞의 두 화풍은 공기 색에 맞춘다
	base = mix(vivid(base, role == 1 ? 1.7 : 1.0), vec3(g), haze * 0.4) * light;
	base = mix(base, air, haze * 0.55);
	base = mix(base, soil, root * smoothstep(0.80, 1.0, uv.y));

	if (role == 4) {
		if (look == 2) {
			c.rgb = mix(vec3(g) * vec3(0.91, 0.79, 0.60) * 1.5 + 0.12, c.rgb, 0.25);
		} else if (look == 3) {
			c.rgb = pow(at(TEXTURE, texel, uv, vec2(0.0), 2.0).rgb, vec3(0.55));
		} else if (look == 5) {
			c.rgb *= vec3(0.62, 0.52, 0.50);
		} else if (look == 6) {
			float h = dot(at(TEXTURE, texel, uv, vec2(0.0), 2.2).rgb, GRAY) - dot(at(TEXTURE, texel, uv, vec2(0.0), 10.0).rgb, GRAY);
			c.rgb = mix(mix(INK[1], INK[4], smoothstep(0.015, 0.03, h)), INK[3] * 0.8, smoothstep(0.035, 0.05, -h));
		}
	} else if (look == 1) {
		c.rgb = vivid(base, 1.3) * 1.04;

	} else if (look == 2) {  // 오려서 흰 테를 남기고, 띄워서 그림자를 떨군다
		float fiber = noise(p * vec2(0.9, 0.16)) + noise(p * 0.8) - 1.0;
		vec3 body = vivid(mix(c.rgb, base, 0.45), 1.2) * 1.06 * (1.0 + 0.05 * fiber);
		if (role == 0) {
			c.rgb = body;
		} else {
			float cut = grow(TEXTURE, texel, uv, c.a, 4.5);
			float near = at(TEXTURE, texel, uv, near_lamp ? -away * 5.4 : vec2(-2.0, -5.0), 7.0).a;
			float far = at(TEXTURE, texel, uv, near_lamp ? -away * 15.6 : vec2(-7.0, -14.0), 16.0).a;
			float dark = 1.0 - (1.0 - 0.36 * smoothstep(0.1, 0.9, near)) * (1.0 - 0.42 * smoothstep(0.0, 1.0, far));
			body = mix(vec3(0.985, 0.965, 0.92) * (1.0 + 0.03 * fiber), body, smoothstep(0.35, 0.65, c.a));
			c.a = cut + dark * (1.0 - cut);
			c.rgb = mix(vec3(0.05, 0.07, 0.15), body, cut / max(c.a, 0.001));
		}

	} else if (look == 3) {  // 젖은 종이 위에서 가장자리가 풀리고, 마른 데에 색이 몰린다
		float big = role == 3 ? 0.35 : role == 0 ? 0.5 : 1.0;
		vec2 wob = (vec2(noise(p * 0.022), noise(p * 0.022 + 40.0)) - 0.5) * 22.0 * big + (vec2(noise(p * 0.08), noise(p * 0.08 + 9.0)) - 0.5) * 7.0 * big;
		vec4 w = at(TEXTURE, texel, uv, wob, role == 3 ? 1.6 : 3.0);
		float a = smoothstep(0.30, 0.62, w.a + (noise(p * 0.06) - 0.5) * 0.25);
		float inner = at(TEXTURE, texel, uv, wob, 9.0).a;
		vec3 wash = -log(clamp(vivid(w.rgb * (role == 0 ? light : vec3(1.0)), role == 1 ? 1.9 : 1.6) * (role == 0 ? 1.0 : 1.08), 0.06, 1.0));
		wash *= (role == 3 ? 0.95 : 0.82) * (1.0 + 1.1 * clamp(a - inner, 0.0, 1.0) + (noise(p * 0.012) - 0.5) * 0.7 + (noise(p * 0.7) - 0.5) * 0.16);
		c.rgb = vec3(0.985, 0.975, 0.95) * exp(-wash);
		if (role != 0) {
			float line = dot(at(TEXTURE, texel, uv, vec2(0.0), 4.0).rgb, GRAY) - g;
			line = smoothstep(0.04, 0.16, line) * c.a * (role == 2 ? 0.25 : 0.85);
			c.rgb = mix(c.rgb, vec3(0.29, 0.27, 0.31), line * (0.7 + 0.5 * noise(p * 0.9)));
		}
		c.a = role == 0 ? 1.0 : a * 0.97;

	} else if (look == 4) {  // 솜 위에 놓인 작은 도자기. 오린 윤곽을 불룩하게 보고 빛을 비춘다
		if (role == 0 && !indoor) {
			vec3 blurry = at(TEXTURE, texel, uv, vec2(0.0), 60.0).rgb;
			c.rgb = mix(mix(deep, pale, smoothstep(0.0, 0.42, uv.y)), vec3(0.95, 0.83, 0.70), smoothstep(0.42, 0.72, uv.y) * 0.55);
			c.rgb = mix(c.rgb, blurry, 0.22);
			float low = smoothstep(0.62, 0.45, uv.y);
			c.rgb = mix(c.rgb, at(TEXTURE, texel, uv, vec2(0.0), 1.5).rgb, smoothstep(0.26, 0.42, g - mid) * low * 0.9);
			for (int i = 0; i < 2; i++) {  // 그림에서 노란 데마다 꼬마전구를 단다
				float cell = i == 0 ? 33.0 : 51.0;
				vec2 q = sky / cell + float(i) * 13.0;
				vec2 f = fract(q), id = floor(q);
				vec2 spot = 0.28 + 0.44 * vec2(hash(id), hash(id + 7.0));
				vec3 own = at(TEXTURE, texel, uv, (spot - f) * cell, 5.0).rgb;
				float d = length(f - spot) * cell, size = 2.5 + 4.0 * hash(id + 3.0);
				float bulb = smoothstep(size, size * 0.55, d) + 0.5 * exp(-d * d / (size * size * 5.0)) * smoothstep(0.0, 0.25, min(min(f.x, f.y), min(1.0 - f.x, 1.0 - f.y)));
				c.rgb += bulb * smoothstep(0.08, 0.32, own.r - own.b) * low * vec3(1.0, 0.86, 0.55) * 0.75;
			}
			c.rgb *= light;
		} else if (role == 0) {
			c.rgb = vivid(at(TEXTURE, texel, uv, vec2(0.0), 2.4).rgb, 1.15) * 0.86;
		} else {
			vec2 n = vec2(0.0);
			for (int i = 0; i < 2; i++) {
				float r = i == 0 ? 3.0 : 8.0;
				n += vec2(at(TEXTURE, texel, uv, vec2(-r, 0.0), r).a - at(TEXTURE, texel, uv, vec2(r, 0.0), r).a, at(TEXTURE, texel, uv, vec2(0.0, -r), r).a - at(TEXTURE, texel, uv, vec2(0.0, r), r).a) * (i == 0 ? 0.9 : 1.1);
			}
			n *= role == 3 ? 1.0 : 0.6;
			vec3 v = normalize(vec3(-n, 1.0));
			float lit = clamp(dot(v, vec3(near_lamp ? -away * 0.766 : vec2(-0.45, -0.62), 0.64)), 0.0, 1.0);
			c.rgb = vivid(c.rgb * light, 1.25) * (0.50 + 0.86 * lit) + 0.34 * pow(clamp(dot(v, vec3(-0.18, -0.30, 0.935)), 0.0, 1.0), 40.0) * step(0.02, dot(n, n));
			c.a = smoothstep(0.35, 0.65, c.a);
			if (role == 2) {  // 땅은 가운데가 솟은 솜 언덕
				float dome = uv.x * 2.0 - 1.0;
				c.rgb = mix(c.rgb, vec3(1.0), 0.34) * (1.10 - 0.42 * smoothstep(0.1, 1.0, uv.y)) + step(0.996, hash(floor(p * 0.6))) * 0.5;
				c.a *= smoothstep(0.0, 2.0, p.y - 34.0 * dome * dome);
			}
			if (snowy) {  // 위를 보는 자리에는 눈이 앉는다
				float up = c.a - at(TEXTURE, texel, uv, vec2(0.0, -6.0), 1.5).a;
				c.rgb = mix(c.rgb, vec3(0.97, 0.985, 1.0), smoothstep(0.35, 0.6, up * (0.75 + 0.5 * noise(p * 0.12))) * 0.92);
			}
			c.rgb = mix(c.rgb, air, role == 1 ? 0.16 : 0.0);
		}

	} else if (look == 5) {  // 남색 어둠에 불빛만 제 색을 지킨다
		float t = clamp((g - mid) * 1.5 + mix(0.42, mid, 0.7), 0.0, 1.0);
		float warm = smoothstep(0.16, 0.42, c.r - c.b) * smoothstep(0.42, 0.75, g);
		if (role == 0 && !indoor) {
			vec3 soft = at(TEXTURE, texel, uv, vec2(0.0), 14.0).rgb;
			float up = g - dot(soft, GRAY);
			vec3 night = mix(vec3(0.035, 0.075, 0.17), vec3(0.16, 0.29, 0.50), smoothstep(0.0, 0.70, uv.y)) * (1.0 + up * 1.2);
			c.rgb = night + vivid(c.rgb, 1.3) * smoothstep(0.20, 0.42, up) * 0.95 + vivid(soft, 1.8) * smoothstep(0.05, 0.35, dot(soft, GRAY) - mid) * 0.35
				+ c.rgb * smoothstep(0.26, 0.50, g - mid) * 0.75;
			for (int i = 0; i < 2; i++) {  // 어느 하늘에나 별은 뜬다
				vec2 q = sky / (i == 0 ? 47.0 : 71.0) + float(i) * 13.0;
				vec2 id = floor(q);
				vec2 d = abs(fract(q) - 0.25 - 0.5 * vec2(hash(id), hash(id + 7.0))) * (i == 0 ? 47.0 : 71.0);
				float size = 1.0 + 2.0 * pow(hash(id + 3.0), 2.0);
				float star = exp(-dot(d, d) / (size * size)) + 0.6 * exp(-d.x * 1.8 - d.y / size / 2.4) + 0.6 * exp(-d.y * 1.8 - d.x / size / 2.4) + 0.16 * exp(-dot(d, d) / (size * size * 16.0));
				c.rgb += step(0.45, hash(id + 21.0)) * smoothstep(0.62, 0.40, uv.y) * star * (0.75 + 0.35 * sin(TIME * (0.8 + hash(id)) + hash(id + 5.0) * 6.3)) * vec3(1.0, 0.89, 0.64);
			}
		} else {
			vec3 lo = role == 1 ? vec3(0.08, 0.15, 0.29) : role == 2 ? vec3(0.10, 0.19, 0.37) : vec3(0.06, 0.11, 0.22);
			vec3 hi = role == 1 ? vec3(0.36, 0.50, 0.73) : role == 2 ? vec3(0.50, 0.63, 0.85) : role == 0 ? vec3(0.30, 0.38, 0.58) : vec3(0.58, 0.68, 0.86);
			vec3 night = mix(lo, hi, t);
			if (role == 2) night *= 1.12 - 0.62 * smoothstep(0.0, 0.8, uv.y);
			night = mix(night, vivid(c.rgb, 1.1) * vec3(0.34, 0.42, 0.68) * 1.25, 0.35);
			if (indoor) {  // 방에는 등불이 하나 켜져 있다
				float pool = role == 0 ? exp(-dot(uv - vec2(0.5, 0.52), uv - vec2(0.5, 0.52)) * 9.0) : 0.7;
				night = mix(night, c.rgb * vec3(1.02, 0.74, 0.46), 0.75 * pool);
			}
			c.rgb = mix(night, c.rgb * vec3(1.15, 0.98, 0.72), warm);
			if (role == 3) {  // 한쪽 모서리에 불빛이 걸린다
				float rim = c.a - at(TEXTURE, texel, uv, near_lamp ? -away * 3.9 : vec2(3.0, -2.5), 1.5).a;
				c.rgb += vec3(1.0, 0.68, 0.32) * smoothstep(0.25, 0.9, rim) * 0.55;
			}
		}

	} else {  // 여섯 색으로만 찍는다. 두 색 사이는 망점으로 메운다
		vec3 s = at(TEXTURE, texel, uv, vec2(0.0), role == 0 ? 3.5 : role == 3 ? 1.8 : 2.6).rgb;
		s = vivid(s, role == 0 ? 2.2 : 1.9) * tone.rgb * (role == 0 ? light : vec3(1.0));
		s = mix(s, vec3(dot(s, GRAY)), fade) * lum;  // 물든 색도 여섯 색 안에서 고른다
		dye.rgb = vec3(1.0);
		s += (dot(s, GRAY) - mid) * 0.7 + (role == 2 ? 0.16 : role == 1 ? -0.12 : role == 0 && !indoor ? -0.20 : 0.0);
		vec2 q = mat2(vec2(0.82, 0.57), vec2(-0.57, 0.82)) * p * 1.15;
		s += (cos(q.x) + cos(q.y)) * 0.045 * (role == 0 ? 0.6 : 1.0);
		float best = 9.0;
		vec3 ink = INK[0];
		for (int i = 0; i < 6; i++) {
			vec3 d = s - INK[i];
			float e = dot(d * d, vec3(1.0, 1.2, 1.0)) + (indoor || role > 1 ? 0.0 : i == 2 ? 0.16 : i == 0 && role == 0 ? 0.25 : 0.0);
			if (e < best) {
				best = e;
				ink = INK[i];
			}
		}
		if (role > 0) {
			float cut = grow(TEXTURE, texel, uv, c.a, 3.0);
			ink = mix(INK[0], ink, smoothstep(0.4, 0.6, c.a));
			c.a = cut;
		}
		c.rgb = ink * (1.0 + 0.05 * (noise(p * 0.7) - 0.5));
		c.rgb = mix(c.rgb, INK[0], smoothstep(0.86, 0.93, noise(p * 0.45) * 0.6 + noise(p * 0.11) * 0.5) * 0.7);
	}
	c.rgb = mix(c.rgb, vec3(dot(c.rgb, GRAY)), look > 5 ? 0.0 : fade);
	if (look == 5 && role != 4) {  // 밤은 이미 어두우니 빛깔만 바꾼다
		c.rgb = c.rgb * mix(vec3(1.0), amb / max(max(amb.r, amb.g), amb.b), 0.8) + raw * pool * 0.85;
	} else if (look == 1 || look == 2 || look == 4 || role == 4 && look != 6) {
		c.rgb *= lum;
	} else if (look == 3) {  // 종이는 조금 덜 어두워진다
		c.rgb *= mix(vec3(1.0), lum, 0.88);
	}
	if (role == 3 && near_lamp && look != 3 && look != 6) {  // 불빛 쪽 모서리가 밝다
		c.rgb += pool * 0.55 * smoothstep(0.25, 0.9, raw_a - at(TEXTURE, texel, uv, -away * 4.0, 1.5).a);
	}
	COLOR = c * dye;
}
