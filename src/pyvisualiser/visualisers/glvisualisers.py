"""
GLSL Visualiser Frames
GPU-accelerated procedural and audio-reactive hero visualizers.

v1.0 baloothebear4 Apr 2026   Original GLSL visualizer frames
v2.3 baloothebear4 Dec 2026   Dual-platform GLES 3.1 / GL 3.3 standardization
"""
import time
from typing import Optional
import numpy as np
import moderngl

from pyvisualiser.core.glwrapper import GLSLFrame
from pyvisualiser.core.frame_config import FrameConfig
from pyvisualiser.styles.styles import ShaderStyle
from pyvisualiser.core.profile import ProfileManager

SHADERS = [
    "balatro", "cloudflight", "discosun", "kalidoscope",
    "pinkball", "spiralclouds", "warping", "liquidorb", "supernova"
]
ANALYSIS_METADATA = ["beat", "bpm", "centroid", "kurtosis", "flux", "volume"]


class ShaderFrame(GLSLFrame):
    """
    General-purpose audio-reactive shader container.
    Binds standard uniforms (iTime, iResolution, audio metrics, theme colors).
    """
    def __init__(
        self,
        parent,
        shader: str | ShaderStyle = "liquidorb",
        config: Optional[FrameConfig] = None,
        visuals: Optional[ShaderStyle] = None,
        *,
        patch_config: Optional[FrameConfig] = None,
        patch_visuals: Optional[ShaderStyle] = None,
    ):
        if isinstance(shader, ShaderStyle):
            self.shader_style = shader
        elif visuals is not None:
            self.shader_style = visuals
        elif isinstance(shader, str):
            self.shader_style = ShaderStyle(shader_name=shader)
        else:
            self.shader_style = ShaderStyle()

        super().__init__(
            parent,
            shader=self.shader_style.shader_name,
            config=config,
            visuals=visuals,
            patch_config=patch_config,
            patch_visuals=patch_visuals
        )
        self.colour = self.shader_style.colour

    def update_uniforms(self):
        super().update_uniforms()
        if not self.prog:
            return

        prog = self.prog

        # 1. Volume / VU
        vu = 0.2
        if hasattr(self.platform, 'vu') and isinstance(self.platform.vu, dict):
            vu = self.platform.vu.get('mono', 0.2)
        elif hasattr(self.platform, 'audio_processor'):
            vu = getattr(self.platform.audio_processor, 'vu_mono', 0.2)

        reactivity = getattr(self.shader_style, 'audio_reactivity', 1.0)
        if 'u_vu' in prog:
            prog['u_vu'].value = float(vu) * reactivity

        # 2. Bass Frequency Energy
        bass = 0.0
        if hasattr(self.platform, 'bass'):
            bass = float(self.platform.bass) * 15.0 * reactivity
        elif hasattr(self.platform, 'audio_processor'):
            bass = float(getattr(self.platform.audio_processor, 'bass', 0.0)) * 15.0 * reactivity

        if 'u_bass' in prog:
            prog['u_bass'].value = float(bass)

        # 3. Audio Analysis Metadata
        analysis = getattr(self.platform, 'audioanalysis', None)
        if not analysis and hasattr(self.platform, 'audio_processor'):
            ap = self.platform.audio_processor
            if hasattr(ap, 'get_analysis'):
                analysis = ap.get_analysis()

        if analysis and isinstance(analysis, dict):
            for m in ANALYSIS_METADATA:
                key = f"u_{m}"
                if key in prog:
                    val = analysis.get(m, 0.0)
                    prog[key].value = int(val) if isinstance(val, bool) else float(val)

        # 4. Progress Ratio (fallback for combined progress screens)
        if 'u_progress' in prog:
            val = float(getattr(self.platform, 'elapsedpc', 0.0) or 0.0)
            if val <= 0.0 and getattr(self.platform, 'is_test_mode', False):
                val = 0.45
            prog['u_progress'].value = max(0.0, min(1.0, val))

        # 5. Resolved Theme Color
        if 'u_colour' in prog:
            col_token = self.shader_style.colour
            frame_colours = getattr(self, 'colours', None)
            if frame_colours and isinstance(frame_colours, dict) and col_token in frame_colours:
                raw = frame_colours[col_token]
                if isinstance(raw, (tuple, list)) and len(raw) >= 3:
                    prog['u_colour'].value = (raw[0] / 255.0, raw[1] / 255.0, raw[2] / 255.0)
                else:
                    prog['u_colour'].value = ProfileManager.resolve_color_float(col_token)
            else:
                prog['u_colour'].value = ProfileManager.resolve_color_float(col_token)


def perspective_matrix(fovy, aspect, near, far):
    """Creates a row-major perspective projection matrix."""
    f = 1.0 / np.tan(np.radians(fovy) / 2.0)
    return np.array([
        [f / aspect, 0.0, 0.0, 0.0],
        [0.0, f, 0.0, 0.0],
        [0.0, 0.0, (far + near) / (near - far), (2.0 * far * near) / (near - far)],
        [0.0, 0.0, -1.0, 0.0]
    ], dtype='f4')


def look_at_matrix(eye, target, up):
    """Creates a row-major look-at view matrix."""
    eye = np.array(eye, dtype='f4')
    target = np.array(target, dtype='f4')
    up = np.array(up, dtype='f4')

    z = eye - target
    z /= np.linalg.norm(z)
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)

    return np.array([
        [x[0], y[0], z[0], 0.0],
        [x[1], y[1], z[1], 0.0],
        [x[2], y[2], z[2], 0.0],
        [-np.dot(x, eye), -np.dot(y, eye), -np.dot(z, eye), 1.0]
    ], dtype='f4')


class Kalidoscope(GLSLFrame):
    """Symmetrical fractal kaleidoscope visualizer."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, "kalidoscope", **kwargs)

    def update_uniforms(self):
        super().update_uniforms()
        if not self.prog:
            return

        vu = 0.2
        if hasattr(self.platform, 'vu') and isinstance(self.platform.vu, dict):
            vu = self.platform.vu.get('mono', 0.2)
        if 'u_vu' in self.prog:
            self.prog['u_vu'].value = float(vu)

        bass = 0.0
        if hasattr(self.platform, 'bins') and isinstance(self.platform.bins, dict):
            bins = self.platform.bins.get('mono', [])
            if len(bins) > 20:
                bass = float(np.mean(bins[2:15]))
        if 'u_bass' in self.prog:
            self.prog['u_bass'].value = float(bass)


class SpectrumMesh(GLSLFrame):
    """3D animated wireframe spectrum terrain."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, "spectrum_mesh", **kwargs)
        self.render_mode = moderngl.LINES
        self.grid_res = (128, 64)
        self.spectrum_texture = None
        self.strength_multiplier = 1.0
        self.ibo = None

    def create_geometry(self):
        x = np.linspace(-1.0, 1.0, self.grid_res[0])
        z = np.linspace(-1.0, 1.0, self.grid_res[1])
        xv, zv = np.meshgrid(x, z)
        vertices = np.dstack([xv, zv]).astype('f4').ravel()

        indices = []
        for i in range(self.grid_res[1]):
            for j in range(self.grid_res[0]):
                idx = i * self.grid_res[0] + j
                if j < self.grid_res[0] - 1:
                    indices.extend([idx, idx + 1])
                if i < self.grid_res[1] - 1:
                    indices.extend([idx, idx + self.grid_res[0]])

        indices = np.array(indices, dtype='i4')
        self.vbo = self.ctx.buffer(vertices)
        self.ibo = self.ctx.buffer(indices)
        return self.ctx.vertex_array(self.prog, [(self.vbo, '2f', 'in_vert')], self.ibo)

    def init_gl(self):
        super().init_gl()
        if self.initialized and self.ctx:
            self.vao = self.create_geometry()

    def update_uniforms(self):
        super().update_uniforms()
        if not self.prog:
            return

        if hasattr(self.platform, 'bins') and isinstance(self.platform.bins, dict):
            bins = self.platform.bins.get('mono', [])
            if len(bins) > 1:
                x_orig = np.linspace(0.0, 1.0, len(bins))
                x_new = np.linspace(0.0, 1.0, self.grid_res[0])
                spectrum_data = np.interp(x_new, x_orig, bins).astype('f4')

                if self.spectrum_texture is None:
                    self.spectrum_texture = self.ctx.texture((self.grid_res[0], 1), 1, spectrum_data.tobytes(), dtype='f4')
                else:
                    self.spectrum_texture.write(spectrum_data.tobytes())

                self.spectrum_texture.use(location=0)
                if 'u_spectrum' in self.prog:
                    self.prog['u_spectrum'].value = 0

        proj = perspective_matrix(45.0, self.w / max(1.0, float(self.h)), 0.1, 100.0)
        t = time.time() - self.start_time
        eye_pos = (float(np.sin(t * 0.05) * 3.0), float(1.0 + np.sin(t * 0.1) * 0.2), float(np.cos(t * 0.05) * 3.0))
        view = look_at_matrix(eye=eye_pos, target=(0.0, -0.5, 0.0), up=(0.0, 1.0, 0.0))
        mvp = proj @ view

        if 'u_mvp' in self.prog:
            self.prog['u_mvp'].value = tuple(mvp.T.flatten())

        if 'u_strength' in self.prog:
            vu = 0.5
            if hasattr(self.platform, 'vu') and isinstance(self.platform.vu, dict):
                vu = self.platform.vu.get('mono', 0.5)
            base_strength = 0.05 + vu * 0.5
            self.prog['u_strength'].value = float(base_strength * self.strength_multiplier)