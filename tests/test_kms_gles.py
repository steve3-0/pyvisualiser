
import os
import ctypes

# Set these before importing pygame / initialising SDL.
os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ["SDL_KMSDRM_DEVICE_INDEX"] = "0"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

print("pygame:", pygame.version.ver)
print("SDL:", pygame.get_sdl_version())

try:
    pygame.display.init()
    print("SDL video driver:", pygame.display.get_driver())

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

    print("Creating KMSDRM GLES 3.1 window...")
    screen = pygame.display.set_mode(
        (1280, 400),
        pygame.OPENGL | pygame.DOUBLEBUF,
        vsync=1,
    )

    # Query the actual GLES context, not just the requested version.
    gles = ctypes.CDLL("libGLESv2.so.2")
    gles.glGetString.restype = ctypes.c_char_p

    for label, enum in (
        ("GL_VERSION", 0x1F02),
        ("GL_RENDERER", 0x1F01),
        ("GL_VENDOR", 0x1F00),
        ("GL_SHADING_LANGUAGE_VERSION", 0x8B8C),
    ):
        value = gles.glGetString(enum)
        print(f"{label}: {value.decode() if value else 'unavailable'}")

    print("GLES context created successfully.")
    pygame.time.wait(3000)

except Exception as exc:
    print("FAILED:", repr(exc))
    raise

finally:
    pygame.quit()
