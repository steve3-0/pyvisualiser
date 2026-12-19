"""
pyvisualiser.screens
Curated archetype, hero, and visualizer screens.
"""

# 1. Export ScreenSaver
try:
    from .screensaver import ScreenSaver
except ImportError:
    ScreenSaver = None

# 2. Export Archetype screens
try:
    from .archetypes import (
        Arch1, Arch2, Arch3, Arch4, Arch5, Arch6,
        BasicScreen1, BasicScreen2, BasicScreen3, BasicScreen4,
        BasicScreen5, BasicScreen6
    )
    ARCHETYPE_SCREENS = [Arch1, Arch2, Arch3, Arch4, Arch5, Arch6]
except ImportError:
    try:
        from .test_archetypes import (
            Arch1, Arch2, Arch3, Arch4, Arch5, Arch6,
            BasicScreen1, BasicScreen2, BasicScreen3, BasicScreen4,
            BasicScreen5, BasicScreen6
        )
        ARCHETYPE_SCREENS = [Arch1, Arch2, Arch3, Arch4, Arch5, Arch6]
    except ImportError:
        ARCHETYPE_SCREENS = []

# 3. Export Hero screens if present
try:
    from .hero import *
except ImportError:
    try:
        from .test_hero import *
    except ImportError:
        pass

__all__ = [
    'ScreenSaver',
    'Arch1', 'Arch2', 'Arch3', 'Arch4', 'Arch5', 'Arch6',
    'ARCHETYPE_SCREENS',
]