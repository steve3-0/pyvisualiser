in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform vec3  u_colour;
uniform float u_vu;
uniform float u_bass;
uniform float u_bpm;
uniform float u_volume;
uniform float u_centroid;
uniform float u_flux;
uniform bool  u_beat;
uniform float u_kurtosis;

vec3 palette(float d) {
    vec3 base = (length(u_colour) > 0.01) ? u_colour : vec3(0.85, 0.4, 0.6);
    return mix(base * 0.7, base * 1.0, d);
}

vec2 rotate(vec2 p, float a) {
    float c = cos(a);
    float s = sin(a);
    return p * mat2(c, s, -s, c);
}

float map(vec3 p) {
    float rotation_phase = (u_bpm * 0.1) + (u_volume * 0.05);
    float beat_pulse = u_beat ? 0.01 : 0.0;

    for (int i = 0; i < 8; ++i) {
        float t = iTime * 0.15 + rotation_phase;
        p.xz = rotate(p.xz, t);
        p.xy = rotate(p.xy, t * 1.89);
        p.xz = abs(p.xz) - (u_kurtosis * u_volume * 0.02);
        p.xz -= (0.5 - (u_flux * 0.01) - beat_pulse);
    }
    return dot(sign(p), p) / 5.0;
}

vec4 rm(vec3 ro, vec3 rd) {
    float t = 0.0;
    vec3 col = vec3(0.0);
    float d = 0.0;

    for (float i = 0.0; i < 64.0; i += 1.0) {
        vec3 p = ro + rd * t;
        d = map(p) * 0.5;
        if (d < 0.02 || d > 100.0) break;

        float brightness = 900.0 - clamp(u_volume, 0.0, 1.0) * 400.0;
        col += palette(length(p) * 0.1) / (brightness * max(d, 0.0001));
        t += d;
    }
    return vec4(col, 1.0 / (d * 100.0));
}

void main() {
    vec2 uv = (v_uv * 2.0 - 1.0);
    uv.x *= iResolution.x / max(iResolution.y, 0.0001);

    vec3 ro = vec3(0.0, 0.0, -15.0);
    ro.xz = rotate(ro.xz, iTime * 0.1);
    vec3 cf = normalize(-ro);
    vec3 cs = normalize(cross(cf, vec3(0.0, 1.0, 0.0)));
    vec3 cu = normalize(cross(cf, cs));
    vec3 uuv = ro + cf * 3.0 + uv.x * cs + uv.y * cu;
    vec3 rd = normalize(uuv - ro);

    vec4 col = rm(ro, rd);

    float dist = length(uv);
    float vignette = smoothstep(1.6, 0.0, dist);
    vec3 base = (length(u_colour) > 0.01) ? u_colour : vec3(0.85, 0.4, 0.6);
    vec3 bg = base * (0.02 + u_volume * 0.01) * vignette;
    bg += base * 0.015 * smoothstep(0.2, -1.2, uv.y) * vignette;

    f_color = vec4(col.rgb + bg, 1.0);
}