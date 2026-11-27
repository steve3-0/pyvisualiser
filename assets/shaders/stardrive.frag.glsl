// stardrive.glsl
#version 330
in vec2 v_uv;
out vec4 f_color;

uniform float iTime;
uniform vec2  iResolution;
uniform float u_bass;          // Bass energy for warp speed
uniform float u_starfield_speed;
uniform float u_comet_length;  // The tail length

// Helper for star positioning
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void main() {
    // 1. Center coordinates
    vec2 uv = (v_uv - 0.5);
    uv.x *= iResolution.x / iResolution.y;

    // 2. Hyperdrive Speed (Bass-driven)
    float warp = u_bass * 10.0;
    float time = iTime * (u_starfield_speed + warp);

    vec3 final_color = vec3(0.0);

    // 3. Layering for depth
    for(float i = 0.0; i < 1.0; i += 0.2) {
        float layer_depth = fract(i + time * 0.1);
        float star_size = mix(0.02, 0.005, layer_depth);
        
        // Wrap coordinates to create infinite movement
        vec2 pos = uv / (layer_depth + 0.001); 
        
        // Stretch into "comets" pointing to center based on distance
        float dist = length(pos);
        float angle = atan(pos.y, pos.x);
        
        // The "Hyperdrive" Streak: 
        // We stretch the star based on how close it is to the center (high velocity feel)
        float streak = clamp(dist * u_comet_length * 2.0, 0.0, 0.1);
        
        // Random star placement
        float star = step(0.99, hash(floor(pos * 50.0)));
        
        // Apply tail/streak
        vec3 star_color = vec3(1.0) * smoothstep(0.01, 0.0, dist - streak);
        
        final_color += star_color * (1.0 - layer_depth);
    }

    f_color = vec4(final_color, 1.0);
}