in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_progress;
uniform vec3  u_colour;
uniform float u_thickness_pc;  // Height/thickness percentage of frame height
uniform float u_corner_radius; // <= 0.0 straight cut, > 0.0 rounded capsule

#define PI 3.14159265359

float sdRoundedBox(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

vec3 colour_correction(vec3 col, float saturation, float power, float vert_shade) {
    vec3 safe_col = max(col, vec3(0.0));
    vec3 curved = pow(safe_col, vec3(max(power, 0.0001)));
    float luma = dot(curved, vec3(0.2126, 0.7152, 0.0722));
    vec3 saturated = max(mix(vec3(luma), curved, saturation), vec3(0.0));
    return saturated * clamp(vert_shade, 0.0, 1.0);
}

void main() {
    float aspect = iResolution.x / max(iResolution.y, 0.0001);
    vec2 p = v_uv * 2.0 - 1.0;
    p.x *= aspect;

    float progress = clamp(u_progress, 0.0, 1.0);

    // Track geometry derived from thickness_pc
    float thick_scale = (u_thickness_pc > 0.0) ? clamp(u_thickness_pc, 0.05, 1.0) : 0.6;
    float half_h = thick_scale * 0.45;
    float margin = 0.04;
    float half_w = max(0.0, aspect - half_h - margin);

    // Corner radius: 0.0 for straight/sharp ends, full half_h for round pill
    float r_backing = (u_corner_radius > 0.0) ? (half_h * clamp(u_corner_radius, 0.0, 1.0)) : 0.0;

    // 1. Inactive Backing Track (Always visible baseline)
    vec2 box_backing = vec2(half_w, half_h);
    float d_back = sdRoundedBox(p, box_backing, r_backing);
    float back_pattern = 1.0 - smoothstep(-0.015, 0.015, d_back);

    // 2. Active Progress Bar
    float bar_pattern = 0.0;
    if (progress > 0.001) {
        float total_w = 2.0 * half_w;
        float active_w = total_w * progress;
        float active_half_w = active_w * 0.5;
        vec2 active_center = vec2(-half_w + active_half_w, 0.0);
        vec2 p_active = p - active_center;
        float r_active = min(r_backing, active_half_w);
        float d_active = sdRoundedBox(p_active, vec2(active_half_w, half_h), r_active);
        bar_pattern = 1.0 - smoothstep(-0.015, 0.015, d_active);
    }

    // 3. Color Resolution & Shading
    vec3 baseCol = colour_correction(u_colour, 1.35, 1.0, 1.0);
    if (length(baseCol) < 0.01) {
        baseCol = vec3(0.55, 0.55, 0.60);
    }

    vec3 backingColour  = baseCol * 0.35;
    vec3 progressColour = baseCol * 1.15;

    float vertShade = mix(1.0, 0.85, clamp(0.5 - p.y / max(half_h * 2.0, 0.001), 0.0, 1.0));
    vec3 finalRGB = mix(backingColour, progressColour, bar_pattern) * vertShade;

    f_color = vec4(finalRGB * back_pattern, back_pattern);
}