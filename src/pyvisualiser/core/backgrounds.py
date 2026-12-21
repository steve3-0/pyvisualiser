'''
Mar 2026 Baloothebear4 v1

Background system supporting both full-screen and localized sub-frame
GPU-accelerated procedural backgrounds, edge lighting, shaders, and textures.

v1.0 baloothebear4 Mar 2026   Original ModernGL backgrounds
v2.4 baloothebear4 Dec 2026   Pristine 770-Line Multi-Layer Composite & Universal Shader Injection
'''

import os
import re
import time
import random
from typing import Optional
import pygame
import moderngl
import numpy as np

from pyvisualiser.core.framecore import Frame, Cache, Colour, get_asset_path
from pyvisualiser.core.components import Image
from pyvisualiser.core.render import RenderPass, RenderContext, RenderTarget
from pyvisualiser.styles.styles import *
from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.styles.snapshots import AudioSnapshot, MediaSnapshot


class Background:
    def __init__(self, frame, background=None, visuals=None):
        self.frame = frame
        self.background = background
        self.background_base = None

        if background is None:
            self.background_base = None
        elif isinstance(background, BackgroundStyle):
            self.background_base = BackgroundBase(frame, background)
        else:
            print("WARNING>Background class using legacy API ", type(frame).__name__, type(frame.platform).__name__, background)
            self.background_base = BackgroundBase(frame, BackgroundStyle())

    def draw(self, audio=None, media=None):
        if self.background_base is not None:
            self.background_base.draw(audio=audio, media=media)

    def __str__(self):
        return str(self.background)


class BackgroundLighting:
    """Manages audio-reactive state for background shaders using AudioSnapshot."""
    def __init__(self, style: BackgroundStyle):
        self.style = style
        self.reactive_intensity = 0.0
        self.peak_intensity = 0.0
        self.audio_vu = 0.0
        self.bass = 0.0
        self.treble = 0.0
        self.audio_analysis = {}
        self.last_update = time.time()

    def update(self, audio: Optional[AudioSnapshot] = None):
        """Update reactive state strictly from AudioSnapshot."""
        if audio is None:
            return

        now = time.time()
        dt = now - self.last_update
        self.last_update = now

        vu_mono = audio.get_vu('mono')

        # 1. Reactive Glow
        rg = self.style.reactive_glow
        if rg:
            threshold = getattr(rg, 'threshold', 0.2)
            attack = getattr(rg, 'attack', 0.5)
            decay = getattr(rg, 'decay', 0.1)

            target = 0.0
            if vu_mono > threshold:
                target = (vu_mono - threshold) / max(0.001, (1.0 - threshold))
            rate = attack if target > self.reactive_intensity else decay
            self.reactive_intensity += (target - self.reactive_intensity) * rate

        # 2. Peak Accent
        pa = self.style.peak_accent
        if pa:
            threshold = getattr(pa, 'threshold', 0.9)
            attack = getattr(pa, 'attack', 0.1)
            decay = getattr(pa, 'decay', 0.5)

            target_peak = 1.0 if vu_mono > threshold else 0.0
            rate = attack if target_peak > self.peak_intensity else decay
            self.peak_intensity += (target_peak - self.peak_intensity) * rate

        # 3. Direct Metrics from Snapshot
        self.audio_vu = vu_mono
        self.bass = float(audio.bass)
        self.treble = float(audio.treble)
        self.audio_analysis = audio.analysis if hasattr(audio, 'analysis') else {}


class BackgroundImage:
    """Manages static background textures and dynamic live artwork (album/artist) as GPU textures."""
    def __init__(self, parent, style: BackgroundStyle, context: RenderContext):
        self.style = style
        self.context = context
        self.parent = parent
        self.texture: moderngl.Texture | None = None
        self.image_container: Image | None = None
        self._last_art_ref = None
        self._has_updated_dynamic = False

        img_style = self.style.effective_image_style
        default_img = getattr(img_style, 'default_texture', 'blank_art.png') or 'blank_art.png'
        blur_val = getattr(img_style, 'blur', 0.0) or 0.0

        self.image_container = Image(
            self.parent,
            default_image=default_img,
            opacity=img_style.opacity,
            blur=blur_val
        )

        self._load_texture()

    def _upload_surface(self, surface: pygame.Surface):
        surface = pygame.transform.flip(surface, False, True)
        rgba_data = pygame.image.tostring(surface, "RGBA", False)
        if self.texture is not None:
            try:
                self.texture.release()
            except Exception:
                pass
        self.texture = self.context.ctx.texture(surface.get_size(), 4, rgba_data)
        self.texture.build_mipmaps()
        self.texture.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)

    def _load_texture(self):
        ref = self.style.texture_path
        if not ref or ref in ('album', 'artist'):
            return

        try:
            path = get_asset_path('backgrounds', ref)
            surface = pygame.image.load(path).convert_alpha()
            self._upload_surface(surface)
        except Exception as e:
            print(f"BackgroundImage> Failed to load texture '{ref}': {e}")

    def update_dynamic_art(self, media: Optional[MediaSnapshot] = None):
        ref = self.style.texture_path
        if ref not in ('album', 'artist'):
            return

        art_ref = None
        if media is not None:
            art_ref = media.get_art(ref)
        elif hasattr(self.parent, 'platform'):
            art_ref = getattr(self.parent.platform, f"{ref}_art", None)

        if self._has_updated_dynamic and art_ref == self._last_art_ref:
            return

        try:
            target_wh = self.parent.abs_background()[-2:]
            surface = self.image_container.scaleInProportion(art_ref, target_wh=target_wh)
            if surface is not None:
                self._upload_surface(surface)
                self._last_art_ref = art_ref
                self._has_updated_dynamic = True
        except Exception as e:
            print(f"BackgroundImage> Failed to load dynamic art '{art_ref}': {e}")

    def close(self):
        if hasattr(self, 'texture') and self.texture is not None:
            try:
                self.texture.release()
            except Exception:
                pass
            self.texture = None

    def __del__(self):
        self.close()


class BackgroundRenderPass(RenderPass):
    """
    Dedicated pass rendering procedural background layers, edge lighting,
    and injected custom GLSL pattern shaders.
    """
    DEFAULT_VERT = """
        in vec2 in_vert;
        in vec2 in_uv;
        out vec2 v_uv;
        void main() {
            gl_Position = vec4(in_vert, 0.0, 1.0);
            v_uv = in_uv;
        }
    """

    FRAGMENT_TEMPLATE = """
        in vec2 v_uv;
        out vec4 o_frag_color;

        uniform vec3 u_colour;
        uniform float u_colour_opacity;
        uniform float iTime;
        uniform vec2 iResolution;

        // Texture
        uniform bool u_has_texture;
        uniform sampler2D u_texture;
        uniform float u_texture_opacity;

        // Audio Analysis Uniforms (Available to all background shaders)
        uniform float u_volume;
        uniform float u_centroid;
        uniform float u_flux;
        uniform bool  u_beat;
        uniform float u_kurtosis;
        uniform float u_vu;
        uniform float u_bass;
        uniform float u_treble;

        // Vignette
        uniform float u_vignette_strength;
        uniform float u_vignette_radius;
        uniform float u_vignette_softness;

        // Noise
        uniform float u_noise_strength;

        // Ambient Glow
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
        uniform float u_audio_vu;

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
            float edge = smoothstep(max(u_edge_width, 0.001) * 0.1, 0.0, edge_dist);
            return pow(edge, max(u_edge_softness, 0.001));
        }

        // --- INJECTED PATTERN CODE START ---
        %s
        // --- INJECTED PATTERN CODE END ---

        // Helper for star positioning
        float hashstar(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
        }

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

            // 9. StarDrive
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

            // Write definitively to the fragment output register
            o_frag_color = colour;
        }
    """

    def __init__(self, context: RenderContext, style: BackgroundStyle, image: BackgroundImage, lighting: BackgroundLighting):
        super().__init__(context)
        self.style = style
        self.image = image
        self.lighting = lighting
        self.start_time = time.time()
        self.viewport: tuple[int, int, int, int] | None = None

        raw_shader = style.shader
        if hasattr(raw_shader, 'shader_name'):
            shader_name = raw_shader.shader_name
        elif raw_shader is True:
            shader_name = 'balatro'
        else:
            shader_name = raw_shader

        self.has_shader = bool(shader_name and shader_name is not False)

        pattern_code = ""
        if self.has_shader:
            pattern_code = self._load_shader_pattern(str(shader_name))

        if not pattern_code:
            pattern_code = "vec4 run_pattern(vec2 s, vec2 c) { return vec4(0.0); }"

        full_frag_src = self.FRAGMENT_TEMPLATE % pattern_code

        self.prog = self.context.compile_program(
            vertex_shader=self.DEFAULT_VERT,
            fragment_shader=full_frag_src
        )
        self.quad_vao = self.ctx.simple_vertex_array(self.prog, context.get_quad_buffer(), 'in_vert', 'in_uv')

    def _load_shader_pattern(self, shader_name: str) -> str:
        """Adapts external shaders (effect, main, mainImage) with safe isolated output macros."""
        if hasattr(shader_name, 'shader_name'):
            shader_name = shader_name.shader_name

        path = None
        for ext in ['.frag', '.frag.glsl', '.glsl']:
            try:
                p = get_asset_path('shaders', f"{shader_name}{ext}")
                if os.path.exists(p):
                    path = p
                    break
            except Exception:
                pass

        if not path or not os.path.exists(path):
            try:
                dummy_path = get_asset_path('shaders', 'balatro.frag')
                shaders_dir = os.path.dirname(dummy_path)
                target = str(shader_name).lower().replace(" ", "").replace("_", "")
                if os.path.exists(shaders_dir):
                    for fname in os.listdir(shaders_dir):
                        base, ext = os.path.splitext(fname)
                        cleaned_base = base.lower().replace(" ", "").replace("_", "")
                        if cleaned_base == target and ext in ('.frag', '.glsl'):
                            path = os.path.join(shaders_dir, fname)
                            break
            except Exception:
                pass

        if not path or not os.path.exists(path):
            print(f"BackgroundRenderPass> Warning: Pattern shader '{shader_name}' not found.")
            return "vec4 run_pattern(vec2 s, vec2 c) { return vec4(0.0); }"

        try:
            with open(path, 'r', encoding='utf-8') as f:
                src = f.read()

            lines = []
            duplicate_uniforms = {
                'iTime', 'iResolution', 'u_colour', 'u_colour_opacity',
                'u_volume', 'u_centroid', 'u_flux', 'u_beat', 'u_kurtosis',
                'u_vu', 'u_bass', 'u_treble', 'v_uv', 'f_colour', 'f_color', 'fragColor', 'o_frag_color'
            }
            for line in src.splitlines():
                stripped = line.strip()
                if stripped.startswith('#version'):
                    continue
                if stripped.startswith('uniform ') or stripped.startswith('in ') or stripped.startswith('out '):
                    tokens = stripped.replace(';', ' ').split()
                    if len(tokens) >= 3 and tokens[2] in duplicate_uniforms:
                        continue
                lines.append(line)
            clean_src = "\n".join(lines)

            # CRITICAL 1: Unconditionally rename any void main() in clean_src to void pattern_main()
            # This completely avoids Function 'main' redefinition collisions
            clean_src = re.sub(r'\bvoid\s+main\s*\(\s*(void)?\s*\)', 'void pattern_main()', clean_src)

            has_effect = 'vec4 effect(' in clean_src
            has_main_image = 'void mainImage(' in clean_src
            has_pattern_main = 'void pattern_main()' in clean_src

            macro_lines = []
            if has_effect:
                macro_lines.append("#define PATTERN_USES_EFFECT 1")
            elif has_main_image:
                macro_lines.append("#define PATTERN_USES_MAIN_IMAGE 1")
            elif not has_pattern_main:
                clean_src += "\nvoid pattern_main() { pattern_out = vec4(0.0); }\n"

            macros_str = "\n".join(macro_lines)

            # CRITICAL 2: Define redirection macros for the injected code, then #undef them
            # so they can NEVER shadow the template's final output write (o_frag_color = colour;)
            code = f"""
{macros_str}
vec4 pattern_out = vec4(0.0);
#define f_color pattern_out
#define f_colour pattern_out
#define fragColor pattern_out

{clean_src}

#undef f_color
#undef f_colour
#undef fragColor

vec4 run_pattern(vec2 screenSize, vec2 screen_coords) {{
    pattern_out = vec4(0.0, 0.0, 0.0, 1.0);
    vec2 iResolution = screenSize;
    #ifdef PATTERN_USES_EFFECT
        pattern_out = effect(screenSize, screen_coords);
    #elif defined(PATTERN_USES_MAIN_IMAGE)
        mainImage(pattern_out, screen_coords);
    #else
        pattern_main();
    #endif
    if (pattern_out.a <= 0.001) {{
        pattern_out.a = 1.0;
    }}
    return pattern_out;
}}
"""
            return code
        except Exception as e:
            print(f"BackgroundRenderPass> Error compiling pattern '{shader_name}': {e}")
            return "vec4 run_pattern(vec2 s, vec2 c) { return vec4(0.0); }"

    def render(self, target: RenderTarget | None = None, **kwargs):
        if target:
            target.use()
            target_w, target_h = target.width, target.height
        else:
            if self.ctx.screen is not None:
                self.ctx.screen.use()
            else:
                self.ctx.fbo.use()
            target_w, target_h = self.context.physical_width, self.context.physical_height

        original_scissor = self.ctx.scissor
        try:
            if self.viewport is not None:
                vx, vy, vw, vh = self.viewport
                self.ctx.viewport = (vx, vy, vw, vh)
                self.ctx.scissor = (vx, vy, vw, vh)
                aspect = float(vw / max(1, vh))
                eff_w, eff_h = vw, vh
                frame_off = (float(vx), float(vy))
                frame_sz = (float(vw), float(vh))
            else:
                self.ctx.viewport = (0, 0, target_w, target_h)
                self.ctx.scissor = None
                aspect = float(target_w / max(1, target_h))
                eff_w, eff_h = target_w, target_h
                frame_off = (0.0, 0.0)
                frame_sz = (float(target_w), float(target_h))

            self.ctx.disable(moderngl.DEPTH_TEST)
            self.ctx.disable(moderngl.CULL_FACE)
            self.ctx.depth_mask = False
            self.ctx.blend_func_separate = (
                moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA,
                moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
            )

            prog = self.prog

            if 'iTime' in prog:
                prog['iTime'].value = float(time.time() - self.start_time)
            if 'iResolution' in prog:
                prog['iResolution'].value = (float(eff_w), float(eff_h))
            if 'u_screen_size' in prog:
                prog['u_screen_size'].value = (float(target_w), float(target_h))
            if 'u_frame_offset' in prog:
                prog['u_frame_offset'].value = frame_off
            if 'u_frame_size' in prog:
                prog['u_frame_size'].value = frame_sz
            if 'u_aspect_ratio' in prog:
                prog['u_aspect_ratio'].value = aspect

            vu = float(self.lighting.audio_vu)
            bass = float(self.lighting.bass)
            treble = float(self.lighting.treble)
            if 'u_volume' in prog: prog['u_volume'].value = vu
            if 'u_vu' in prog: prog['u_vu'].value = vu
            if 'u_audio_vu' in prog: prog['u_audio_vu'].value = vu
            if 'u_bass' in prog: prog['u_bass'].value = bass
            if 'u_treble' in prog: prog['u_treble'].value = treble

            if hasattr(self.lighting, 'audio_analysis'):
                for key, val in self.lighting.audio_analysis.items():
                    u_key = f"u_{key}"
                    if u_key in prog:
                        prog[u_key].value = int(val) if isinstance(val, bool) else float(val)

            # CRITICAL 3: Non-zero theme fallback so palette multiplication (e.g. pinkball) is never 0
            resolver = getattr(self, 'colour_resolver', lambda x: (0.2, 0.6, 1.0))
            col_token = self.style.colour if self.style.colour is not None else 'primary'
            c_rgb = resolver(col_token)
            if sum(c_rgb) < 0.05:
                c_rgb = (0.2, 0.6, 1.0)

            if 'u_colour' in prog:
                prog['u_colour'].value = c_rgb
            if 'u_colour_opacity' in prog:
                op = float(self.style.colour_opacity) if self.style.colour is not None else 0.0
                if op > 1.0: op = 1.0
                prog['u_colour_opacity'].value = op

            if self.image and self.image.texture:
                self.image.texture.use(location=0)
                if 'u_texture' in prog:
                    prog['u_texture'].value = 0
                if 'u_texture_opacity' in prog:
                    img_style = self.style.effective_image_style
                    op = min(1.0, max(0.0, float(img_style.opacity)))
                    prog['u_texture_opacity'].value = op
                if 'u_has_texture' in prog:
                    prog['u_has_texture'].value = True
            else:
                self.context.empty_texture.use(location=0)
                if 'u_texture' in prog:
                    prog['u_texture'].value = 0
                if 'u_has_texture' in prog:
                    prog['u_has_texture'].value = False

            v = self.style.vignette
            if v and 'u_vignette_strength' in prog:
                if not isinstance(v, VignetteStyle): v = VignetteStyle()
                prog['u_vignette_strength'].value = float(v.strength)
                prog['u_vignette_radius'].value = float(v.radius)
                prog['u_vignette_softness'].value = float(v.softness)
            elif 'u_vignette_strength' in prog:
                prog['u_vignette_strength'].value = 0.0

            n = self.style.noise
            if n and 'u_noise_strength' in prog:
                if not isinstance(n, NoiseStyle): n = NoiseStyle()
                prog['u_noise_strength'].value = float(n.strength)
            elif 'u_noise_strength' in prog:
                prog['u_noise_strength'].value = 0.0

            ag = self.style.ambient_glow
            if ag and 'u_ambient_opacity' in prog:
                if not isinstance(ag, AmbientGlowStyle): ag = AmbientGlowStyle()
                if 'u_ambient_colour' in prog: prog['u_ambient_colour'].value = resolver(ag.colour)
                prog['u_ambient_opacity'].value = float(ag.opacity)
                if 'u_ambient_radius' in prog: prog['u_ambient_radius'].value = float(ag.radius)
                if 'u_ambient_softness' in prog: prog['u_ambient_softness'].value = float(ag.softness)
            elif 'u_ambient_opacity' in prog:
                prog['u_ambient_opacity'].value = 0.0

            rg = self.style.reactive_glow
            if rg and 'u_reactive_intensity' in prog:
                if not isinstance(rg, ReactiveGlowStyle): rg = ReactiveGlowStyle()
                if 'u_reactive_colour' in prog: prog['u_reactive_colour'].value = resolver(rg.colour)
                prog['u_reactive_intensity'].value = float(self.lighting.reactive_intensity)
            elif 'u_reactive_intensity' in prog:
                prog['u_reactive_intensity'].value = 0.0

            pa = self.style.peak_accent
            if pa and 'u_peak_intensity' in prog:
                if not isinstance(pa, PeakAccentStyle): pa = PeakAccentStyle()
                if 'u_peak_accent_colour' in prog: prog['u_peak_accent_colour'].value = resolver(pa.colour)
                prog['u_peak_intensity'].value = float(self.lighting.peak_intensity)
            elif 'u_peak_intensity' in prog:
                prog['u_peak_intensity'].value = 0.0

            sf = self.style.starfield
            if isinstance(sf, StarfieldStyle) and 'u_starfield_density' in prog:
                prog['u_starfield_density'].value = float(sf.density)
                if 'u_starfield_speed' in prog: prog['u_starfield_speed'].value = float(sf.speed)
            elif 'u_starfield_density' in prog:
                prog['u_starfield_density'].value = 0.0

            sd = self.style.stardrive
            if isinstance(sd, StardriveStyle) and 'u_stardrive_density' in prog:
                prog['u_stardrive_density'].value = float(sd.density)
                if 'u_stardrive_speed' in prog: prog['u_stardrive_speed'].value = float(sd.speed)
                if 'u_comet_length' in prog: prog['u_comet_length'].value = float(sd.comet_length)
            elif 'u_stardrive_density' in prog:
                prog['u_stardrive_density'].value = 0.0

            cloud = self.style.cloud
            if cloud and 'u_cloud_opacity' in prog:
                if not isinstance(cloud, CloudStyle): cloud = CloudStyle()
                prog['u_cloud_opacity'].value = float(cloud.opacity)
            elif 'u_cloud_opacity' in prog:
                prog['u_cloud_opacity'].value = 0.0

            edge_style = self.style.edge_light
            if edge_style and 'u_edge_intensity' in prog:
                prog['u_edge_intensity'].value = float(edge_style.intensity)
                if 'u_edge_width' in prog: prog['u_edge_width'].value = float(edge_style.width)
                if 'u_edge_softness' in prog: prog['u_edge_softness'].value = float(edge_style.softness)
                if 'u_edge_audio_reactivity' in prog: prog['u_edge_audio_reactivity'].value = float(edge_style.audio_reactivity)
            elif 'u_edge_intensity' in prog:
                prog['u_edge_intensity'].value = 0.0

            if 'u_use_pattern' in prog:
                prog['u_use_pattern'].value = self.has_shader

            self.quad_vao.render(moderngl.TRIANGLE_STRIP)

        finally:
            self.ctx.scissor = original_scissor

    def close(self):
        try:
            if hasattr(self, 'quad_vao') and self.quad_vao:
                self.quad_vao.release()
        except Exception:
            pass
        self.quad_vao = None
        self.prog = None


class BackgroundBase:
    """Public background binding coordinating state, texture, and the render pass."""
    def __init__(self, frame, style: BackgroundStyle):
        self.frame = frame
        self.style = style
        self.engine = frame.platform.gfx_driver
        self.artwork = None
        self.initialized = False

        self.lighting = BackgroundLighting(style)
        self.image = None
        self.render_pass = None

        has_shader_effect = bool(
            style.shader
            or style.texture_path
            or (style.texture_style and style.texture_path)
            or style.vignette
            or style.noise
            or style.ambient_glow
            or style.reactive_glow
            or style.peak_accent
            or style.starfield
            or style.stardrive
            or style.cloud
            or style.edge_light
        )
        self.is_simple_card = not has_shader_effect

    def _ensure_gl_initialized(self):
        if self.initialized:
            return
        if not hasattr(self.engine, 'render_context') or not self.engine.render_context:
            return

        self.image = BackgroundImage(self.frame, self.style, self.engine.render_context)
        self.render_pass = BackgroundRenderPass(self.engine.render_context, self.style, self.image, self.lighting)
        self.render_pass.colour_resolver = self._resolve_colour
        self.initialized = True

    def _resolve_colour(self, colour_token):
        if not colour_token:
            return (0.2, 0.6, 1.0)

        frame_colours = getattr(self.frame, 'colours', None)
        if frame_colours and isinstance(frame_colours, dict) and colour_token in frame_colours:
            raw = frame_colours[colour_token]
            if isinstance(raw, (tuple, list)) and len(raw) >= 3:
                return (raw[0] / 255.0, raw[1] / 255.0, raw[2] / 255.0)

        return ProfileManager.resolve_color_float(colour_token)

    def update(self, audio: Optional[AudioSnapshot] = None, media: Optional[MediaSnapshot] = None):
        self.lighting.update(audio)
        if hasattr(self, 'image') and self.image:
            self.image.update_dynamic_art(media)

    def draw(self, audio=None, media=None):
        self._ensure_gl_initialized()
        self.update(audio=audio, media=media)

        x, y, w, h = self.frame.abs_background()
        screen_w = self.frame.platform.W
        screen_h = self.frame.platform.H
        dpi_scale = getattr(self.engine.render_context, 'dpi_scale', 1.0)

        is_fullscreen = (x <= 0 and y <= 0 and w >= screen_w and h >= screen_h)
        # -----------------------------------------------------------------
        # 1. ALWAYS render Drop Shadow / Additive Glow first (if configured)
        # -----------------------------------------------------------------
        if self.style.shadow is not None and hasattr(self.engine, 'geometry_pass'):
            rect_coords = self.frame.abs_background()
            radius = 0
            if hasattr(self.frame, 'outline_frame') and self.frame.outline_frame:
                radius = getattr(self.frame.outline_frame.style, 'radius', 0) or 0

            from pyvisualiser.core.profile import ProfileManager
            resolved_shadow_color = ProfileManager.resolve_color(self.style.shadow.colour)

            raw_opacity = self.style.shadow.opacity
            resolved_opacity = int(raw_opacity * 255) if isinstance(raw_opacity, float) and raw_opacity <= 1.0 else int(raw_opacity)
            offset_x, offset_y = self.style.shadow.offset

            is_centered_glow = (offset_x == 0 and offset_y == 0 and max(resolved_shadow_color) > 50)

            if is_centered_glow:
                glow_expand = max(4.0, self.style.shadow.softness * 12.0)
                glow_coords = (
                    rect_coords[0] - glow_expand,
                    rect_coords[1] - glow_expand,
                    rect_coords[2] + glow_expand * 2.0,
                    rect_coords[3] + glow_expand * 2.0,
                )
                glow_rgba = [int(c * 0.7) for c in resolved_shadow_color] + [int(resolved_opacity * 0.5)]
                self.engine.geometry_pass.draw_rect(
                    glow_rgba,
                    glow_coords,
                    border_radius=radius + glow_expand * 0.5,
                    softness=self.style.shadow.softness,
                    additive=True,
                )
            else:
                shadow_coords = (
                    rect_coords[0] + offset_x,
                    rect_coords[1] + offset_y,
                    rect_coords[2],
                    rect_coords[3],
                )
                shadow_rgba = list(resolved_shadow_color) + [resolved_opacity]
                self.engine.geometry_pass.draw_rect(
                    shadow_rgba,
                    shadow_coords,
                    border_radius=radius,
                    softness=max(0.01, self.style.shadow.softness),
                )

        # -----------------------------------------------------------------
        # 2. Render Card Surface (Simple Solid Color vs. GPU Shader Pass)
        # -----------------------------------------------------------------
        if self.is_simple_card and not is_fullscreen and hasattr(self.engine, 'geometry_pass') and self.style.colour_opacity > 0:
            rect_coords = self.frame.abs_background()
            radius = 0
            if hasattr(self.frame, 'outline_frame') and self.frame.outline_frame:
                radius = getattr(self.frame.outline_frame.style, 'radius', 0) or 0

            from pyvisualiser.core.profile import ProfileManager
            bg_color = ProfileManager.resolve_color(self.style.colour)
            alpha = int(self.style.colour_opacity * 255)
            bg_rgba = list(bg_color[:3]) + [alpha]

            self.engine.geometry_pass.draw_rect(
                bg_rgba,
                rect_coords,
                border_radius=radius,
            )
            return

        # -----------------------------------------------------------------
        # 3. Procedural Shader Pass (Compositor pre-pass)
        # -----------------------------------------------------------------
        if hasattr(self.engine, 'compositor') and self.render_pass:
            if is_fullscreen:
                self.render_pass.viewport = None
            else:
                gl_y = screen_h - (y + h)
                phys_x = int(round(x * dpi_scale))
                phys_y = int(round(gl_y * dpi_scale))
                phys_w = max(1, int(round(w * dpi_scale)))
                phys_h = max(1, int(round(h * dpi_scale)))
                self.render_pass.viewport = (phys_x, phys_y, phys_w, phys_h)

            self.engine.compositor.add_pre_pass(self.render_pass)

    def close(self):
        if self.image and hasattr(self.image, 'close') and callable(self.image.close):
            self.image.close()
        if self.render_pass and hasattr(self.render_pass, 'close') and callable(self.render_pass.close):
            self.render_pass.close()
        self.initialized = False


class ParticleSystem:
    """Drifting particulate dust for atmospheric depth."""
    def __init__(self, frame, config):
        self.frame = frame
        self.count = config.get('count', 50)
        self.colour = config.get('colour', 'light')
        self.speed = config.get('speed', 1.0)
        self.size = config.get('size', 2)
        self.softness = config.get('softness', 0.5)
        self.react_to_music = config.get('react_to_music', True)
        self.particles = []

        for _ in range(self.count):
            self.particles.append(self._reset_particle(start_random=True))

    def _reset_particle(self, start_random=False):
        w, h = self.frame.abs_wh
        x = random.randint(0, max(1, int(w)))
        y = random.randint(0, max(1, int(h))) if start_random else 0
        vx = (random.random() - 0.5) * self.speed
        vy = (random.random() * self.speed) + 0.5
        life = random.randint(50, 200)
        return [x, y, vx, vy, life, life]

    def draw(self, audio: Optional[AudioSnapshot] = None):
        w, h = self.frame.abs_wh
        origin_x, origin_y = self.frame.abs_origin()
        
        col = ProfileManager.resolve_color(self.colour)

        speed_mult = 1.0
        if self.react_to_music and audio is not None:
            speed_mult = 1.0 + (audio.get_vu('mono') * 3.0)

        for p in self.particles:
            p[0] += p[2] * speed_mult
            p[1] += p[3] * speed_mult
            p[4] -= 1

            if p[1] > h or p[4] <= 0 or p[0] < 0 or p[0] > w:
                new_p = self._reset_particle()
                p[:] = new_p[:]

            alpha = int(255 * (p[4] / p[5]))
            draw_col = list(col[:3]) + [alpha]

            draw_x = origin_x + p[0]
            draw_y = origin_y + (h - p[1])
            rect = (draw_x, draw_y, self.size, self.size)
            self.frame.platform.renderer.draw_rect(draw_col, rect, softness=self.softness)