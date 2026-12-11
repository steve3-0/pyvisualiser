#!/usr/bin/env python3
"""
Modules Test Script
Tests instantiation and layout of modules to be used with multiple profiles

Part of pyvisualiser v2.1.0 (Refactored to pristine dataclass API)
"""


from typing import Optional, Union, Tuple, Dict, Any

# from pyvisualiser.styles.modules import NeonGlow
from pyvisualiser.styles.styles import *

from pyvisualiser.visualisers.vumeters import VUBar, VUDialMeter
from pyvisualiser.core.frame_config import Centred, FullScale, PI, FrameConfig
from pyvisualiser.core.framecore import Frame   

from pyvisualiser.modules import spectrum_modules, vua_modules, vud_modules, oscillogramme_modules, metadata_modules

from pyvisualiser.modules.vua_modules import VUImageFrame

from pyvisualiser.visualisers.vumeters import *
from pyvisualiser.visualisers.metadata import *
from pyvisualiser.visualisers.spectrum import *
from pyvisualiser.visualisers.oscillogramme import *
from pyvisualiser.visualisers.playprogress import *
from pyvisualiser.core.backgrounds import *
from pyvisualiser.core.components import *


import inspect
from types import ModuleType
from pyvisualiser.core.framecore import Frame

def get_module_classes(module: ModuleType) -> list[type[Frame]]:
    """Discovers all Frame module classes defined in a given module file."""
    return [
        cls for _, cls in inspect.getmembers(module, inspect.isclass)
        if issubclass(cls, Frame)
        and cls is not Frame
        and cls.__module__ == module.__name__
    ]

spectrum_classes = get_module_classes(spectrum_modules)
vua_classes       = get_module_classes(vua_modules)
meta_classes     = get_module_classes(metadata_modules)
vud_classes       = get_module_classes(vud_modules)
osc_classes       = get_module_classes(oscillogramme_modules)

class ModuleTestText(Frame):
    """Test screen for validating modules."""
    @property
    def title(self): return 'Generic Module Test Harness'
    @property
    def type(self): return 'Test'

    def __init__(self, parent, config: Optional[FrameConfig] = None, modulecls=None, **kwargs):
        cfg=FrameConfig(outline=OutlineStyle(width=2))
        super().__init__(parent, config=cfg)

        rows =self.add_rows(ratios=(4,1))
        rows +=modulecls(rows, **kwargs)

        first_key, first_val = next(iter(kwargs.items()), (None, None))
        text = first_val if modulecls is VUImageFrame else modulecls.__name__
        text = text if text is not None else modulecls.__name__
        rows +=TextFrame(rows, text=text)





class ModuleTestFrame(Frame):
    """Test screen for validating modules."""
    @property
    def title(self): return 'Generic Module Test Harness'
    @property
    def type(self): return 'Test'

    STYLE_TYPE = None
    DEFAULT = None

    def __init__(self, parent, config: Optional[FrameConfig] = None, modules=None, **kwargs):
        cfg=FrameConfig(background=BackgroundStyle(colour='background')) #texture_path='particles.jpg', texture_style=ImageStyle(opacity=0.1)))
        super().__init__(parent, config=cfg)


        num_modules = len(modules)
        
        rows = self.add_rows(padpc=0.05, config=FrameConfig(padding=2))
        
        colsr1 = rows.add_cols(padpc=0.05, config=FrameConfig(padding=2))
        colsr2 = rows.add_cols(padpc=0.05, config=FrameConfig(padding=2))

        _counter = 0
        for module in modules:
            # print(f"Added modules{module.__name__ }")
            if _counter < num_modules // 2:
                colsr1 += ModuleTestText(colsr1, modulecls=module, visuals=self.style)


            else:
                colsr2 += ModuleTestText(colsr2, modulecls=module, visuals=self.style)
            _counter += 1



class VUDModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         modules=vud_classes
                         )

class VUDialModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        dial_classes = [cls for cls in vua_classes if "Dial" in cls.__name__]
        super().__init__(platform, 
                         config=None, 
                         modules=dial_classes
                         )

class VUImage1ModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        image_classes = [cls for cls in vua_classes if "Dial" not in cls.__name__]
        print(image_classes)
        super().__init__(platform, 
                         config=None, 
                         modules=image_classes
                         )

class VUImage2ModuleTestScreen(Frame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        image_refs = list(VUImageFrame.METERS_THEME)

        super().__init__(platform)

        num_modules = len(image_refs)
        rows = self.add_rows(padpc=0.1, config=FrameConfig(padding=2))
        
        colsr1 = rows.add_cols(padpc=0.1, config=FrameConfig(padding=2))
        colsr2 = rows.add_cols(padpc=0.1, config=FrameConfig(padding=2))

        _counter = 0
        for ref in image_refs:
            # print(f"Added modules{module.__name__ }")
            if _counter < num_modules // 2:
                # colsr1 += VUImageFrame(colsr1, meter_ref=ref)
                colsr1 += ModuleTestText(colsr1, modulecls=VUImageFrame, meter_ref=ref)

            else:
                # colsr2 += VUImageFrame(colsr1, meter_ref=ref)
                colsr2 += ModuleTestText(colsr2, modulecls=VUImageFrame, meter_ref=ref)
            _counter += 1
                   

class SpectrumModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         modules=spectrum_classes
                         )



class MetaModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         modules=meta_classes
                         )

class OscModuleTestScreen(ModuleTestFrame):
    def __init__(self, platform, config: Optional[FrameConfig] = None):
        super().__init__(platform, 
                         config=None, 
                         modules=osc_classes
                         )


""" Ready for when more modules are built """

# class TextModuleTestScreen(ModuleTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=TextModuleList, 
#                          visualisercls=TextFrame
#                          )


# class BackgroundT(Frame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None, visuals=None):
#         Frame.__init__(self, platform, config=FrameConfig(theme='zomp'))
#         # cols = ColFramer(self, config=FrameConfig(        background = BackgroundStyle(colour='background')))
#         # cols += MetaImages(cols, key='artist', config=FrameConfig(outline=None))
#         self += TextFrame(self,"background", visuals=None, config=FrameConfig(background=visuals))
# class BackgroundModuleTestScreen(ModuleTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=BackgroundModuleList, 
#                          visualisercls=BackgroundT)

# class OutlineT(Frame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None, visuals=None):
#         Frame.__init__(self, platform, config=FrameConfig(theme='zomp'))
#         # cols = ColFramer(self, config=FrameConfig(        background = BackgroundStyle(colour='background')))
#         # cols += MetaImages(cols, key='artist', config=FrameConfig(outline=None))
#         self += TextFrame(self,"outline", visuals=None, config=FrameConfig(outline=visuals))
# class OutlineModuleTestScreen(ModuleTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=OutlineModuleList, 
#                          visualisercls=OutlineT)

# class ShaderModuleTestScreen(ModuleTestFrame):                        
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=ShaderModuleList, 
#                          visualisercls=ShaderFrame
#         )

# class ImageModuleTestScreen(ModuleTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=ImageModuleList, 
#                          visualisercls=MetaImages)


# class BarModuleTestScreen(ModuleTestFrame):
#     def __init__(self, platform, config: Optional[FrameConfig] = None):
#         super().__init__(platform, 
#                          config=None, 
#                          modules=BarModuleList, 
#                          visualisercls=VUBar)