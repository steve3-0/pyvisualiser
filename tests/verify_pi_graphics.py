"""
Diagnostic tool to verify Raspberry Pi 5 display drivers, KMS/DRM access,
and ModernGL/OpenGL ES context binding.
"""
import os
import sys
import pygame

def diagnose():
    print("=== Pygame & SDL2 Environment Diagnostic ===")
    print(f"Python Version: {sys.version}")
    print(f"Pygame Version: {pygame.version.ver}")
    
    # Check active/default driver if initialized
    try:
        print(f"Current SDL Video Driver: {pygame.display.get_driver()}")
    except Exception:
        print("No SDL video driver initialized yet.")
    
    # Test binding drivers sequentially
    success = False
    for driver in ['kmsdrm', 'wayland', 'x11', 'dummy']:
        os.environ['SDL_VIDEODRIVER'] = driver
        try:
            pygame.display.quit()
            pygame.init()
            # Request OpenGL 3.1 / 3.3 Core attributes
            pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
            pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
            pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
            
            screen = pygame.display.set_mode((1280, 400), pygame.OPENGL | pygame.DOUBLEBUF)
            print(f"SUCCESS: Bound video driver '{driver}' successfully! Surface size: {screen.get_size()}")
            
            # Test ModernGL context creation
            import moderngl
            ctx = moderngl.create_context(require=310)
            print(f"SUCCESS: ModernGL Context created! Version: {ctx.version_code}")
            success = True
            break
        except Exception as e:
            print(f"FAILED: Driver '{driver}' threw error: {e}")

    if not success:
        print("\nERROR: Could not initialize any hardware-accelerated display driver.")
        print("Check if user is in 'video' / 'render' groups, or if vc4-kms-v3d is enabled.")
    else:
        print("\nGraphics environment is fully operational for pyvisualiser!")

if __name__ == "__main__":
    diagnose()



"""

PI Env fixes

sudo usermod -aG video,render,input $USER
sudo chmod 666 /dev/dri/card* 2>/dev/null || true
sudo chmod 666 /dev/render* 2>/dev/null || true

Could use the wayland envirinment and boot from that or use a version of pygame with the drivers included ie headless

sudo apt install -y libgbm-dev libdrm-dev libgles2-mesa-dev
pip uninstall -y pygame pygame-ce
pip install pygame-ce --no-binary pygame-ce

deactivate
rm -rf .venv
python -m venv .venv --system-site-packages
source .venv/bin/activate


pip install moderngl numpy scipy requests pyaudio aubio events roonapi
pip install -e .

pip install git+https://github.com/joshsc63/aubio-modernized.git@master


Complete Install commands:

# 1. Install the modern aubio fork directly from GitHub
pip install git+https://github.com/joshsc63/aubio-modernized.git@master

# 2. Install the rest of your dependencies
pip install pygame-ce moderngl numpy scipy requests pyaudio events roonapi

# 3. Install pyvisualiser in editable mode
pip install -e .


NOw the PI env needs to be setup

export SDL_KMSDRM_DEVICE_INDEX=1

# make sure the kms driver is built into pygame
sudo apt update
sudo apt install -y python3-pygame libsdl2-2.0-0 libgbm1 libdrm2 kmscube


kmscube -D /dev/dri/card0
#should show a spinning cube to prove the backend is correct
#now build the pygame-ce libs to use kms

# 1. Ensure build dependencies are installed
sudo apt install -y libsdl2-dev libportmidi-dev libgbm-dev libdrm-dev

# 2. Uninstall the generic PyPI wheel
pip uninstall -y pygame pygame-ce

# 3. Build pygame-ce against native system SDL2 (takes ~1-2 min on Pi 5)
pip install pygame-ce --no-binary pygame-ce


### now to verify that it works...
export SDL_VIDEODRIVER=kmsdrm
export SDL_KMSDRM_DEVICE_INDEX=0
export SDL_VIDEODEVICE=/dev/dri/card0
export SDL_NOMOUSE=1

python tests/verify_pi_graphics.py


sudo apt update && sudo apt install -y libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev
pip install --force-reinstall --no-binary pygame-ce pygame-ce

#Test for env
SDL_VIDEODRIVER=kmsdrm python3 -c "import pygame; pygame.display.init(); s = pygame.display.set_mode((1280, 400), pygame.OPENGL | pygame.DOUBLEBUF); print('Driver:', pygame.display.get_driver(), 'Size:', s.get_size())"

Build config is everything!  need to build against SDL 2.32.4
sudo apt install -y build-essential pkg-config
pip install --no-cache-dir --no-binary :all: --force-reinstall pygame-ce

#check build version:
python3 -c "import pygame.base, os; print(pygame.__file__)"


"""
