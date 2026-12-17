in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_vu;
uniform float u_bass;
uniform float u_volume;
uniform float u_centroid;
uniform float u_flux;
uniform bool  u_beat;
uniform float u_kurtosis;

vec3 palette(float t) {
    vec3 a = vec3(0.5, 0.5, 0.5);
    vec3 b = vec3(0.5, 0.5, 0.5);
    vec3 c = vec3(0.8, 0.8, 0.8);
    vec3 d = vec3(0.263, 0.416, 0.557);
    return a + b * cos(6.2831853 * (c * t + d));
}

void main() {
    vec2 uv = (v_uv * 2.0 - 1.0);
    uv.x *= iResolution.x / max(iResolution.y, 0.0001);
    vec2 uv0 = uv;

    vec3 finalColor = vec3(0.0);
    float speed = 0.05 + (u_flux * 0.1);
    float scale_audio = 1.0 + (u_vu * 0.1);

    for (float i = 0.0; i < 4.0; i += 1.0) {
        uv = fract(uv * 1.5) - 0.5;
        float d = length(uv) * exp(-length(uv0));
        vec3 col = palette(length(uv0) + i * 0.4 + iTime * 0.01);

        d = sin(d * (8.0 + u_centroid * 10.0) + iTime * speed) / 8.0;
        d = abs(d);
        d = pow(0.01 / max(d, 0.0001), 1.2);

        finalColor += col * d;
    }

    finalColor = (finalColor * (scale_audio * 0.5)) * 0.5;
    f_color = vec4(finalColor, 1.0);
}