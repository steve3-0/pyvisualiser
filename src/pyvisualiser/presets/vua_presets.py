"""
pyvisualiser - Analogue VU Meter Presets (`vua_presets.py`)
===========================================================
Predefined aesthetic specifications for analogue needle meters (VUDialMeter).
Strictly uses verified dataclass structures from pyvisualiser.styles.styles.
"""

from pyvisualiser.core.frame_config import FrameConfig

from ..styles.styles import (
    VUMeterStyle,
    VUNeedleStyle,
    VUMeterScale,
    PI
)
from ..styles.ballistics import MeterBallistics

class VUNeedlePresets:
    SHADOW_GLOW_TIP = VUNeedleStyle(
        width=2, 
        colour='foreground', 
        length=0.8, 
        radius_pc=0.7, 
        glow_intensity=0.2, 
        glow_colour='foreground', 
        tip_glow=True, 
        shadow=False)

    DEFAULT = VUNeedleStyle(
        width=4, colour='foreground', length=0.8, radius_pc=1.0, glow_intensity=0.0

    )
    FUNKY_NEEDLE = VUNeedleStyle(
            colour='foreground', width=2, length=0.8, radius_pc=1.0, 
            glow_intensity=0.5, glow_colour='dark', tip_glow=True, shadow=True
        )
    STANDARD_HIFI = VUNeedleStyle(colour='foreground', width=3, length=0.85, radius_pc=1.0, glow_intensity=0.0)

    LASER_NEEDLE = VUNeedleStyle(colour='alert', width=4, length=1.0, radius_pc=0.9, glow_intensity=0.2, glow_colour='alert', tip_glow=True)

    FLOATING_NEEDLE = VUNeedleStyle(colour='light', width=5, length=0.95, radius_pc=0.15)

class MeterBallisticsPresets:
    DEFAULT = MeterBallistics (
        decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
        peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
        smoothing_samples = 10,       # Moving average window size for needle inertia
        peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
        overshoot_damping = 0.85
    )


class VUAnalogPresets:
    """Curated presets for skeuomorphic analogue needle meters."""

    # ------- IMAGE Based Meters ------------
    # 1. Accuphase Champagne (Warm Gold Faceplate, Dark Brown Accents, Elegant Ballistics)
    ACCUPHASE_CHAMPAGNE_VU = VUMeterStyle(
        texture_path='gold-bgr.png',
        texture_opacity=1.0,
        endstops=(3 * PI / 4, 5 * PI / 4),
        pivot=-0.40,
        needle=VUNeedleStyle(
            colour='dark',
            width=3,
            length=0.78,
            radius_pc=0.7,
            shadow=True
        ),
        scale=VUMeterScale(
            scale_radius=0.88,
            font_height=0.05
        ),
        show_peak=True,
        smooth=12,
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
    )

    # 2. McIntosh Blue Glass (Legendary Blue Backlight, White Markings, Red Needle)
    MCINTOSH_BLUE_VU = VUMeterStyle(
        texture_path='blue-bgr.png',
        texture_opacity=1.0,
        endstops=(3 * PI / 4, 5 * PI / 4),
        pivot=-0.49,
        needle=VUNeedleStyle(
            colour='alert',  # Red needle tip
            width=3,
            length=0.75,
            radius_pc=0.7,
            glow_intensity=0.3,
            glow_colour='alert',
            tip_glow=True,
            shadow=True
        ),
        scale=VUMeterScale(
            scale_radius=0.85,
            font_height=0.05
        ),
        show_peak=True,
        smooth=10,
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
    )

    # Nagra Precision Studio (Sleek Industrial Instrument, High Accuracy Damping)
    NAGRA_PRECISION_VU = VUMeterStyle(
        texture_path='black-white-bgr.png',
        texture_opacity=1.0,
        endstops=(3 * PI / 4, 5 * PI / 4),
        pivot=-0.65,
        needle=VUNeedleStyle(
            colour='foreground',
            width=2,
            length=0.75,
            radius_pc=0.65,
            shadow=True
        ),
        scale=VUMeterScale(
            scale_radius=0.85,
            font_height=0.05
        ),
        show_peak=False,
        smooth=6, # Snappy, highly responsive professional tape machine needle
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
    )



    # --------------Dial Based VU Meters -------------------------- 
    # 3. BBC Broadcast PPM (Peak Programme Meter - Ballistic standard, 1-7 Scale layout)
    BBC_BROADCAST_PPM_VU = VUMeterStyle(
        endstops=(PI / 2, 3 * PI / 2), # 180-degree sweep layout characteristic of PPMs
        pivot=-0.45,
        needle=VUNeedleStyle(
            colour='foreground',
            width=4,
            length=0.82,
            radius_pc=0.9,
            shadow=True
        ),
        scale=VUMeterScale(
            marks={
                0.0: {'text': '1', 'width': 2, 'colour': 'mid'},
                0.14: {'text': '2', 'width': 2, 'colour': 'mid'},
                0.28: {'text': '3', 'width': 2, 'colour': 'mid'},
                0.42: {'text': '4', 'width': 2, 'colour': 'mid'},
                0.56: {'text': '5', 'width': 2, 'colour': 'light'},
                0.70: {'text': '6', 'width': 2, 'colour': 'light'},
                0.84: {'text': '7', 'width': 3, 'colour': 'alert'},
            },
            scale_radius=0.9,
            font_height=0.05
        ),
        show_peak=True,
        smooth=20, # Heavily damped British broadcast ballistics
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
        texture_path=None
    )


    # 5. Neve Mixing Console (Vintage Broadcast Green-Amber Metering Standard)
    NEVE_CONSOLE_VU = VUMeterStyle(
        pivot=-0.5,
        endstops=(3 * PI / 4, 5 * PI / 4),
        scale=VUMeterScale(
            marks=     {
            0.1: {'text': '-40', 'width': 2, 'colour': 'dark'},
            0.3: {'text': '-20', 'width': 2, 'colour': 'dark'},
            0.5: {'text': '-5',  'width': 2, 'colour': 'dark'},
            0.65: {'text': '-3', 'width': 2, 'colour': 'dark'},
            0.72: {'text': '+0', 'width': 3, 'colour': 'alert'},
            0.8: {'text': '+3',  'width': 4, 'colour': 'alert'},
            0.9: {'text': '+6',  'width': 4, 'colour': 'alert'}, },
            arcs=None, 
            annotate={'text': 'dB'}),
        needle=VUNeedleStyle(colour='foreground', width=3, length=0.8, radius_pc=1.0),
        show_peak=True,
        smooth=14,
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
        texture_path=None
    )

    PPM_VU = VUMeterStyle(

        endstops=(PI / 2, 3 * PI / 2),
        pivot=-0.4, 
        needle=VUNeedleStyle(width=4, colour='foreground', length=0.8, radius_pc=1.0),
        scale=VUMeterScale(
            marks={
                0.0: {'text': '0', 'width': 3, 'colour': 'mid'},
                0.14: {'text': '1', 'width': 3, 'colour': 'mid'},
                0.28: {'text': '2', 'width': 3, 'colour': 'mid'},
                0.42: {'text': '3', 'width': 3, 'colour': 'mid'},
                0.56: {'text': '4', 'width': 3, 'colour': 'light'},
                0.70: {'text': '5', 'width': 3, 'colour': 'light'},
                0.84: {'text': '6', 'width': 3, 'colour': 'alert'},
                1.0: {'text': '7', 'width': 3, 'colour': 'alert'}
            }, 
            arcs={ (0.8-(1-0.1)): {'width': 3 // 2, 'colour': 'mid'}}, 
            annotate={'Valign': 'middle', 'text': 'PPM', 'colour': 'mid'}, 
            tick_width=3, 
            tick_length=0.8, 
            tick_radius_pc=0.1, 
            scale_radius=0.9), 
        show_peak=True,
        ballistics=MeterBallistics(
            decay_rate = 0.150,         # Fractional decay per frame (0.01 to 0.99) - useful below 0.2
            peak_decay_rate = 0.005,    # Fall-off rate for floating peak markers
            smoothing_samples = 10,       # Moving average window size for needle inertia
            peak_hold_frames = 30,        # Frames to freeze peak before initiating decay
            overshoot_damping = 0.85
        ),
        texture_path=None
    )


    DIAL2 = VUMeterStyle(
        endstops=(PI / 2, 3 * PI / 2),
        pivot=-0.4, 
        needle=VUNeedleStyle(width=4, colour='foreground', length=0.8, radius_pc=1.0),
        scale=VUMeterScale(
            marks= {
                0.0: {'text': '0', 'width': 3, 'colour': 'mid'},
                0.14: {'text': '1', 'width': 3, 'colour': 'mid'},
                0.28: {'text': '2', 'width': 3, 'colour': 'mid'},
                0.42: {'text': '3', 'width': 3, 'colour': 'mid'},
                0.56: {'text': '4', 'width': 3, 'colour': 'light'},
                0.70: {'text': '5', 'width': 3, 'colour': 'light'},
                0.84: {'text': '6', 'width': 3, 'colour': 'alert'},
                1.0: {'text': '7', 'width': 3, 'colour': 'alert'}
            }, 
            arcs={0.8: {'width': 3 // 2, 'colour': 'mid'}}, 
            annotate={'Valign': 'middle', 'text': 'PPM', 'colour': 'mid'}, 
            tick_width=3, 
            tick_length=0.8, 
            tick_radius_pc=0.1, 
            scale_radius=0.9), 
        show_peak=True
        )


    DIAL3 = VUMeterStyle(
        pivot=0,
        endstops=(PI / 4, 7 * PI / 4),
        needle=VUNeedlePresets.LASER_NEEDLE,
        scale=VUMeterScale(
            marks={
                0.0: {'text': '0', 'width': 3, 'colour': 'mid'},
                0.14: {'text': '1', 'width': 3, 'colour': 'mid'},
                0.28: {'text': '2', 'width': 3, 'colour': 'mid'},
                0.42: {'text': '3', 'width': 3, 'colour': 'mid'},
                0.56: {'text': '4', 'width': 3, 'colour': 'light'},
                0.70: {'text': '5', 'width': 3, 'colour': 'light'},
                0.84: {'text': '6', 'width': 3, 'colour': 'alert'},
                1.0: {'text': '7', 'width': 3, 'colour': 'alert'}
                }, 
            arcs={0.7: {'width': 3 // 2, 'colour': 'mid'}}, 
            annotate={'Valign': 'bottom', 'text': 'Peak RMS', 'colour': 'mid'}, 
            tick_width=3),
        show_peak = False,
        ballistics=MeterBallisticsPresets.DEFAULT,
        texture_path= None        
        )

    DIAL4 = VUMeterStyle(
        pivot=-0.7,
        endstops=(3 * PI / 4, 5 * PI / 4),
        pivotcovercolour='dark',
        pivotcoverpc=0.28,
        needle=VUNeedlePresets.SHADOW_GLOW_TIP,
        scale=VUMeterScale(marks={
            0.0: {'text': '-20', 'width': 3, 'colour': 'foreground'},
            # 0.1: {'text': '-15', 'width': 3, 'colour': 'foreground'},
            0.2: {'text': '-10', 'width': 3, 'colour': 'foreground'},
            0.3: {'text': '-7', 'width': 3, 'colour': 'foreground'},
            0.4: {'text': '-5', 'width': 3, 'colour': 'foreground'},
            0.5: {'text': '-3', 'width': 3, 'colour': 'foreground'},
            0.6: {'text': '-1', 'width': 3, 'colour': 'foreground'},
            0.7: {'text': '0', 'width': 3 * 2, 'colour': 'alert'},
            0.8: {'text': '+1', 'width': 3 * 2, 'colour': 'alert'},
            0.9: {'text': '+2', 'width': 3 * 2, 'colour': 'alert'},
            1.0: {'text': '+3', 'width': 3 * 2, 'colour': 'alert'}
            }, 
            arcs={0.85 * (1 - 0.1): {'width': 3 - 1, 'colour': 'mid'}}, 
            annotate={'Valign': 'middle', 'text': 'dB', 'colour': 'mid'}, 
            tick_width=3, 
            tick_radius_pc=0.1,
            tick_length = 0.85,
            tick_colour = 'mid',
            scale_radius = 0.9,
            font_height = 0.06,
        ),
        show_peak = False,
        ballistics=MeterBallisticsPresets.DEFAULT,
        texture_path= None
        )




    # Aliases mapping directly to short names for convenience
    DEFAULT = NEVE_CONSOLE_VU
    ACCUPHASE = ACCUPHASE_CHAMPAGNE_VU
    MCINTOSH = MCINTOSH_BLUE_VU
    BBC_PPM = BBC_BROADCAST_PPM_VU
    NAGRA = NAGRA_PRECISION_VU
    NEVE = NEVE_CONSOLE_VU


seen: set[int] = set()
VUAPresetList: list[VUMeterStyle] = []

for obj in vars(VUAnalogPresets).values():
    if isinstance(obj, VUMeterStyle) and id(obj) not in seen:
        seen.add(id(obj))
        VUAPresetList.append(obj)