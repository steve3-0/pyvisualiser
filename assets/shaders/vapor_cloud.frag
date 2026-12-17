in vec2 v_uv;
out vec4 f_colour;

uniform float iTime;
uniform vec2 iResolution;
uniform float u_aspect_ratio;
uniform float u_audio_vu;
uniform float u_cloud_opacity;
uniform vec3 u_colour;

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

void main() {
    float aspect = (u_aspect_ratio > 0.0) ? u_aspect_ratio : (iResolution.x / max(1.0, iResolution.y));
    vec2 center = v_uv - 0.5;
    center.x *= aspect;
    float dist = length(center);
    float vig = 1.0 - smoothstep(0.3, 0.9, dist);
    float t = iTime * 0.05;
    float n = noise(v_uv * 4.0 + vec2(t, t * 0.3));
    float n2 = noise(v_uv * 2.0 - vec2(t * 0.2, t * 0.5));
    float blend = mix(n, n2, 0.5);
    float brightness = pow(blend, 1.5) * 0.6 + 0.15 + pow(max(0.0, u_audio_vu), 0.5) * 0.05;
    vec3 base = (length(u_colour) > 0.001) ? u_colour : vec3(0.1, 0.15, 0.3);
    vec3 col1 = max(base * 4.0, vec3(0.01));
    vec3 col2 = base * 25.0 + 0.05;
    vec3 cloud_rgb = mix(col1, col2, pow(blend, 1.4)) * brightness * vig;
    float opacity = (u_cloud_opacity > 0.0) ? u_cloud_opacity : 0.7;
    f_colour = vec4(cloud_rgb * opacity, clamp(length(cloud_rgb) * opacity, 0.0, 1.0));
}