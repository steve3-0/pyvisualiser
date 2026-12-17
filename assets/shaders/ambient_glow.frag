in vec2 v_uv;
out vec4 f_colour;

uniform float iTime;
uniform vec2 iResolution;
uniform float u_aspect_ratio;
uniform vec3 u_ambient_colour;
uniform float u_ambient_opacity;
uniform float u_ambient_radius;
uniform float u_ambient_softness;
uniform vec3 u_reactive_colour;
uniform float u_reactive_intensity;
uniform vec3 u_peak_accent_colour;
uniform float u_peak_intensity;

void main() {
    float aspect = (u_aspect_ratio > 0.0) ? u_aspect_ratio : (iResolution.x / max(1.0, iResolution.y));
    vec3 col = vec3(0.0);
    float alpha = 0.0;

    // Ambient Radial Glow from top/center
    if (u_ambient_opacity > 0.0) {
        vec2 centered_uv = v_uv - vec2(0.5, 0.0);
        centered_uv.x *= aspect;
        float dist = length(centered_uv);
        float glow = 1.0 - smoothstep(u_ambient_radius - u_ambient_softness, u_ambient_radius + u_ambient_softness, dist);
        float a = clamp(glow * u_ambient_opacity, 0.0, 1.0);
        col = mix(col, u_ambient_colour, a);
        alpha = max(alpha, a);
    }

    // Reactive Center Pulse
    if (u_reactive_intensity > 0.0) {
        vec2 centered = v_uv - vec2(0.5);
        centered.x *= aspect;
        float dist = length(centered);
        float glow = 1.0 - smoothstep(0.0, 0.6, dist);
        col += u_reactive_colour * glow * u_reactive_intensity;
        alpha = max(alpha, glow * u_reactive_intensity);
    }

    // Peak Flash Accent
    if (u_peak_intensity > 0.0) {
        vec2 centered = v_uv - vec2(0.5);
        centered.x *= aspect;
        float peak_dist = length(centered);
        float peak_glow = (1.0 - smoothstep(0.05, 0.2, peak_dist)) * u_peak_intensity;
        col += u_peak_accent_colour * peak_glow;
        alpha = max(alpha, peak_glow);
    }

    f_colour = vec4(col, clamp(alpha, 0.0, 1.0));
}