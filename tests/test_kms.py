
import os
import ctypes

# Configure SDL before importing pygame.
os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_KMSDRM_DEVICE_INDEX"] = "0"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from OpenGL import GLES3

pygame.init()

try:
    pygame.display.gl_set_attribute(
        pygame.GL_CONTEXT_PROFILE_MASK,
        pygame.GL_CONTEXT_PROFILE_ES,
    )
    pygame.display.gl_set_attribute(
        pygame.GL_CONTEXT_MAJOR_VERSION, 3
    )
    pygame.display.gl_set_attribute(
        pygame.GL_CONTEXT_MINOR_VERSION, 1
    )
    pygame.display.gl_set_attribute(
        pygame.GL_DOUBLEBUFFER, 1
    )

    screen = pygame.display.set_mode(
        (1280, 400),
        pygame.OPENGL | pygame.DOUBLEBUF,
        vsync=1,
    )

    print("Driver:", pygame.display.get_driver())
    print("OpenGL:", GLES3.glGetString(GLES3.GL_VERSION))
    print("Renderer:", GLES3.glGetString(GLES3.GL_RENDERER))

    # Vertex shader: three vertices with RGB colours.
    vertex_shader = """
    #version 310 es
    precision highp float;

    layout(location = 0) in vec2 position;
    layout(location = 1) in vec3 colour;

    out vec3 vertex_colour;

    void main()
    {
        // Rotate 90 degrees anticlockwise.
        // Rotate 90 degrees clockwise
        vec2 rotated = vec2(position.y, -position.x);
        gl_Position = vec4(rotated, 0.0, 1.0);
        vertex_colour = colour;
    }
    """

    fragment_shader = """
    #version 310 es
    precision highp float;

    in vec3 vertex_colour;
    out vec4 fragment_colour;

    void main()
    {
        fragment_colour = vec4(vertex_colour, 1.0);
    }
    """

    def compile_shader(source, shader_type):
        shader = GLES3.glCreateShader(shader_type)
        GLES3.glShaderSource(shader, source)
        GLES3.glCompileShader(shader)

        if not GLES3.glGetShaderiv(shader, GLES3.GL_COMPILE_STATUS):
            log = GLES3.glGetShaderInfoLog(shader)
            raise RuntimeError(f"Shader compilation failed: {log}")

        return shader

    vs = compile_shader(vertex_shader, GLES3.GL_VERTEX_SHADER)
    fs = compile_shader(fragment_shader, GLES3.GL_FRAGMENT_SHADER)

    program = GLES3.glCreateProgram()
    GLES3.glAttachShader(program, vs)
    GLES3.glAttachShader(program, fs)
    GLES3.glLinkProgram(program)

    if not GLES3.glGetProgramiv(program, GLES3.GL_LINK_STATUS):
        raise RuntimeError(GLES3.glGetProgramInfoLog(program))

    # Interleaved position (x,y) and colour (r,g,b).
    vertices = (
        ctypes.c_float * 15)(
        -0.8, -0.7, 1.0, 0.0, 0.0,
         0.8, -0.7, 0.0, 1.0, 0.0,
         0.0,  0.8, 0.0, 0.3, 1.0,
    )

    vao = GLES3.glGenVertexArrays(1)
    vbo = GLES3.glGenBuffers(1)

    GLES3.glBindVertexArray(vao)
    GLES3.glBindBuffer(GLES3.GL_ARRAY_BUFFER, vbo)

    GLES3.glBufferData(
        GLES3.GL_ARRAY_BUFFER,
        ctypes.sizeof(vertices),
        vertices,
        GLES3.GL_STATIC_DRAW,
    )

    stride = 5 * ctypes.sizeof(ctypes.c_float)

    GLES3.glEnableVertexAttribArray(0)
    GLES3.glVertexAttribPointer(
        0, 2, GLES3.GL_FLOAT, False, stride, ctypes.c_void_p(0)
    )

    GLES3.glEnableVertexAttribArray(1)
    GLES3.glVertexAttribPointer(
        1, 3, GLES3.GL_FLOAT, False, stride,
        ctypes.c_void_p(2 * ctypes.sizeof(ctypes.c_float))
    )



    # GLES3.glViewport(0, 0, 1280, 400)
    width, height = pygame.display.get_window_size()
    GLES3.glViewport(0, 0, width, height)
    print("Drawable size:", width, height)
    GLES3.glUseProgram(program)


    print("Rendering triangle. Press Ctrl+C to exit.")

    while True:
        GLES3.glClearColor(0.025, 0.035, 0.08, 1.0)
        GLES3.glClear(GLES3.GL_COLOR_BUFFER_BIT)

        GLES3.glDrawArrays(GLES3.GL_TRIANGLES, 0, 3)

        pygame.display.flip()

        # Keep SDL events flowing.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise KeyboardInterrupt

except KeyboardInterrupt:
    print("Exiting.")

finally:
    pygame.quit()
