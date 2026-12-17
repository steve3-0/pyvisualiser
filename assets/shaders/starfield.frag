in vec2 v_uv;
out vec4 f_colour;

uniform float iTime;
uniform vec2 iResolution;
uniform float u_starfield_density;
uniform float u_starfield_speed;

float random(vec2 st) {
    return fract(sin(dot(st.xy, vec2(12.9898, 78.233))) * 43758.5453123);
}

void main() {
    float density = (u_starfield_density > 0.0) ? u_starfield_density : 50.0;
    float speed = (u_starfield_speed > 0.0) ? u_starfield_speed : 1.0;
    vec3 stars = vec3(0.0);

    for (float i = 1.0; i <= 3.0; i += 1.0) {
        float s = speed * 0.05 * i;
        vec2 shift = vec2(iTime * s, 0.0);
        vec2 uv_scaled = v_uv * 10.0 * i + shift;
        vec2 id = floor(uv_scaled);
        vec2 pos = fract(uv_scaled) - 0.5;
        float n = random(id);
        if (n > (1.0 - density * 0.002)) {
            float size = 0.1 * n;
            float star = 1.0 - smoothstep(0.0, size, length(pos));
            stars += vec3(star * n);
        }
    }
    f_colour = vec4(stars, clamp(length(stars), 0.0, 1.0));
}