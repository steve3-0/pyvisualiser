"""
GLSL Wrapper Class for PyVisualiser
Allows running fragment shaders within a Frame context.

v1.0 baloothebear4 Mar 2026   Original ModernGL shader wrapper
v2.3 baloothebear4 Dec 2026   Standardized shader compilation & Scissor isolation
"""
import os
import time
import moderngl
import numpy as np

from pyvisualiser.core.framecore import Frame, get_asset_path
from pyvisualiser.core.render import RenderPass


class GLSLRenderPass(RenderPass):
    """
    Standardised GLSL Render Pass for Visualiser Frames.
    Manages frame-local viewports, scissor isolation, and standard uniform bindings.
    """
    def __init__(self, context, frame):
        super().__init__(context)
        self.frame = frame
        self.viewport = None
        self.start_time = time.time()

    def render(self, target=None, **kwargs):
        if not self.frame.initialized or not self.frame.prog:
            return

        if target:
            target.use()

        original_viewport = self.ctx.viewport
        original_scissor = self.ctx.scissor

        try:
            # 1. Viewport & Scissor Isolation
            if self.viewport:
                self.ctx.viewport = self.viewport
                self.ctx.scissor = self.viewport
            else:
                self.ctx.scissor = None

            prog = self.frame.prog

            # 2. Timing & Resolution Uniforms
            if 'iTime' in prog:
                prog['iTime'].value = float(time.time() - self.start_time)

            if 'iResolution' in prog:
                if self.viewport:
                    prog['iResolution'].value = (float(self.viewport[2]), float(self.viewport[3]))
                else:
                    prog['iResolution'].value = (float(self.frame.platform.W), float(self.frame.platform.H))

            # 3. Audio Reactor Uniforms
            platform = self.frame.platform
            ap = getattr(platform, 'audio_processor', None)
            if ap:
                if 'u_vu' in prog:
                    prog['u_vu'].value = float(getattr(ap, 'vu_mono', 0.5))
                if 'u_bass' in prog:
                    prog['u_bass'].value = float(getattr(ap, 'bass', 0.0))
                if 'u_treble' in prog:
                    prog['u_treble'].value = float(getattr(ap, 'treble', 0.0))

                analysis = ap.get_analysis() if hasattr(ap, 'get_analysis') else {}
                for key, val in analysis.items():
                    u_key = f"u_{key}"
                    if u_key in prog:
                        prog[u_key].value = float(val) if not isinstance(val, bool) else int(val)

            # 4. Box Model & Coordinate Mapping
            if 'u_frame_offset' in prog and self.viewport:
                prog['u_frame_offset'].value = (float(self.viewport[0]), float(self.viewport[1]))
            if 'u_frame_size' in prog and self.viewport:
                prog['u_frame_size'].value = (float(self.viewport[2]), float(self.viewport[3]))
            if 'u_screen_size' in prog:
                prog['u_screen_size'].value = (float(self.frame.platform.W), float(self.frame.platform.H))

            # Allow subclasses to push component-specific uniforms
            self.frame.update_uniforms()

            # 5. Emissive Blended Draw
            self.ctx.enable(moderngl.BLEND)
            self.ctx.blend_func_separate = (
                moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA,
                moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
            )
            self.frame.vao.render(self.frame.render_mode)

        finally:
            # Guarantee viewport and scissor restoration
            self.ctx.viewport = original_viewport
            self.ctx.scissor = original_scissor


class GLSLFrame(Frame):
    """
    Standardized GLSL Visualiser Frame supporting standalone asset shaders
    and legacy effect-wrapped functions without runtime regex string mutation.
    """
    def __init__(self, parent, shader, colour=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.shader_name = shader
        self.ctx = None
        self.prog = None
        self.vao = None
        self.vbo = None
        self.render_pass = None
        self.initialized = False
        self.render_mode = moderngl.TRIANGLE_STRIP

    def init_gl(self):
        if self.initialized:
            return

        # 1. Acquire Context safely
        gfx = getattr(self.platform, 'gfx_driver', None)
        render_context = getattr(gfx, 'render_context', None) if gfx else None

        if render_context:
            self.ctx = render_context.ctx
            self.render_pass = GLSLRenderPass(render_context, self)
        else:
            try:
                self.ctx = moderngl.get_context()
            except Exception as e:
                print(f"GLSLFrame> Error acquiring ModernGL context: {e}")
                return

        if not self.ctx:
            return

        # 2. Shader Source Loading
        path = None
        for ext in ['.frag', '.frag.glsl', '.glsl']:
            try:
                p = get_asset_path('shaders', f"{self.shader_name}{ext}")
                if os.path.exists(p):
                    path = p
                    break
            except Exception:
                pass

        if not path:
            print(f"GLSLFrame> Warning: Shader '{self.shader_name}' not found in assets/shaders/")
            return

        try:
            with open(path, 'r') as f:
                raw_src = f.read()

            # 3. Clean Construction (No Regex Mutations)
            # If the shader already defines void main(), compile it as a standalone fragment shader.
            # If it defines an older effect(...) function, supply the standard wrapper.
            if 'void main(' in raw_src:
                frag_src = raw_src
            elif 'vec4 effect(' in raw_src:
                frag_src = f"""
                in vec2 v_uv;
                out vec4 f_colour;

                uniform float iTime;
                uniform vec2 iResolution;
                uniform float u_vu;
                uniform float u_bass;
                uniform float u_treble;
                uniform vec2 u_frame_offset;
                uniform vec2 u_frame_size;
                uniform vec2 u_screen_size;

                {raw_src}

                void main() {{
                    vec2 screen_coords = u_frame_offset + v_uv * u_frame_size;
                    vec4 col = effect(u_screen_size, screen_coords);
                    float brightness = max(col.r, max(col.g, col.b));
                    col.a = min(col.a, clamp(brightness * 1.5, 0.0, 1.0));
                    f_colour = col;
                }}
                """
            else:
                frag_src = f"""
                in vec2 v_uv;
                out vec4 f_colour;
                uniform float iTime;
                uniform vec2 iResolution;

                void main() {{
                    {raw_src}
                }}
                """

            vert_src = """
                in vec2 in_vert;
                out vec2 v_uv;
                void main() {
                    gl_Position = vec4(in_vert, 0.0, 1.0);
                    v_uv = in_vert * 0.5 + 0.5;
                }
            """

            # 4. Compilation via Centralized Virtual Preamble
            if render_context:
                self.prog = render_context.compile_program(vert_src, frag_src)
            else:
                self.prog = self.ctx.program(vertex_shader=vert_src, fragment_shader=frag_src)

            # Full-screen clip quad: (-1,-1) to (1,1)
            vertices = np.array([-1.0, -1.0,  1.0, -1.0,  -1.0, 1.0,  1.0, 1.0], dtype='f4')
            self.vbo = self.ctx.buffer(vertices)
            self.vao = self.ctx.simple_vertex_array(self.prog, self.vbo, 'in_vert')
            self.initialized = True

        except Exception as e:
            print(f"GLSLFrame> Compilation error on '{self.shader_name}': {e}")

    def update_uniforms(self):
        """Hook for subclasses to push custom uniforms."""
        pass

    def update_screen(self, audio=None, media=None):
        """Standard pyvisualiser draw hook."""
        if not self.initialized:
            self.init_gl()
            if not self.initialized:
                super().update_screen(audio=audio, media=media)
                return False

        gfx = getattr(self.platform, 'gfx_driver', None)
        if self.render_pass and gfx and hasattr(gfx, 'compositor'):
            x, y, w, h = self.abs_rect()
            dpi_scale = getattr(gfx.render_context, 'dpi_scale', 1.0)
            screen_h = self.platform.H

            # Convert top-left UI logical coords to OpenGL bottom-left physical viewport
            vx = int(round(x * dpi_scale))
            vy = int(round((screen_h - (y + h)) * dpi_scale))
            vw = max(1, int(round(w * dpi_scale)))
            vh = max(1, int(round(h * dpi_scale)))

            self.render_pass.viewport = (vx, vy, vw, vh)

            # Register as pre-pass so it renders into the emissive stage behind UI
            gfx.compositor.add_pre_pass(self.render_pass)

            # Traverse child components so nested elements draw over the shader canvas
            super().update_screen(audio=audio, media=media)
            return True

        return False

    def close(self):
        """Releases GPU buffers cleanly."""
        try:
            if self.vao:
                self.vao.release()
            if self.vbo:
                self.vbo.release()
            if self.prog:
                self.prog.release()
        except Exception:
            pass
        self.vao = self.vbo = self.prog = None
        self.initialized = False