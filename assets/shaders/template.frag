/*
 * pyvisualiser Standard Shader Template
 * Cross-Platform Intersection: OpenGL 3.3 Core Profile & OpenGL ES 3.1
 *
 * Rules:
 * - Do NOT declare #version (injected automatically at runtime by RenderContext).
 * - Always use explicit decimal literals for floats (e.g. 1.0, 0.0, not 1 or .5).
 * - Use 'v_uv' (0.0 to 1.0) and map to aspect-corrected centered space [-1.0, 1.0].
 * - Standard output variable is 'f_color' (vec4).
 */

in vec2 v_uv;
out vec4 f_color;

// System Uniforms
uniform float iTime;         // Frame time in seconds
uniform vec2  iResolution;   // Local viewport resolution in physical pixels
uniform vec3  u_colour;      // Active theme color (0.0 to 1.0 RGB)

// Audio Telemetry Uniforms
uniform float u_vu;          // Calibrated mono RMS volume (0.0 to 1.0)
uniform float u_bass;        // Low-frequency octave band energy
uniform float u_treble;      // High-frequency energy
uniform float u_bpm;         // Detected Beats Per Minute
uniform bool  u_beat;        // True on transient beat attack
uniform float u_centroid;    // Spectral centroid (brightness / spectral center)
uniform float u_flux;        // Spectral flux (rate of frequency change)
uniform float u_kurtosis;    // Spectral kurtosis (tonal vs noise ratio)

#define PI 3.14159265358979323846

void main() {
    // 1. Center coordinates [-1.0, 1.0] and correct for aspect ratio
    vec2 uv = v_uv * 2.0 - 1.0;
    float aspect = iResolution.x / max(iResolution.y, 0.0001);
    uv.x *= aspect;

    // 2. Audio-reactive pulsation
    float pulse = 1.0 + (u_vu * 0.3) + (u_bass * 0.1);
    float dist = length(uv);

    // 3. Simple procedural pattern (Example: concentric reactive rings)
    float rings = sin(dist * 12.0 - iTime * 3.0) * 0.5 + 0.5;
    float glow = 0.02 / max(abs(dist - 0.5 * pulse), 0.001);

    // 4. Color modulation
    vec3 baseCol = (length(u_colour) > 0.01) ? u_colour : vec3(0.2, 0.6, 1.0);
    vec3 finalRGB = baseCol * (rings * 0.5 + glow);

    // 5. Premultiplied alpha output
    f_color = vec4(finalRGB, clamp(length(finalRGB), 0.0, 1.0));
}