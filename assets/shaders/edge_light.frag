in vec2 v_uv;
out vec4 f_colour;

uniform float iTime;
uniform vec2 iResolution;
uniform float u_aspect_ratio;
uniform vec3 u_colour;
uniform vec3 u_edge_colour;
uniform float u_edge_intensity;
uniform float u_edge_width;
uniform float u_edge_softness;
uniform float u_edge_audio_reactivity;
uniform float u_audio_vu;

float edge_mask(vec2 uv, float aspect) {
    vec2 d = min(uv, 1.0 - uv);
    d.x *= aspect;
    float edge_dist = min(d.x, d.y);
    float width = (u_edge_width > 0.0) ? u_edge_width : 0.05;
    float softness = (u_edge_softness > 0.0) ? u_edge_softness : 1.0;
    float edge = smoothstep(width * 0.1, 0.0, edge_dist);
    return pow(edge, softness);
}

void main() {
    float aspect = (u_aspect_ratio > 0.0) ? u_aspect_ratio : (iResolution.x / max(1.0, iResolution.y));
    float edge = edge_mask(v_uv, aspect);
    float audio_boost = 1.0 + pow(max(0.0, u_audio_vu), 0.5) * u_edge_audio_reactivity;
    vec3 base = (length(u_edge_colour) > 0.001) ? u_edge_colour : mix(u_colour, vec3(1.0), 0.7) + 0.05;
    vec3 rgb = base * edge * u_edge_intensity * audio_boost;
    f_colour = vec4(rgb, clamp(edge * u_edge_intensity, 0.0, 1.0));
}