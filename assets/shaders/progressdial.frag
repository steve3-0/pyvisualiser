in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_progress;
uniform vec3  u_colour;
uniform float u_thickness_pc;  // Height/thickness percentage of frame height
uniform float u_corner_radius; // <= 0.0 straight cut, > 0.0 rounded caps

#define PI 3.14159265358979323846
#define TWO_PI 6.28318530717958647692

vec3 colour_correction(vec3 col, float saturation, float power, float vert_shade) {
    vec3 safe_col = max(col, vec3(0.0));
    vec3 curved = pow(safe_col, vec3(max(power, 0.0001)));
    float luma = dot(curved, vec3(0.2126, 0.7152, 0.0722));
    vec3 saturated = max(mix(vec3(luma), curved, saturation), vec3(0.0));
    return saturated * clamp(vert_shade, 0.0, 1.0);
}

void main() {
    // 1. Map to centered UV space [-1.0, 1.0] with aspect ratio correction
    vec2 uv = v_uv * 2.0 - 1.0;
    float aspect = iResolution.x / max(iResolution.y, 0.0001);
    uv.x *= aspect;

    float progress = clamp(u_progress, 0.0, 1.0);

    // 2. Geometry derivation to guarantee ZERO flat-edge clipping
    float thick_scale = (u_thickness_pc > 0.0) ? clamp(u_thickness_pc, 0.05, 1.0) : 0.6;
    float ring_width = thick_scale * 0.22;
    float margin = 0.05;
    float max_outer = 1.0 - margin;
    float radius = max_outer - (ring_width * 0.5);

    // 3. Ring distance calculation (Full 360-degree backing track)
    float r_dist = abs(length(uv) - radius);
    float ring_mask = 1.0 - smoothstep(ring_width * 0.5 - 0.012, ring_width * 0.5 + 0.012, r_dist);

    // 4. Progress Arc from 12 o'clock clockwise
    float angle = (uv.x < 0.0) ? (TWO_PI + atan(uv.x, uv.y)) : atan(uv.x, uv.y);
    float arc_len = progress * TWO_PI;

    float bar_pattern = 0.0;
    if (progress > 0.001) {
        if (u_corner_radius > 0.0) {
            // Rounded caps
            vec2 p_start = vec2(0.0, radius);
            vec2 p_end   = vec2(sin(arc_len), cos(arc_len)) * radius;

            float cap_r = ring_width * 0.5;
            float start_cap = 1.0 - smoothstep(cap_r - 0.012, cap_r + 0.012, length(uv - p_start));
            float end_cap   = 1.0 - smoothstep(cap_r - 0.012, cap_r + 0.012, length(uv - p_end));

            float in_body = (angle >= 0.0 && angle <= arc_len) ? ring_mask : 0.0;
            bar_pattern = clamp(in_body + start_cap + end_cap, 0.0, 1.0);
        } else {
            // Straight/radial cuts
            float ang_feather = 0.02 / radius;
            float ang_mask = smoothstep(0.0, ang_feather, angle) * (1.0 - smoothstep(arc_len - ang_feather, arc_len, angle));
            bar_pattern = ring_mask * ang_mask;
        }
    }

    // 5. Material & Shading
    vec3 baseCol = colour_correction(u_colour, 1.35, 1.0, 1.0);
    if (length(baseCol) < 0.01) {
        baseCol = vec3(0.55, 0.55, 0.60);
    }

    vec3 backingColour  = baseCol * 0.30;
    vec3 progressColour = baseCol * 1.15;

    // Subtle 3D inner edge shadow
    float inner_edge = radius - ring_width * 0.5;
    float shadow = (1.0 - smoothstep(inner_edge, inner_edge + ring_width * 0.4, length(uv))) * ring_mask * 0.25;

    vec3 finalRGB = mix(backingColour + shadow, progressColour + shadow * 0.8, bar_pattern);
    f_color = vec4(finalRGB * ring_mask, ring_mask);
}