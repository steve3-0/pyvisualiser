in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_vu;
uniform float u_bass;
uniform float u_treble;
uniform vec3  u_colour;

#define PI 3.14159265358979323846

void main() {
    vec2 p = v_uv * 2.0 - 1.0;
    p.x *= iResolution.x / max(iResolution.y, 0.0001);

    float t = iTime * 0.4;
    float audio_pulse = 1.0 + (u_vu * 0.4) + (u_bass * 0.2);

    // Dynamic fluid swirl coordinates
    float r = length(p);
    float a = atan(p.y, p.x);

    // Wave distortion
    float wave1 = sin(r * 8.0 - t * 3.0 + sin(a * 4.0)) * 0.5 + 0.5;
    float wave2 = cos(r * 12.0 + t * 2.0 - cos(a * 6.0)) * 0.5 + 0.5;
    float plasma = (wave1 + wave2) * 0.5 * audio_pulse;

    // Fluid hue rotation
    vec3 baseCol = (length(u_colour) > 0.05) ? u_colour : vec3(0.2, 0.65, 0.95);
    vec3 col1 = baseCol;
    vec3 col2 = vec3(baseCol.g, baseCol.b, baseCol.r) * 1.2;
    vec3 col3 = vec3(1.0, 0.85, 0.5);

    vec3 final_rgb = mix(col1, col2, plasma);
    final_rgb = mix(final_rgb, col3, pow(max(0.0, sin(r * 6.0 - t * 4.0)), 3.0) * u_treble * 1.5);

    // Vignette
    float vig = smoothstep(1.8, 0.2, r);
    final_rgb *= vig;

    f_color = vec4(final_rgb, clamp(length(final_rgb) * 1.5, 0.0, 1.0));
}