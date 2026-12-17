in vec2 v_uv;
out vec4 f_colour;

uniform float iTime;
uniform vec2 iResolution;
uniform float u_aspect_ratio;
uniform float u_bass;
uniform float u_stardrive_density;
uniform float u_stardrive_speed;
uniform float u_comet_length;

float hashstar(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    float aspect = (u_aspect_ratio > 0.0) ? u_aspect_ratio : (iResolution.x / max(1.0, iResolution.y));
    float density = (u_stardrive_density > 0.0) ? u_stardrive_density : 80.0;
    float speed = (u_stardrive_speed > 0.0) ? u_stardrive_speed : 1.0;
    float comet_len = (u_comet_length > 0.0) ? u_comet_length : 0.5;

    float warp = u_bass * 10.0 * 0.25;
    float t = iTime * (speed * 0.02 + warp);
    vec3 stars = vec3(0.0);

    for (float layer = 0.0; layer < 4.0; layer += 1.0) {
        float depth = fract(layer * 0.25 + t);
        float scale = mix(28.0, 8.0, depth);

        vec2 centered = v_uv - vec2(0.5);
        centered.x *= aspect;

        float r = max(length(centered), 0.001);
        float angle = atan(centered.y, centered.x);
        vec2 cell_uv = vec2(angle * scale, r * scale * 0.35 - depth * 12.0);
        vec2 cell_id = floor(cell_uv);
        vec2 cell_f = fract(cell_uv) - 0.5;

        float rnd = hashstar(cell_id);
        float density_thresh = clamp(1.0 - (density * 0.0015), 0.70, 0.995);
        if (rnd > density_thresh) {
            float streak_len = mix(0.02, 0.25, clamp(comet_len, 0.0, 2.0)) * (0.3 + depth);
            float angular_dist = abs(cell_f.x);
            float radial_streak = smoothstep(streak_len * 2.0, 0.0, abs(cell_f.y)) * smoothstep(0.18, 0.01, angular_dist);
            float fade = smoothstep(0.0, 0.15, depth) * (1.0 - smoothstep(0.85, 1.0, depth));
            stars += vec3(0.85, 0.93, 1.0) * radial_streak * fade * (0.4 + 0.6 * rnd);
        }
    }
    f_colour = vec4(stars, clamp(length(stars), 0.0, 1.0));
}