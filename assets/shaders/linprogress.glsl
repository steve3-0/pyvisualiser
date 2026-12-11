#version 330

in vec2 v_uv;
out vec4 f_color;

uniform float u_progress;
uniform vec3  u_colour;      // Foreground colour
uniform vec2  iResolution;

#define PI 3.14159265

// Distance from point p to segment ab (2D SDF)
float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 pa = p - a;
    vec2 ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h);
}

// Capsule / rounded-cap bar mask using exact SDF distance
float capsuleMask(vec2 p, vec2 a, vec2 b, float thickness, float feather) {
    float halfThick = thickness * 0.5;
    float dist = sdSegment(p, a, b) - halfThick;
    return 1.0 - smoothstep(-feather, feather, dist);
}

// Progress mask from left endpoint `a` along the bar toward `b`
float linearProgress(vec2 p, vec2 a, vec2 b, float thickness, float progress, float feather) {
    float pClamped = clamp(progress, 0.0, 1.0);
    if (pClamped <= 0.0001) {
        return 0.0;
    }

    vec2 endPoint = mix(a, b, pClamped);
    return capsuleMask(p, a, endPoint, thickness, feather);
}

vec3 srgbToLinear(vec3 c) {
    return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec3 boostSaturation(vec3 col, float amount) {
    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    return max(mix(vec3(luma), col, amount), vec3(0.0));
}

vec3 colour_correction(vec3 col, float saturation, float power, float vert_shade) {
    vec3 safe_col = max(col, vec3(0.0));
    vec3 curved = pow(safe_col, vec3(max(power, 0.0001)));

    float luma = dot(curved, vec3(0.2126, 0.7152, 0.0722));
    vec3 saturated = max(mix(vec3(luma), curved, saturation), vec3(0.0));

    return saturated * clamp(vert_shade, 0.0, 1.0);
}

void main() {
    vec2 uv = v_uv * 2.0 - 1.0;
    float aspect = iResolution.x / max(iResolution.y, 0.0001);
    uv.x *= aspect;
    float t = iTime;

    float progress = clamp(u_progress, 0.0, 1.0);

    float thickness = 0.95;
    float halfThick = thickness * 0.5;
    float margin    = 0.04;
    float halfLen   = max(0.0, aspect - halfThick - margin);

    vec2 barStart = vec2(-halfLen, 0.0);
    vec2 barEnd   = vec2( halfLen, 0.0);

    // Adjust exponent/gain if needed: e.g. pow(max(u_colour, 0.0), vec3(1.0)) = untouched, >1.0 darkens, <1.0 brightens
    // vec3 baseCol = boostSaturation(max(u_colour, vec3(0.0)), 1.35); // try 1.25–1.5
    // Defaults matching what worked well: saturation = 1.35, power = 1.0, no vertical fade (1.0)
    vec3 baseCol = colour_correction(u_colour, 1.35, 1.0, 1.0);

    vec3 backingColour  = baseCol * 0.5;
    vec3 progressColour = baseCol;
    // vec3 baseCol = max(u_colour, vec3(0.0));

    // vec3 backingColour  = baseCol * 0.65;
    // vec3 progressColour = baseCol;

    float backPattern = capsuleMask(uv, barStart, barEnd, thickness, 0.01);
    float barPattern  = linearProgress(uv, barStart, barEnd, thickness, progress, 0.01);

    // Subtle darkening toward the bottom of the bar without washing out progressColour
    float vertShade = mix(1.0, 0.8, clamp(0.5 - uv.y / max(thickness, 0.001), 0.0, 1.0));
    vec3 finalRGB = mix(backingColour, progressColour, barPattern) * vertShade;

    // Premultiplied output for ONE, ONE_MINUS_SRC_ALPHA blending
    f_color = vec4(finalRGB * backPattern, backPattern);
}


// #version 330

// out vec4 f_colour;

// uniform float u_progress;
// uniform vec3  u_colour;
// uniform vec2  u_frame_size; // Exact pixel width and height of this sub-frame!

// #define PI 3.14159265

// float sdSegment(vec2 p, vec2 a, vec2 b) {
//     vec2 pa = p - a;
//     vec2 ba = b - a;
//     float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
//     return length(pa - ba * h);
// }

// float capsuleMask(vec2 p, vec2 a, vec2 b, float thickness, float feather) {
//     float halfThick = thickness * 0.5;
//     float dist = sdSegment(p, a, b) - halfThick;
//     return 1.0 - smoothstep(-feather, feather, dist);
// }

// float linearProgress(vec2 p, vec2 a, vec2 b, float thickness, float progress, float feather) {
//     float pClamped = clamp(progress, 0.0, 1.0);
//     if (pClamped <= 0.0001) {
//         return 0.0;
//     }
//     vec2 endPoint = mix(a, b, pClamped);
//     return capsuleMask(p, a, endPoint, thickness, feather);
// }

// // void main() {
// //     float t = iTime;
// //     // Solid, unmasked, full-brightness neon cyan output:
// //     f_color = vec4(0.0, 1.0, 1.0, 1.0);
// // }

// void main() {
//     // 1. Calculate the TRUE local aspect ratio of this specific progress bar viewport:
//     float aspect = u_frame_size.x / max(u_frame_size.y, 1.0);
//     float t = iTime;

//     // 2. Map coordinates: X scaled by aspect, Y from -1.0 to 1.0
//     vec2 uv = (v_uv * 2.0 - 1.0);
//     uv.x *= aspect;

//     float progress = clamp(u_progress, 0.0, 1.0);

//     // Bar dimensions
//     float thickness = 0.5; // Thinner, elegant Hi-Fi track bar (half of cell height)
//     float halfThick = thickness * 0.5;
//     float margin    = 0.1;
//     float halfLen   = max(0.0, aspect - halfThick - margin);

//     vec2 barStart = vec2(-halfLen, 0.0);
//     vec2 barEnd   = vec2( halfLen, 0.0);

//     // Color resolution
//     vec3 baseCol = max(u_colour, vec3(0.0));
//     if (length(baseCol) < 0.1) {
//         baseCol = vec3(0.6, 0.6, 0.65); // Fallback visible light grey if colour was zero/black
//     }

//     vec3 backingColour  = baseCol * 0.25; // Darker inactive track
//     vec3 progressColour = baseCol * 1.2;  // Bright active bar

//     float feather = 0.03;
//     float backPattern = capsuleMask(uv, barStart, barEnd, thickness, feather);
//     float barPattern  = linearProgress(uv, barStart, barEnd, thickness, progress, feather);

//     vec3 finalRGB = mix(backingColour, progressColour, barPattern);

//     // Output with solid alpha where the capsule track exists
//     f_colour = vec4(finalRGB, backPattern);
// }