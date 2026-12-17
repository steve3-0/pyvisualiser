"""Hardware smoke test for GraphicsDriverPi's GLES presentation bridge.

Run on the Pi from the repository root:
    PYTHONPATH=src python tests/pi/test_graphics_driver_pi.py

This intentionally tests the driver directly, without starting audio, Roon,
or the full screen controller.
"""
import os

# Configure SDL before importing pygame (displaydriver imports pygame).
os.environ["SDL_VIDEODRIVER"] = "kmsdrm"
os.environ.setdefault("SDL_KMSDRM_DEVICE_INDEX", "0")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from pyvisualiser.core.displaydriver import GraphicsDriverPi


def main():
    driver = None
    try:
        driver = GraphicsDriverPi(events=None)
        screen = driver.screen
        renderer = driver.renderer
        font = pygame.font.SysFont(None, 42)

        running = True
        frame = 0
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

            screen.fill((7, 11, 22))
            renderer.draw_rect((30, 110, 180), (40, 40, 360, 120), border_radius=18)
            renderer.draw_rect((230, 150, 45), (440, 40, 160, 120))
            renderer.draw_line((240, 240, 250), (40, 210), (900, 210), 3)
            renderer.blit(font.render("pyvisualiser Pi GLES driver", True, (245, 245, 250)), (40, 260))
            renderer.blit(font.render(f"Frame {frame}", True, (130, 190, 220)), (900, 260))

            driver.draw_end()
            driver.clock.tick(driver.FPS)
            frame += 1

        print("GraphicsDriverPi smoke test completed.")
        print("Pygame fallback features encountered:", sorted(renderer.unsupported_features))
    finally:
        if driver is not None:
            driver.close()
        pygame.quit()


if __name__ == "__main__":
    main()
