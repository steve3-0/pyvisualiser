in vec2 v_uv;
out vec4 f_colour;

uniform vec3 u_colour;
uniform float u_colour_opacity;
uniform float iTime;
uniform vec2 iResolution;

// Texture Layer
uniform bool u_has_texture;
uniform sampler2D u_texture;
uniform float u_texture_opacity;

// Audio Reactor Uniforms
uniform float u_volume;
uniform float u_centroid;
uniform float u_flux;
uniform bool  u_beat;
uniform float u_kurtosis;
uniform float u_vu;
uniform float u_bass;
uniform float u_treble;
uniform float u_audio_vu;

// Vignette
uniform float u_vignette_strength;
uniform float u_vignette_radius;
uniform float u_vignette_softness;

// Noise
uniform float u_noise_strength;

// Ambient Radial Glow
uniform vec3 u_ambient_colour;
uniform float u_ambient_opacity;
uniform float u_ambient_radius;
uniform float u_ambient_softness;

// Reactive Glow
uniform vec3 u_reactive_colour;
uniform float u_reactive_intensity;

// Peak Accent
uniform vec3 u_peak_accent_colour;
uniform float u_peak_intensity;

// Starfield
uniform float u_starfield_density;
uniform float u_starfield_speed;

// Stardrive
uniform float u_stardrive_density;
uniform float u_stardrive_speed;
uniform float u_comet_length;

// Cloud
uniform float u_cloud_opacity;

// Panel Edge Lighting
uniform vec3  u_edge_colour;
uniform float u_edge_intensity;
uniform float u_edge_width;
uniform float u_edge_softness;
uniform float u_edge_audio_reactivity;
uniform float u_aspect_ratio;

// Dynamic Pattern Support
uniform bool u_use_pattern;
uniform vec2 u_frame_offset;
uniform vec2 u_frame_size;
uniform vec2 u_screen_size;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(a, b, u.x) + (c - a) * u.y * (1.0 - u.x) + (d - b) * u.x * u.y;
}

float edge_mask(vec2 uv) {
    vec2 d = min(uv, 1.0 - uv);
    d.x *= u_aspect_ratio;
    float edge_dist = min(d.x, d.y);
    float edge = smoothstep(u_edge_width * 0.1, 0.0, edge_dist);
    return pow(edge, u_edge_softness);
}

float hashstar(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// --- INJECTED PATTERN CODE PLACEHOLDER ---
// __INJECTED_PATTERN__

void main() {
    vec4 colour = vec4(u_colour, u_colour_opacity);

    // 1. Dynamic Pattern Shader (Updates both RGB and Alpha)
    if (u_use_pattern) {
        vec2 screen_coords = u_frame_offset + v_uv * u_frame_size;
        vec4 pattern_col = run_pattern(u_screen_size, screen_coords);
        colour.rgb = mix(colour.rgb, pattern_col.rgb, pattern_col.a);
        colour.a = max(colour.a, pattern_col.a);
    }

    // 2. Texture Layer
    if (u_has_texture) {
        vec4 texcolour = texture(u_texture, v_uv);
        colour = mix(colour, texcolour, u_texture_opacity);
    }

    // 3. Film Grain Noise
    if (u_noise_strength > 0.0) {
        float noise_val = random(v_uv + iTime * 0.1);
        colour.rgb += (noise_val - 0.5) * u_noise_strength;
    }

    // 4. Ambient Radial Glow
    if (u_ambient_opacity > 0.0) {
        vec2 centered_uv = v_uv - vec2(0.5, 0.0);
        centered_uv.x *= u_aspect_ratio;
        float dist = length(centered_uv);
        float glow = 1.0 - smoothstep(u_ambient_radius - u_ambient_softness, u_ambient_radius + u_ambient_softness, dist);
        colour.rgb = mix(colour.rgb, u_ambient_colour, clamp(glow * u_ambient_opacity, 0.0, 1.0));
        colour.a = max(colour.a, glow * u_ambient_opacity);
    }

    // 5. Reactive Center Pulse
    if (u_reactive_intensity > 0.0) {
        vec2 centered = v_uv - vec2(0.5);
        centered.x *= u_aspect_ratio;
        float dist = length(centered);
        float glow = 1.0 - smoothstep(0.0, 0.6, dist);
        colour.rgb += u_reactive_colour * glow * u_reactive_intensity;
        colour.a = max(colour.a, glow * u_reactive_intensity);
    }

    // 6. Peak Flash Accent
    if (u_peak_intensity > 0.0) {
        vec2 centered = v_uv - vec2(0.5);
        centered.x *= u_aspect_ratio;
        float peak_dist = length(centered);
        float peak_glow = (1.0 - smoothstep(0.05, 0.2, peak_dist)) * u_peak_intensity;
        colour.rgb += u_peak_accent_colour * peak_glow;
        colour.a = max(colour.a, peak_glow);
    }

    // 7. Vignette
    if (u_vignette_strength > 0.0) {
        vec2 centered = v_uv - vec2(0.5);
        centered.x *= u_aspect_ratio;
        float d = length(centered);
        float v = smoothstep(u_vignette_radius, u_vignette_radius + u_vignette_softness, d);
        colour.rgb = mix(colour.rgb, vec3(0.0), clamp(v * u_vignette_strength, 0.0, 1.0));
    }

    // 8. Procedural Starfield
    if (u_starfield_density > 0.0) {
        for (float i = 1.0; i <= 3.0; i += 1.0) {
            float speed = u_starfield_speed * 0.05 * i;
            vec2 shift = vec2(iTime * speed, 0.0);
            vec2 uv_scaled = v_uv * 10.0 * i + shift;
            vec2 id = floor(uv_scaled);
            vec2 pos = fract(uv_scaled) - 0.5;
            float n = random(id);
            if (n > (1.0 - u_starfield_density * 0.002)) {
                float size = 0.1 * n;
                float star = 1.0 - smoothstep(0.0, size, length(pos));
                colour.rgb += vec3(star * n);
                colour.a = max(colour.a, star * n);
            }
        }
    }

    // 9. Stardrive
    if (u_stardrive_density > 0.0) {
        float warp = u_bass * 10.0 * 0.25;
        float t = iTime * (u_stardrive_speed * 0.02 + warp);

        for (float layer = 0.0; layer < 4.0; layer += 1.0) {
            float depth = fract(layer * 0.25 + t);
            float scale = mix(28.0, 8.0, depth);

            vec2 centered = v_uv - vec2(0.5);
            centered.x *= u_aspect_ratio;

            float r = max(length(centered), 0.001);
            float angle = atan(centered.y, centered.x);
            vec2 cell_uv = vec2(angle * scale, r * scale * 0.35 - depth * 12.0);
            vec2 cell_id = floor(cell_uv);
            vec2 cell_f = fract(cell_uv) - 0.5;

            float rnd = hashstar(cell_id);
            float density_thresh = clamp(1.0 - (u_stardrive_density * 0.0015), 0.70, 0.995);
            if (rnd > density_thresh) {
                float streak_len = mix(0.02, 0.25, clamp(u_comet_length, 0.0, 2.0)) * (0.3 + depth);
                float angular_dist = abs(cell_f.x);
                float radial_streak = smoothstep(streak_len * 2.0, 0.0, abs(cell_f.y)) * smoothstep(0.18, 0.01, angular_dist);
                float fade = smoothstep(0.0, 0.15, depth) * (1.0 - smoothstep(0.85, 1.0, depth));
                vec3 streak_col = vec3(0.85, 0.93, 1.0) * radial_streak * fade * (0.4 + 0.6 * rnd);
                colour.rgb += streak_col;
                colour.a = max(colour.a, radial_streak * fade);
            }
        }
    }

    // 10. Procedural Vapor Clouds
    if (u_cloud_opacity > 0.0) {
        vec2 center = v_uv - 0.5;
        center.x *= u_aspect_ratio;
        float dist = length(center);
        float vig = 1.0 - smoothstep(0.3, 0.9, dist);
        float t = iTime * 0.05;
        float n = noise(v_uv * 4.0 + vec2(t, t * 0.3));
        float n2 = noise(v_uv * 2.0 - vec2(t * 0.2, t * 0.5));
        float blend = mix(n, n2, 0.5);
        float brightness = pow(blend, 1.5) * 0.6 + 0.15 + pow(max(0.0, u_audio_vu), 0.5) * 0.05;
        vec3 col1 = max(u_colour * 4.0, vec3(0.01));
        vec3 col2 = u_colour * 25.0 + 0.05;
        vec3 cloud_rgb = mix(col1, col2, pow(blend, 1.4));
        colour.rgb = mix(colour.rgb, cloud_rgb * brightness * vig, u_cloud_opacity);
        colour.a = max(colour.a, u_cloud_opacity * vig);
    }

    // 11. Panel Edge Ambient Lighting
    if (u_edge_intensity > 0.0) {
        float edge = edge_mask(v_uv);
        float audio_boost = 1.0 + pow(max(0.0, u_audio_vu), 0.5) * u_edge_audio_reactivity;
        vec3 edge_col = mix(u_colour, vec3(1.0), 0.7) + 0.05;
        colour.rgb += edge_col * edge * u_edge_intensity * audio_boost;
        colour.a = max(colour.a, edge * u_edge_intensity);
    }

    f_colour = colour;
}