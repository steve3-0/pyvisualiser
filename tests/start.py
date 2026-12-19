"""

Exemplar start point for a pyvisualiser package

"""

from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.profiles.standard_profiles import *
from pyvisualiser.core.screenhandler import ScreenController
import platform

PI_PLATFORM = {"gfx": "pi_kms", "loopback": "loopin", "roon_zone": "pre3"}
MAC_PLATFORM = {"gfx": "gl", "loopback": "BlackHole 2ch", "roon_zone": "MacViz"}


def machine():
    uname = platform.uname()
    if uname.system == "Darwin":
        return MAC_PLATFORM
    elif uname.system == "Linux":
        if "rpi" in uname.release:
            return PI_PLATFORM
        else:
            return MAC_PLATFORM
    else:
        return MAC_PLATFORM



if __name__ == "__main__":


    ProfileManager.register(ArchetypesProfile(), set_active=True)    
    # ProfileManager.register(Test1Profile(), set_active=False,      screens=(H3,H4))
    ProfileManager.register(StudioMeterProfile(), set_active=False)

    # ProfileManager.register(EmbeddedHiFiProfile(), set_active=False)
    # ProfileManager.register(DesktopWidgetProfile(), set_active=False)
    # ProfileManager.register(HeadlessTestProfile(), set_active=False)

    
    visualiser = ScreenController(hw_platform=machine())

    try:
        visualiser.run()
    except KeyboardInterrupt:
        visualiser.stop()