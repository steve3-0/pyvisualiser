in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_vu;
uniform float u_bass;

void mainImage(out vec4 o, vec2 u) {
    float a = 0.0;
    float e = 0.0;
    float s = 0.0;
    float d = 0.0;
    float t = iTime;
    vec3 p = vec3(iResolution, 0.0);

    u = (u + u - iResolution.xy) / max(iResolution.y, 0.0001);
    u += cos(t * vec2(0.4, 0.3)) * 0.3;

    vec3 D = normalize(vec3(u, 1.0));
    o = vec4(0.0);

    for (float i = 0.0; i < 100.0 && d < 150.0; i += 1.0) {
        s = min(0.15 + 0.12 * abs(s), e = max(0.8 * e, 0.001));
        d += s;
        o += 10.0 * vec4(6.0, 2.0, 1.0, 0.0) / max(e, 0.0001) + 1.0 / max(s, 0.0001);

        p = D * d;
        p.z += t * 4.0;
        e = length(p.xy - sin(p.z / 12.0 + vec2(0.0, 1.57)) * 12.0) - 0.4;
        p.xy *= mat2(cos(p.z / 70.0 + vec4(0.0, 33.0, 11.0, 0.0)));
        s = 32.0 - abs(p.y);

        for (a = 0.01; a < 4.0; a *= 3.0) {
            p *= 0.8;
            s -= abs(dot(sin(0.3 * p.z + 0.2 * t + p / a), vec3(a + a)));
        }
    }

    o = tanh(o * o / max(length(u), 0.0001) / 400000.0 + 0.1 * dot(u, u));
}

void main() {
    vec4 col = vec4(0.0);
    mainImage(col, v_uv * iResolution.xy);
    f_color = col;
}