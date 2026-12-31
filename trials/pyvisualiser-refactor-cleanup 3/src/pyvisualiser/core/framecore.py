#!/usr/bin/env python
"""
 Base classes for generic Frame management
    - Geometry:  manages the coordinate system used for enclosing rectangles
    - Frame: hierarchical frames, managed for overlap and alignment

 v1.0 Baloothebear4 May 2022
 v2.0 baloothebear4 Dec 2023 - generalised and refactored as part of pyvisualiser

"""

""" a data type for coordinates - converts lists to dicts and back
    - initialise from a 4 point list
    - read as 4 point list
    - write to the coordinates via setters to check legimacy

"""


import time
import numpy as np
from typing import Optional, Union, Tuple, Dict, Any

from   pathlib import Path
import os

from pyvisualiser.styles.colour_palette import COLOUR_THEMES, purple, ThemeRegistry
from pyvisualiser.presets.background_presets import BackgroundPresets
from pyvisualiser.styles.styles import BackgroundStyle
from pyvisualiser.core.profile import ProfileManager
from pyvisualiser.core.frame_config import FrameConfig, Centred, FullScale, PI, NOPROFILE
from dataclasses import fields, replace, is_dataclass

import logging
logger = logging.getLogger(__name__)

def merge_dataclass(base: Any, patch: Any) -> Any:
    """Recursively and non-destructively merges non-None fields from patch over base."""
    if base is None:
        return patch
    if patch is None or not is_dataclass(patch):
        return base

    # If types differ but both are dataclasses, try to merge matching fields if possible, 
    # or fallback to patch. But here they match (SpectrumStyle -> SpectrumStyle).
    if type(base) is not type(patch):
        return patch

    overrides = {}
    for f in fields(patch):
        patch_val = getattr(patch, f.name)
        base_val = getattr(base, f.name)

        if patch_val is not None:
            if is_dataclass(patch_val) and is_dataclass(base_val):
                # Deep recursive merge for nested style objects (like bar_style inside SpectrumStyle)
                overrides[f.name] = merge_dataclass(base_val, patch_val)
            else:
                overrides[f.name] = patch_val
        else:
            overrides[f.name] = base_val

    # return replace(base, **overrides)
    result = replace(base, **overrides)
    # print(f"[MERGE DEBUG] base type: {type(base).__name__} | patch type: {type(patch).__name__}")
    # print(f"[MERGE DEBUG] merged result bar_style: {getattr(result, 'bar_style', 'N/A')}")
    return result

"""
Geometry is a fundemental class that manages the coordinate system of a frame, and provides methods to convert between relative and absolute coordinates, as well as alignment and scaling.

┌────────────────────────────────────────────────────────────────────────┐
│ CELL / BOUNDS (Allocated by ColFramer / RowFramer / Parent)            │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ ◄────────────────────── MARGIN ──────────────────────────────► │   │
│   │   ┌────────────────────────────────────────────────────────┐   │   │
│   │   │ OUTLINE / BEZEL / GLOW (abs_outline)                   │   │   │
│   │   │   ┌────────────────────────────────────────────────┐   │   │   │
│   │   │   │ ◄────────────── PADDING ─────────────────────► │   │   │   │
│   │   │   │   ┌────────────────────────────────────────┐   │   │   │   │
│   │   │   │   │ CONTENT (Image / Needle / FFT / Bars)  │   │   │   │   │
│   │   │   │   │ (abs_rect / canvas_coords)             │   │   │   │   │
│   │   │   │   └────────────────────────────────────────┘   │   │   │   │
│   │   │   └────────────────────────────────────────────────┘   │   │   │
│   │   └────────────────────────────────────────────────────────┘   │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘

"""

class Geometry():
    def __init__(self, bounds=None, screen_wh=None, scalers=(1.0,1.0), align=Centred, 
                 square=False, outline_w=0, padding=0, margin=0, lock_aspect: Union[float, bool, None] = None):
        """
            bounds is list of the bottom left and upper right corners eg (0,0,64,32)
            screen_wh is the size of the actual display screen - needed for absolute coordinates
            scalers is a tuple (w%, h%) where % is of the bounds eg (0,0,64,32) is half the width, full height
            align is a tuple (horizontal, vertical) - where horz is one of 'left', 'right', 'centre', vertical 'top', 'middle', 'bottom'
            square is to force the shape to have w=h
            outline_w is pixels to reduce the size of the frame to allow for an outline border
            padding is pixels to the frame size to allow a blank space round the frame
        """
        self._abcd          = [0,0,0,0]
        self.screen_wh      = screen_wh if screen_wh is not None else ProfileManager.get_profile().target_resolution
        self._bounds        = [0,0, self.screen_wh[0]-1, self.screen_wh[1]-1] if bounds is None else bounds
        self.alignment      = align
        self.scalers        = scalers
        self.square         = square
        self.outline_w      = int(outline_w) if outline_w else 0
        self.padding        = int(padding) if padding else 0
        self.margin         = int(margin) if margin else 0

        # -------------------------------------------------------------
        # Aspect Ratio Resolution
        # -------------------------------------------------------------
        if lock_aspect is True:
            # True defaults to 1.0 (square), overridden if component declares intrinsic ratio
            self.target_aspect: Optional[float] = getattr(self, 'INTRINSIC_ASPECT_RATIO', 1.0)
        elif isinstance(lock_aspect, (int, float)) and lock_aspect > 0.0:
            self.target_aspect = float(lock_aspect)
        elif square:
            self.target_aspect = 1.0
        else:
            self.target_aspect = None

        self.min_offset     = 0
        self.align_offset   = 0
        self.circle_scale   = 1
        self.centre_offset  = 0  #PC of the height offsets the centre of a circle eg -0.5 moves to the bottom
        self.endstops       = (0, 2*PI)
        self.scale(self.scalers)
        # print("Geometry.init> abcd %s, scalers %s, boundswh %s, size %s, coords %s" % ( self.abcd, scalers, self.boundswh, self.wh, self.coords))


    """ test if this will return a from the syntax Frame.a """
    @property
    def a(self):
        return self._abcd[0]

    @a.setter
    def a(self, val):
        if val >= 0 and val < self.boundswh[0]:
            self._abcd[0] = int(val)
        else:
            raise ValueError('set.a > value exceed bounds ', val, self.boundswh[0], self.geostr())


    @property
    def b(self):
        return self._abcd[1]

    @b.setter
    def b(self, val):
        if val >= 0 and val < self.boundswh[1]:
            self._abcd[1] = int(val)
        else:
            raise ValueError('set.b > value exceed bounds ', val, self.boundswh[1], self.geostr())

    @property
    def c(self):
        return self._abcd[2]

    @c.setter
    def c(self, val):
        if val < self.a:
            raise ValueError(f'set.c < set.a: {val} < {self.a}. Cannot invert coordinates.', self.geostr())
            
        if val >= 0 and val < self.boundswh[0]:
            self._abcd[2] = int(val)
        else:
            raise ValueError('set.c > value exceed bounds ', val, self.boundswh[0], self.geostr())


    @property
    def d(self):
        return self._abcd[3]

    @d.setter
    def d(self, val):
        # if val >= 0 and val <= self.boundswh[1]:
        #     self._abcd[3] = int(val)
        # else:
        #     raise ValueError('set.d > value exceed bounds ', val, self.geostr())
        if val < self.b:
            raise ValueError(f'set.d < set.b: {val} < {self.b}. Cannot invert coordinates.', self.geostr())
            
        if val >= 0 and val < self.boundswh[1]:
            self._abcd[3] = int(val)
        else:
            raise ValueError('set.d > value exceed bounds ', val, self.boundswh[1], self.geostr())

    @property
    def w(self):
        return self.size(self._abcd)[0]

    @property
    def h(self):
        return self.size(self._abcd)[1]

    @property
    def abcd(self):
        return self._abcd

    @property
    def coords(self):
        return self.norm()

    @property
    def wh(self):
        return self.size(self._abcd)
    
    @property
    def abs_wh(self):
        return self.abs_rect()[-2:]

    @property
    def abs_h(self):
        return self.abs_wh[1]
    
    @property
    def abs_w(self):
        return self.abs_wh[0]
    
    @property
    def xy(self):
        return (self.a, self.b)

    @property
    def centre(self):
        return self.normxy( ( (self.c+self.a)/2, (self.d+self.b)/2) )

    @property
    def top(self):
        return self.boundswh[1]-1

    @property
    def right(self):
        return self.boundswh[0]-1

    @property
    def x0(self):
        return self.norm()[0]

    @property
    def y0(self):
        return self.norm()[1]

    @property
    def x1(self):
        return self.norm()[2]

    @property
    def y1(self):
        return self.norm()[3]

    @property
    def boundswh(self):
        return self.size(self._bounds)
    
    def change_bounds(self, coords):
        self._bounds = coords

    def lock_aspect(self, ratio: Optional[float] = 1.0) -> None:
        """
        Dynamically locks or unlocks the frame to a specific aspect ratio (width / height)
        and immediately resizes and realigns within its container bounds.
        """
        self.target_aspect = float(ratio) if ratio is not None and ratio > 0.0 else None
        self.square = (self.target_aspect == 1.0)
        self.rescale()


    def resize(self, wh):
        avail_w = float(self.boundswh[0])
        avail_h = float(self.boundswh[1])

        target_w = min(float(wh[0]), avail_w)
        target_h = min(float(wh[1]), avail_h)

        # -------------------------------------------------------------
        # Aspect Ratio Constraining Math
        # -------------------------------------------------------------
        if self.target_aspect is not None and self.target_aspect > 0.0:
            ratio = self.target_aspect
            
            fit_w = target_w
            fit_h = fit_w / ratio

            if fit_h > avail_h:
                fit_h = target_h
                fit_w = fit_h * ratio
                if fit_w > avail_w:
                    fit_w = avail_w
                    fit_h = fit_w / ratio

            target_w = fit_w
            target_h = fit_h

        self.a = 0
        self.b = 0
        self.c = max(0, int(round(target_w - 1))) if target_w > 0 else 0
        self.d = max(0, int(round(target_h - 1))) if target_h > 0 else 0

        self.align()

    @property
    def bounds(self):  #resize the boundary to the size of the frame
        return(self._bounds)

    @property
    def xyscale(self):
        aspect_ratio = self.w/self.h
        xyscale      = (aspect_ratio, 1.0) if self.w > self.h else (1.0, aspect_ratio)
        return xyscale

    def size(self, abcd):
        w = abcd[2] - abcd[0] + 1
        h = abcd[3] - abcd[1] + 1
        return [w,h]

    """ scale the geometry according the given boundary and w, h scaling factors
        leave the bottom, left as is and change the top, right accordingly
    """
    def scale(self, scalers):
        # print("Geometry.scale> by", scalers," using ", self.boundswh,", to, ",[ int(self.boundswh[0] * scalers[0]), int(scalers[1] * self.boundswh[1]) ], self.geostr() )
        if scalers is None: scalers = self.scalers
        if scalers[0]>0 and scalers[1]>0:
            self.scalers = scalers
            self.resize( [ int(self.boundswh[0] * scalers[0]), int(scalers[1] * self.boundswh[1])] )
        else:
            raise ValueError('Geometry.scale > scale is zero ', scalers, self.geostr())

    def rescale(self):
        self.scale(self.scalers)

    """ move the frame relative to the top/right or bottom/left corners """
    def move_ab(self, xy):
        w = self.w-1
        h = self.h-1
        self.a = xy[0]
        self.b = xy[1]
        self.c = xy[0]+w
        self.d = xy[1]+h

    def move_cd(self, xy):
        w = self.w-1
        h = self.h-1
        self.a = xy[0]-w
        self.b = xy[1]-h
        self.c = xy[0]
        self.d = xy[1]

    def move_middle(self, y):
        #y coordinate
        h = self.h-1
        # self.b = int(y-h/2)
        # print("Geometry.move_middle> y", y, "h", h)
        self.b = int(y-h/2)
        self.d = int(y+h/2)

    def move_centre(self, x):
        #x coordinate
        w = self.w-1
        # print("Geometry.move_centre> x", x, w, w/2)
        self.a = int(x-w/2)
        self.c = int(x+w/2)

    def go_top(self, offset=0):
        self.move_cd( (self.c, self.top-offset) )

    def go_middle(self):
        self.move_middle( int((self.top+1)/2) ) # fix rounding error

    def go_bottom(self):
        self.move_ab( (self.a, 0) )
        # print("Geometry.go_bottom>", self.geostr())

    def go_left(self, offset=0):
        self.move_ab( (0+offset, self.b) )
        # print("Geometry.go_left>", self.geostr())

    def go_centre(self):
        self.move_centre( int((self.right+1)/2) ) # fix rounding error

    def go_right(self):
        self.move_cd( (self.right, self.d) )

    """
        normalise the coordinate system to that of the actual display
        this assumes that the given boundary are actual coordinates on the screen
        so the relative coordinates of the geometry are added to the bounds x,y
        this is to give an absolute coordinate for drawing
    """
    def norm(self):
        # return self._abcd
        return [self._bounds[0]+self.a, self._bounds[1]+self.b, self._bounds[0]+self.c, self._bounds[1]+self.d]
        # return [self._bounds[0]+self.a, self._bounds[1]+self.b, self._bounds[0]+self.w, self._bounds[1]+self.h]



    """ return the absolute coordinates for drawing on screen with pygame, using Top Left ordinates: w,h,x,y """
    # centre does not change regardless of borders and padding
    def abs_centre(self, offset=(0, 0)): # Return (x, y)
        # origin = (self.x0+offset[0], (1+self.top+ (self.boundswh[1] - self.h) - self.y0-offset[1]) )
        origin = [self.centre[0]+offset[0], self.screen_wh[1]- (self.centre[1]+self.h*(self.centre_offset)-offset[1]) ]  # -1????
        # print("Geometry.abs_centre>", self.centre, origin)
        return origin

    def abs(self, offset=(0, 0), wh=None, xy_shrink=0, wh_shrink=0):  # Return (x, y, w, h)
        wh      = [int(self.w-wh_shrink), int(self.h-wh_shrink)] if wh is None else wh
        rect    = [int(self.x0+xy_shrink+offset[0]), int(self.screen_wh[1]- (self.y0+self.h-xy_shrink-offset[1])) ] + wh
        # print("Geometry.abs>",type(self).__name__, self.coords, self.bounds, self.screen_wh[1], self.wh, self.h, "offset", offset, xy_shrink, wh_shrink, "rect", rect)
        return rect

    # the drawing canvas is the space inside the perimeter of the Frame, inside the outline and the padding
    # this is also the bounds coordiantes of a child frame
    # def canvas_coords(self):
    #     canvas_a, canvas_b, canvas_c, canvas_d = self.norm()
    #     shrink=self.outline_w+self.padding
    #     return [canvas_a+shrink, canvas_b+shrink, canvas_c-shrink, canvas_d-shrink]

    # def abs_rect(self,offset=(0, 0), wh=None):
    #     return self.abs(offset,wh,xy_shrink=int(self.outline_w+self.padding), wh_shrink=(self.outline_w+self.padding)*2)
    
    # def abs_background(self, offset=(0, 0), wh=None):
    #     return self.abs(offset, wh, xy_shrink=int(self.outline_w), wh_shrink=self.outline_w*2)
    
    # # from Pygame 2.1 the outline is drawn inwards, hence abds_outline = abs_perimeter
    # def abs_outline(self, offset=(0, 0), wh=None):
    #     return self.abs_perimeter(offset, wh) # pygame >v2.1 Outline width draws within the perimiter of the rect ###xy_shrink=int(self.outline_w/2), wh_shrink=self.outline_w)
    
   # 1. OUTLINE PERIMETER (Drawn at outer bounds MINUS margin)
    def abs_outline(self, offset=(0, 0), wh=None):
        return self.abs(
            offset=offset,
            wh=wh,
            xy_shrink=self.margin,
            wh_shrink=self.margin * 2
        )

    # 2. BACKGROUND SURFACE (Sits directly inside the outline perimeter)
    def abs_background(self, offset=(0, 0), wh=None):
        return self.abs(
            offset=offset,
            wh=wh,
            xy_shrink=self.margin + self.outline_w,
            wh_shrink=(self.margin + self.outline_w) * 2
        )

    # 3. CONTENT RECTANGLE (Image / Needles / Inner Canvas: Inset past margin + outline + padding)
    def abs_rect(self, offset=(0, 0), wh=None):
        total_inset = self.margin + self.outline_w + self.padding
        return self.abs(
            offset=offset,
            wh=wh,
            xy_shrink=total_inset,
            wh_shrink=total_inset * 2
        )

    # 4. CHILD FRAME BOUNDS (Canvas area for nested child frames)
    def canvas_coords(self):
        canvas_a, canvas_b, canvas_c, canvas_d = self.norm()
        total_inset = self.margin + self.outline_w + self.padding
        return [
            canvas_a + total_inset,
            canvas_b + total_inset,
            canvas_c - total_inset,
            canvas_d - total_inset
        ]


    def abs_perimeter(self, offset=(0, 0), wh=None):
        return self.abs(offset, wh)
    
    def abs_origin(self, offset=(0, 0)):
        xy = self.abs_rect(offset)
        return (xy[0], xy[1])

    def abs_coords(self,offset=(0, 0), wh=None):
        # coords= self.abs(offset,wh,xy_shrink=int(self.outline_w+self.padding), wh_shrink=(self.outline_w+self.padding))    
        rect = self.abs_rect()   
        coords = (rect[0], rect[1], rect[0]+rect[2]-1, rect[1]+rect[3]-1)
        # print("Geometry.abs_coords>",coords)
        return coords
    

    """ updates the coordinates the align accordingly in the frame """
    def align_coords(self, coords, wh, align=('centre','middle')):
        new_coords    = list(coords)

        if align[1]   == 'top':
            # new_coords[1] = coords[1] + int(self.h)
            pass

        elif align[1] == 'middle':
            new_coords[1] = coords[1] + int((self.abs_rect()[3] - wh[1])/2)

        elif align[1] == 'bottom':
            new_coords[1] = coords[1] + int((self.abs_rect()[3] - wh[1])) #- int(self.coords[3] + wh[1])

        else:
            raise ValueError('Geometry.align_coords>: expected vertical anchor (top, middle, bottom) found->', align)

        if align[0]   == 'left':
            pass    #leave as is

        elif align[0] == 'centre':
            new_coords[0] = coords[0] + int((self.abs_rect()[2] - wh[0])/2)

        elif align[0] == 'right':
            new_coords[0] = coords[0] + int((self.abs_rect()[2] - wh[0]))

        else:
            raise ValueError('Geometry.align_coords: expected horz anchor (left, centre, right) found->', align, align[0], align[1])
        
        # print("Geometry.align_coords >", type(self).__name__, self.h, self.w, coords, new_coords, align, wh)
        return new_coords


    """ Circular coordiante calculations"""
    def theta(self, val):    # return an angle in radians from a value range -1 to +1
        return (PI*(val))-PI/2

    def arctheta(self, angle): # return a value range -1 to +1 from an angle in radians
        return (angle-PI/2)/PI

    def anglexy(self, val_pc, radius, gain=0, amp_scale=1, xyscale=(1,1) ):
        # Assume that 0 (abs) val_pc is 0600, PI is 0600, by default 0 val angle = first end stop
        # xscale is to create eliptical shapes
        theta = self.theta(self.min_offset+self.circle_scale*val_pc) #to make sure this aligns at 0 = 0600
        xy = [self.centre[0]+xyscale[0]*radius*(amp_scale+gain)*np.sin(theta), (self.screen_wh[1])-(self.centre[1]+self.h*(self.centre_offset)+xyscale[1]*radius*(amp_scale+gain)*np.cos(theta) )]
        # print("Geometry.anglexy>theta %2.2f xy %s, radius %f, gain %2.2f, val_pc %2.2f, amp_scale %f, centre %s, centre_offset %f, self.screen_wh[1] %d" % (theta, xy, radius, gain, val_pc, amp_scale, self.centre, self.centre_offset, self.screen_wh[1]))
        return xy

    def anglescale(self, radius, endstops=[0,2*PI], centre_offset=0):
        """
            if abs value range in anglexy is 0-1, else -1 to +1,
            scale factor is the muliplier for val_pc to move between end Points
            min offset is the factor that ensures that the min val_pc is on the end stop
        """

        self.centre_offset = centre_offset
        self.endstops      = [0,2*PI] if endstops is None else list(endstops)
        minmax= [self.arctheta(self.endstops[0]), self.arctheta(self.endstops[1])]

        # for val in range(int(self.arctheta(self.endstops[0])*100), int(self.arctheta(self.endstops[1])*100)):
        #     xy = self.anglexy(val/100, radius)

        #     if xy[0]< self.x0 and val/100>minmax[0]:
        #         # print("min", xy, minmax, val/100, self.x0, self.x1, self.endstops)
        #         minmax[0], self.endstops[0] = val/100, self.theta(val/100)+PI/2

        #     if xy[0]> self.x1 and val/100<minmax[1]:
        #         minmax[1], self.endstops[1] = val/100, self.theta(val/100)+PI/2
        #         # print("max", xy, minmax, val/100, self.x0, self.x1, self.endstops)

        # print("Geometry.anglescale>", minmax, (minmax[1]-minmax[0]))
        # print("Geometry.anglescale> start endstops", endstops, "after", self.endstops, "minmax", minmax, "scale", (minmax[1]-minmax[0]), )
        # scale factor, minimum offset
        self.min_offset   = minmax[0]
        self.circle_scale = minmax[1]-minmax[0]

    def anglestr(self):
        return("Geometry.anglestr> centre_offset", self.centre_offset, "min_offset", self.min_offset, "circle_scale", self.circle_scale, "endstops", self.endstops)

    def normxy(self, xy):
        return (self._bounds[0]+xy[0], self._bounds[1]+xy[1])

    def check(self):
        # check that the enclosed rectangle fits within the given boundary. Properties to test
        # 1. the area should not be greater (not needed)
        # 2. the coordinates do not exceed the boundary space
        if self.a < self._bounds[0] or self.c > self._bounds[2] or \
           self.b < self._bounds[1] or self.d > self._bounds[3]:
           raise ValueError('Geometry.check > out of bounds')
           return False
        else:
           return True

    def __str__(self):
        return( "name %s, abcd %s, bounds %s, boundswh %s, size %s, coords %s" % (type(self).__name__, self.abcd, self._bounds, self.boundswh, self.wh, self.coords))

    def geostr(self, s=0):
        return( "\\nname %s, outline_w %d, abcd %s, bounds %s, boundswh %s, size %s, coords %s, abs org %s, offset %s '\n'         abs rect %s, abs outline %s, abs_perimeter %s, abs_background %s, abs_centre %s, wh %s, padding %s" \
            % (type(self).__name__, self.outline_w, self.abcd, self._bounds, self.boundswh, self.wh, self.coords, self.abs_origin(), self.align_offset, self.abs_rect(), self.abs_outline(),self.abs_perimeter(), self.abs_background(), self.abs_centre(), self.wh, self.padding))

    # alignment offset is the % of the parent wh to offset
    def align(self, align=None, offset=None):
        """
            align will use the anchors: 'top, middle, bottom', 'left, centre, right' to set the
            coordinates of the Frame within the boundary
        """
        # parse V and H alignment anchors
        # check that the frame is still in bounds
        # this is where the frame coordiantes are setup
        if align  is not None: self.alignment    = align
        if offset is not None: self.align_offset = offset

        # print("Geometry.align start> top %d, right %d, abcd %s, wh %s >> %s" % (self.top, self.right, self.abcd, self.wh, self.geostr()))

        if self.alignment[1]   == 'top':
            self.go_top( )
            # move so that self.d = self.bounds.d
        elif self.alignment[1] == 'middle':
            self.go_middle()
            # move so that middle(self) = middle(self.bounds) : middle =
        elif self.alignment[1] == 'row':
            self.go_top(int(self.boundswh[1]*self.align_offset))
            # move so its packs from the top - the offset ie downwards
        elif self.alignment[1] == 'bottom':
            self.go_bottom()
        else:
            raise ValueError('Frame.align: expected vertical anchor (top, middle, bottom) found->', self.alignment[1])

        # Horizontal Alignment Resolution --> making sure that objects woth lock_aspect are justifed accordingly
        avail_w = self.boundswh[0]
        extra_w = max(0, avail_w - self.w)

        if self.alignment[0] == 'left':
            self.go_left()
            
        elif self.alignment[0] == 'centre':
            # Center locally within its own space
            self.move_ab((extra_w // 2, self.b))
            
        elif self.alignment[0] == 'right':
            self.go_right()
            
        elif self.alignment[0] == 'col':
            # AxisFramer col packing: respect offset strictly, do NOT re-center
            base_x = int(avail_w * self.align_offset)
            self.move_ab((base_x, self.b))
            
        elif self.alignment[0] == 'row':
            self.go_left(int(avail_w * self.align_offset))
            
        else:
            raise ValueError(f'Frame.align: expected horz anchor (left, centre, right, col, row) found-> {self.alignment[0]}')
        # avail_w = self.boundswh[0]
        # extra_w = getattr(self, '_aspect_extra_w', max(0, avail_w - self.w))

        # if self.alignment[0] == 'left':
        #     self.go_left()
            
        # elif self.alignment[0] == 'centre' or self.target_aspect is not None:
        #     # INTRINSIC BEHAVIOR: Any aspect-locked frame automatically centers horizontally by default!
        #     base_x = int(avail_w * self.align_offset) if self.alignment[0] == 'col' else 0
        #     self.move_ab((base_x + (extra_w // 2), self.b))
            
        # elif self.alignment[0] == 'right':
        #     self.go_right()
            
        # elif self.alignment[0] == 'col':
        #     base_x = int(avail_w * self.align_offset)
        #     self.move_ab((base_x + (extra_w // 2), self.b))
            
        # elif self.alignment[0] == 'row':
        #     self.go_left(int(avail_w * self.align_offset))
            
        # else:
        #     raise ValueError(f'Frame.align: expected horz anchor found-> {self.alignment[0]}')

        # if self.alignment[0]   == 'left':
        #     self.go_left()
        #     # move so that self.a = self.bounds.a
        # elif self.alignment[0] == 'centre':
        #     self.move_centre( int((1+self.right)/2))
        #     # move so that centre(self) = centre(self.bounds)
        # elif self.alignment[0] == 'right':
        #     self.move_cd( (self.right, self.d) )
        #     # move so that self.c = self.bounds.c
        # elif self.alignment[0] == 'col':
        #     self.go_left(int(self.boundswh[0]*self.align_offset))
        #     # move so its packs from the top - the offset ie downwards    
        # else:
        #     raise ValueError('Frame.align: expected horz anchor (left, centre, right) found->', self.alignment[0])
        # print("Geometry.align end > to", self.alignment, self.geostr())

# end Geometry class


def _first_valid(*candidates):
    """Returns the first non-None, non-False candidate value."""
    for c in candidates:
        if c is not None and c is not False:
            return c
    return None


class Frame(Geometry):
    STYLE_TYPE = None
    DEFAULT_PRESET = None

    @classmethod
    def resolve_background(
        cls,
        parent: Any,
        config: Optional[FrameConfig] = None,
        patch_config: Optional[FrameConfig] = None,
    ) -> Optional[BackgroundStyle]:
        """
        Unified background resolution helper for top-level screens and child frames.
        Precedence:
          1. Explicit Caller / Component Patch
          2. Screen Atmosphere (Profile attribute -> Profile defaults -> Global Default)
          3. Sub-frames default to None (transparent)
        """
        active_profile = ProfileManager.get_active()
        is_no_profile = (config is NOPROFILE) or (config is not None and getattr(config, "no_profile", False))

        # 1. Explicit caller config overrides everything
        explicit_bg = _first_valid(
            getattr(config, "background", None),
            getattr(patch_config, "background", None),
        )
        if explicit_bg is not None:
            return explicit_bg

        # 2. Sub-frames (child frames inside another Frame):
        # Default to None so child frames don't draw redundant opaque boxes over parents
        is_screen = not isinstance(parent, Frame)
        if not is_screen:
            return None

        # 3. Top-Level Screen (parent is Platform):
        if is_no_profile:
            return None

        # Precedence for Screen:
        # a. Explicit active_profile.background attribute
        if getattr(active_profile, "background", None) is not None:
            return active_profile.background

        # b. Specific Screen class default registered in profile
        class_bg = active_profile.get_default_visuals(cls)
        if class_bg is not None:
            return class_bg

        # c. Generic background role in profile defaults
        for key in ("Background", "BackgroundFrame", BackgroundStyle):
            bg = active_profile.get_default_visuals(key)
            if bg is not None:
                return bg

        # d. Global fallback sentinel
        return BackgroundPresets.DEFAULT

    def __init__(
        self,
        parent: Any,
        config: Optional[FrameConfig] = None,
        visuals: Optional[Any] = None,
        *,
        patch_config: Optional[FrameConfig] = None,
        patch_visuals: Optional[Any] = None,
    ) -> None:
        """
        Initialise a Frame container strictly via a FrameConfig specification.
        Child frames automatically inherit theme and context from the parent container.
        Top-level screens adopt ambient theme and atmosphere from the active Profile.
        """
        # 1. Resolve configuration or fall back to default
        self.config, self.style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
            patch_config=patch_config,
            patch_visuals=patch_visuals,
        )

        self.scalers = self.config.scalers
        self.alignment = self.config.align
        self.square = self.config.square
        self.z_order = self.config.z_order

        self.padding = int(self.config.padding) if self.config.padding is not None else 0
        self.margin  = int(self.config.margin)  if self.config.margin is not None else 0

        default_intrinsic = getattr(self, 'INTRINSIC_ASPECT_RATIO', None)
        self.target_aspect = self.config.resolve_aspect_ratio(default_intrinsic)

        # 2. Hierarchy & Context Inheritance
        if isinstance(parent, Frame):
            bounds = parent.canvas_coords()
            self.platform = parent.platform

        else:
            bounds = parent.boundary
            self.platform = parent


        resolved_outline = self.config.outline
        self.theme = self.config.theme.lower() if self.config.theme else "hifi"

        # Clean, unified background resolution (handles both parent and children)
        resolved_background = self.resolve_background(
            parent=parent,
            config=self.config,
            patch_config=patch_config
        )

        # print("Frame.__init__ 1", self.theme)
        # if self.config.theme != self.theme:
        #     self.config = replace(self.config, theme=self.theme)

        # print("Frame.__init__ 2", self.theme)

        self.frames = []
        self.outline_frame = self.platform.create_outline(self, resolved_outline)

        # 3. Initialise Geometry base
        self.geometry = Geometry.__init__(
            self,
            bounds,
            self.platform.wh,
            self.scalers,
            self.alignment,
            self.square,
            self.outline_frame.w,
            self.padding,
            self.margin,
            lock_aspect=self.target_aspect
        )

        # 4. Bind theme palette and construct background surface
        self.colours = Colour(self.theme, self.w)
        self.background_frame = self.platform.create_background(self, resolved_background)


    def __iadd__(self, frame):
        self.frames.append(frame)

        return self


    # to dynamically change the geometry:
    # 1. scale and realign the current frame
    # 2. update the geometry of the children frames recusively (the scaling & alignment remains, its the change in parent bounds that causes the update)
    def update_geometry(self, bounds, scalers=None, align=None, offset=None):
        try:
            self.change_bounds(bounds)
            self.scale(scalers)
            self.align(align, offset)



            if hasattr(self, "configure"):
                self.frames.clear()
                self.configure()

            # Propagate new canvas bounds to children (`f.update_geometry` calls `f.configure()`)
            for f in list(self.frames):
                f.update_geometry(self.canvas_coords())

        except Exception as e:
            print(f"Error updating geometry in {type(self).__name__}: {e}")
            print(self.__str__)

    # update the screen with the frame contents
    # whether the background and outline is drawn depends on whether the frame update is per frame or per metadata change
    #
    def update_screen(self, audio=None, media=None):
        # Order is critical: draw_outline should register its Glow as a pre-pass BEFORE the background
        # so that the glow sits behind the background layer.
        self.draw_outline()
        self.draw_background(audio=audio, media=media)
        # Sort frames by z_order for drawing (lowest first)
        draw_list = sorted(self.frames, key=lambda x: x.z_order)
        for f in draw_list:
            # print("Frame.draw> ", type(f).__name__, "has draw ", hasattr(f, 'draw'), "has undraw ", hasattr(f, 'undraw'), audio)
            f.draw_outline()
            f.draw_background(audio=audio, media=media)
            f.update_screen(audio=audio, media=media)  


    def draw_background(self, audio=None, media=None):
        # print("Frame.draw_background", type(self).__name__, full, self.abs_background())
        self.background_frame.draw(audio=audio, media=media)

    def draw_outline(self):
        # if self.outline_frame is not None and full: # --> need to draw it everytime else the background erases it
        self.outline_frame.draw()
            # print("Frame.draw_outline> ", full, type(self).__name__, self.abs_background())

    def handle_key(self, key):
        """ Override to handle key presses directed at this frame """
        pass
            
    def framestr(self):
        return "%-10s > wh %s, abs %s, parent %s, %s, %s, %s %s" % (type(self).__name__, self.wh, self.abs_rect(), self.bounds, self.scalers, self.alignment, self.theme, self.align_offset)

    def frametext(self, f):
        return "%-10s > %s" % (type(f).__name__, f.geostr())

    def __str__(self):
        text = '%s Frame stack> background %s' % (type(self).__name__, self.background_frame)
        text += "\n  " + self.geostr( self )
        # text += "\n  " + self.__str__()
        for f in self.frames:
            text += "\n  " + f.geostr( f )
            text += "\n  >>" + f.__str__()
        text += "\n  "
        return text

    """ goes through the frames to see if they overlap  """
    """ test if the frame overlaps the one given        """
    def overlaps(self, f):
        # print("Frame.overlap> SRC algorithm")
        if   self.c >= f.a and f.c>= self.a and self.d >= f.b and f.d >= self.b:
            # print('Frame.overlap> detected')
            return True
        else:
            return False

    def check(self):
        # print("%s Frame overlap check for...>" % type(self).__name__)
        ok = True
        for index, f1 in enumerate(self.frames):
            if f1 == self: continue
            if index+1 == len(self.frames): break
            f2 = self.frames[index+1]
            if f1.overlaps(f2):
                print('Frame.check> frame %s overlaps %s' % (type(f1).__name__, type(f2).__name__) )
                ok = False
        return ok

    def add_cols(self, ratios=None, padpc=0.0, config: Optional[FrameConfig] = None, **kwargs) -> "ColFramer":
        """Fluent helper to create, attach, and return a ColFramer."""
        cfg = config if config is not None else FrameConfig(**kwargs)
        return ColFramer(self, col_ratios=ratios, padpc=padpc, config=cfg)

    def add_rows(self, ratios=None, padpc=0.0, config: Optional[FrameConfig] = None, **kwargs) -> "RowFramer":
        """Fluent helper to create, attach, and return a RowFramer."""
        cfg = config if config is not None else FrameConfig(**kwargs)
        return RowFramer(self, row_ratios=ratios, padpc=padpc, config=cfg)


    def set_lock_aspect(self, ratio: Union[float, bool, None]) -> None:
        """
        Dynamically sets or re-evaluates the lock aspect ratio post-initialization
        and reflows geometry.
        """
        if ratio is True:
            # Re-evaluate class intrinsic ratio
            resolved = getattr(self.__class__, 'INTRINSIC_ASPECT_RATIO', 1.0)
            if hasattr(self, 'visuals') and getattr(self.visuals, 'aspect_ratio', None):
                resolved = self.visuals.aspect_ratio
        elif isinstance(ratio, (int, float)) and ratio > 0.0:
            resolved = float(ratio)
        else:
            resolved = None

        self.target_aspect = resolved
        self.lock_aspect(resolved)  # Calls Geometry.lock_aspect()

        # If parent is a framer (ColFramer/RowFramer), request layout re-application
        parent = getattr(self, 'parent', None) # or check if parent has _apply_layout
        if parent is not None and hasattr(parent, '_apply_layout'):
            parent._apply_layout()
        elif parent is not None and hasattr(parent, 'update_geometry'):
            # Recalculate against parent's current canvas bounds
            self.update_geometry(parent.canvas_coords())


    """
    Resolve the effective FrameConfig and visuals for a frame, given its parent, optional config, and optional visuals. This method implements the profile inheritance and blacklist logic.
    """

    # @classmethod
    # def resolve_frame_envelope(
    #     cls,
    #     parent: Optional[Any],
    #     config: Optional[FrameConfig] = None,
    #     visuals: Optional[Any] = None,
    #     *,
    #     patch_config: Optional[FrameConfig] = None,
    #     patch_visuals: Optional[Any] = None,
    #     # default_preset=None,  DEPRECATED
    # ) -> Tuple[FrameConfig, Any]:


    #     """
    #     Declarative, state-machine-driven envelope resolution.
    #     Precedence: Caller Overrides > Component Patches > Parent Context > Profile Defaults
    #     """
    #     active_profile = ProfileManager.get_active()
    #     is_no_profile = (config is NOPROFILE) or (config is not None and getattr(config, "no_profile", False))
    #     # -------------------------------------------------------------
    #     # 1. THEME PIPELINE
    #     # -------------------------------------------------------------
    #     resolved_theme = _first_valid(
    #         getattr(config, "theme", None),
    #         getattr(patch_config, "theme", None),
    #         getattr(parent, "theme", None),
    #         getattr(getattr(parent, "config", None), "theme", None),
    #         None if is_no_profile else getattr(active_profile, "active_theme_name", None),
    #         "std",
    #     )


    #     # # -------------------------------------------------------------
    #     # # 2. OUTLINE PIPELINE
    #     # # -------------------------------------------------------------
    #     # if is_no_profile or (config and config.outline is False) or (patch_config and patch_config.outline is False):
    #     #     resolved_outline = None
    #     # else:
    #     #     resolved_outline = _first_valid(
    #     #         getattr(config, "outline", None),
    #     #         getattr(patch_config, "outline", None)
    #     #     )
    #     # -------------------------------------------------------------
    #     # 2. OUTLINE PIPELINE
    #     # Rule: 
    #     #   - False / NOPROFILE / Blacklisted -> None
    #     #   - True -> Find Profile default (if None, that's it)
    #     #   - Explicit OutlineStyle / object -> Use directly
    #     #   - None / Omitted -> None (since outlines no longer cascade automatically)
    #     # -------------------------------------------------------------
    #     raw_outline = _first_valid(
    #         getattr(config, "outline", None),
    #         getattr(patch_config, "outline", None),
    #     )

    #     if is_no_profile or raw_outline is False:
    #         resolved_outline = None
    #     elif raw_outline is True: # or raw_outline is None:
    #         # If explicitly True OR omitted (None), go fetch the profile default!
    #         # (If you only want it on True, keep raw_outline is True here and make None return None).
    #         resolved_outline = active_profile.get_default_visuals("Outline")
    #     else:
    #         # Custom OutlineStyle object
    #         resolved_outline = raw_outline

    #     # print("end pipe", resolved_outline)
    #     # -------------------------------------------------------------
    #     # 3. CONFIG MERGE (Non-destructive)
    #     # -------------------------------------------------------------
    #     resolved_config = FrameConfig(theme=resolved_theme, outline=resolved_outline)
    #     if patch_config:
    #         resolved_config = merge_dataclass(resolved_config, patch_config)
    #     if config and config is not NOPROFILE:
    #         resolved_config = merge_dataclass(resolved_config, config)




    #     # -------------------------------------------------------------
    #     # 4. VISUALS PIPELINE (Hardened Precedence)
    #     # Precedence: 
    #     #   1. Explicit caller `visuals` argument
    #     #   2. Explicit `patch_visuals`
    #     #   3. Profile Default for this specific class/STYLE_TYPE (if profile active)
    #     #   4. Class-level `DEFAULT_PRESET`
    #     #   5. None / Fallback
    #     # -------------------------------------------------------------
    #     profile_default = None
    #     if not is_no_profile:
    #         # Query profile for this class or its STYLE_TYPE contract
    #         profile_default = active_profile.get_default_visuals(cls)
    #         if profile_default is None and hasattr(cls, "STYLE_TYPE") and cls.STYLE_TYPE is not None:
    #             profile_default = active_profile.get_default_visuals(cls.STYLE_TYPE)

    #     # Strict Precedence Order: Caller > Patch > Profile Default > Class Default
    #     base_visuals = _first_valid(
    #         visuals,
    #         profile_default,
    #         getattr(cls, "DEFAULT_PRESET", None),
    #     )

    #     # Diagnostic warning if visuals expected but completely missing
    #     expects_visuals = (getattr(cls, "STYLE_TYPE", None) is not None) or (getattr(cls, "DEFAULT_PRESET", None) is not None)
    #     if base_visuals is None and expects_visuals:
    #         logger.warning(
    #             f"[**] Frame.resolve > Frame '{cls.__name__}' expects visuals "
    #             f"(STYLE_TYPE={getattr(cls, 'STYLE_TYPE', None)}, DEFAULT_PRESET={getattr(cls, 'DEFAULT_PRESET', None)}), "
    #             f"but none could be resolved from caller args, profile, or class fallbacks."
    #         )
    #         raise ValueError(f"No visuals or default preset could be resolved for {cls.__name__}")

    #     # Non-destructive merge with patch_visuals if both exist
    #     resolved_visuals = merge_dataclass(base_visuals, patch_visuals) if (patch_visuals and base_visuals) else (base_visuals if base_visuals is not None else patch_visuals)

    #     return resolved_config, resolved_visuals

    @classmethod
    def resolve_frame_envelope(
        cls,
        parent: Optional[Any],
        config: Optional[FrameConfig] = None,
        visuals: Optional[Any] = None,
        *,
        patch_config: Optional[FrameConfig] = None,
        patch_visuals: Optional[Any] = None,
    ) -> Tuple[FrameConfig, Any]:
        """
        Declarative, state-machine-driven envelope resolution.
        Precedence: Caller Overrides > Component Patches > Parent Context > Profile Defaults > Class Fallbacks
        """
        def _first_valid(*candidates):
            """Returns the first non-None, non-False candidate value."""
            for c in candidates:
                if c is not None and c is not False:
                    return c
            return None

        active_profile = ProfileManager.get_active()
        is_no_profile = (config is NOPROFILE) or (config is not None and getattr(config, "no_profile", False))

        # -------------------------------------------------------------
        # 1. BASE CONFIG MERGE (Non-destructive)
        # Absorbs layout attributes: align, padding, margin, scalers, lock_aspect, z_order
        # -------------------------------------------------------------
        base_config = FrameConfig()
        if patch_config:
            base_config = merge_dataclass(base_config, patch_config)
        if config and config is not NOPROFILE:
            base_config = merge_dataclass(base_config, config)

        # -------------------------------------------------------------
        # 2. THEME PIPELINE
        # Caller -> Patch -> Parent Frame -> Parent Config -> Profile Active -> 'std'
        # -------------------------------------------------------------
        resolved_theme = _first_valid(
            getattr(config, "theme", None),
            getattr(patch_config, "theme", None),
            getattr(parent, "theme", None),
            getattr(getattr(parent, "config", None), "theme", None),
            None if is_no_profile else getattr(active_profile, "active_theme_name", None),
            "std",
        )

        # -------------------------------------------------------------
        # 1. THEME PIPELINE
        # Precedence: Caller config -> Patch config -> Parent frame -> Profile active theme -> 'hifi'
        # -------------------------------------------------------------
        # active_profile = ProfileManager.get_active()
        # profile_theme = None
        # if active_profile:
        #     if hasattr(active_profile, "theme") and active_profile.theme:
        #         profile_theme = getattr(active_profile.theme, "name", str(active_profile.theme))
        #     elif hasattr(active_profile, "active_theme_name"):
        #         profile_theme = active_profile.active_theme_name

        # print(profile_theme)
        # # Clean helper that rejects None, False, or empty/blank strings
        # def _get_valid_theme(*vals):
        #     for v in vals:
        #         if v is not None and v is not False:
        #             s = str(v).strip()
        #             if s:  # Non-empty string
        #                 return s
        #     return None

        # resolved_theme = _get_valid_theme(
        #     getattr(config, "theme", None),
        #     getattr(patch_config, "theme", None),
        #     getattr(parent, "theme", None),
        #     getattr(getattr(parent, "config", None), "theme", None),
        #     profile_theme,
        #     "hifi",  # Ultimate default is 'hifi', NEVER 'std' unless explicitly requested
        # ).lower()
        # active_profile = ProfileManager.get_active()
        # profile_theme = None
        # if active_profile:
        #     if hasattr(active_profile, "theme") and active_profile.theme:
        #         profile_theme = getattr(active_profile.theme, "name", str(active_profile.theme))
        #     elif hasattr(active_profile, "active_theme_name"):
        #         profile_theme = active_profile.active_theme_name

        # print(profile_theme)
        # resolved_theme = _first_valid(
        #     getattr(config, "theme", None),
        #     getattr(patch_config, "theme", None),
        #     getattr(parent, "theme", None),
        #     getattr(getattr(parent, "config", None), "theme", None),
        #     profile_theme,
        #     "std",  # Fallback to 'hifi' instead of 'std'
        # )
        
        # if resolved_theme:
        #     resolved_theme = str(resolved_theme).lower()

        # print("resolved_theme", resolved_theme)
        # -------------------------------------------------------------
        # 3. OUTLINE PIPELINE
        # Rules:
        #   - NOPROFILE / Explicit False -> None (borderless)
        #   - Explicit True -> Fetch active Profile default OutlineStyle
        #   - OutlineStyle instance / dict -> Use directly
        #   - None / Omitted -> None (sub-frames do not cascade outlines automatically)
        # -------------------------------------------------------------
        if config and config.outline is not None:
            outline_candidate = config.outline
        elif patch_config and patch_config.outline is not None:
            outline_candidate = patch_config.outline
        else:
            outline_candidate = None

        if is_no_profile or outline_candidate is False:
            resolved_outline = None
        elif outline_candidate is True:
            # Materialize the Profile default OutlineStyle object (suppressed for NON_CARD_TYPES)
            resolved_outline = active_profile.get_default_visuals("Outline")
        else:
            # Custom OutlineStyle dataclass or None
            resolved_outline = outline_candidate

        # -------------------------------------------------------------
        # 4. FINAL CONFIG STAMP
        # Explicitly stamp the resolved theme and outline over base_config so
        # raw flags (like True/False) or intermediate defaults never clobber them.
        # -------------------------------------------------------------
        resolved_config = replace(base_config, theme=resolved_theme, outline=resolved_outline)

        # -------------------------------------------------------------
        # 5. VISUALS PIPELINE (Hardened Precedence)
        # Precedence: 
        #   1. Explicit caller `visuals` argument
        #   2. Profile Default for this specific class or its STYLE_TYPE contract
        #   3. Class-level `DEFAULT_PRESET`
        #   4. Deep-merge with `patch_visuals` (if provided)
        # -------------------------------------------------------------
        profile_default = None
        if not is_no_profile:
            profile_default = active_profile.get_default_visuals(cls)
            if profile_default is None and hasattr(cls, "STYLE_TYPE") and cls.STYLE_TYPE is not None:
                profile_default = active_profile.get_default_visuals(cls.STYLE_TYPE)

        base_visuals = _first_valid(
            visuals,
            profile_default,
            getattr(cls, "DEFAULT_PRESET", None),
        )

        expects_visuals = (getattr(cls, "STYLE_TYPE", None) is not None) or (getattr(cls, "DEFAULT_PRESET", None) is not None)
        if base_visuals is None and expects_visuals:
            logger.warning(
                f"[**] Frame.resolve > Frame '{cls.__name__}' expects visuals "
                f"(STYLE_TYPE={getattr(cls, 'STYLE_TYPE', None)}, DEFAULT_PRESET={getattr(cls, 'DEFAULT_PRESET', None)}), "
                f"but none could be resolved from caller args, profile, or class fallbacks."
            )
            raise ValueError(f"No visuals or default preset could be resolved for {cls.__name__}")

        resolved_visuals = (
            merge_dataclass(base_visuals, patch_visuals) 
            if (patch_visuals and base_visuals) 
            else (base_visuals if base_visuals is not None else patch_visuals)
        )

        return resolved_config, resolved_visuals

"""
Is an alignment device to equally align all the subframes in columns, with a padding (ie spacing), that is even.
Works by scaling the scalars of each subframe accordingly.  Works iteratively, each time a subframe is added

These Framer classes will override the positional alignments for their axis

This is dynamic and can rescale Frames dynamically using the col_ratios attribute.  If this is not use then Frames simply are sized equal
"""
#
"""--Row and Col Framers to arrange frames intuitively--------------------------
    
    Generic axis-based framer.  
    Handles layout along a single axis (x for columns, y for rows)."""
class AxisFramer(Frame):
    def __init__(self, parent, ratios=None, axis='x', padpc=0, 
                 config: Optional[FrameConfig] = None, visuals=None, patch_config=None, patch_visuals=None):
        super().__init__(parent, config=config, visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals)
        self.axis = axis
        self.padpc = 1 - padpc
        self.ratios = ratios
        self._scalers = self._normalize(ratios) if ratios is not None else []
        self.dynamic_scalers = []
        self.frames = []
        # Only add to parent if parent is a Frame container, not a root Platform
        if isinstance(parent, Frame):
            parent += self

    def _normalize(self, values):
        """Normalize ratios to sum to 1.0"""
        if isinstance(values, int):
            values = [1.0] * values
        values = list(map(float, values))
        total = sum(values)
        if total <= 0:
            raise ValueError("Cannot normalize zero or negative ratios", values)
        normalized = [v / total for v in values]
        # print(f"{self.__class__.__name__}.normalize> {values} → {normalized}")
        return normalized

    def __iadd__(self, frame):
        """Add frame to this framer and assign it proportional geometry."""
        super().__iadd__(frame)

        # If no predefined ratios, infer dynamically from child scalers
        if self.ratios is None:
            self.dynamic_scalers.append(frame.scalers[0 if self.axis == 'x' else 1])
            self._scalers = self._normalize(self.dynamic_scalers)

        count = len(self.frames)
        if count > len(self._scalers):
            raise ValueError(f"{self.__class__.__name__}.__iadd__> Too many frames ({count}) for {len(self._scalers)} ratios")

        # Apply scaling and alignment
        self._apply_layout()

        return self

    def _apply_layout(self):
        frames = self.frames
        count = len(frames)
        if count == 0:
            return

        gap_space_pc = (1 - self.padpc) / (count + 1)
        current_offset_pc = gap_space_pc

        for i, f in enumerate(frames):
            frame_width_pc = self.padpc * self._scalers[i]
            
            # Record slot allocation percentage on the child frame
            f._slot_span_pc = frame_width_pc

            if self.axis == 'x':
                f.update_geometry(
                    self.canvas_coords(), 
                    scalers = (frame_width_pc, f.scalers[1]),
                    align   = ('col', f.alignment[1]), 
                    offset  = current_offset_pc
                )
            else:
                f.update_geometry(
                    self.canvas_coords(),
                    scalers= (f.scalers[0], frame_width_pc),
                    align  = (f.alignment[0], 'row'), 
                    offset = current_offset_pc
                )

            current_offset_pc += frame_width_pc + gap_space_pc


class ColFramer(AxisFramer):
    def __init__(
        self,
        parent,
        col_ratios=None,
        padpc=0,
        config: Optional[FrameConfig] = None,
        ratios=None,
        visuals=None, patch_config=None, patch_visuals=None
    ):
        effective_ratios = ratios if ratios is not None else col_ratios
        super().__init__(
            parent,
            ratios=effective_ratios,
            axis='x',
            padpc=padpc,
            config=config,
            visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals
        )


class RowFramer(AxisFramer):
    def __init__(
        self,
        parent,
        row_ratios=None,
        padpc=0,
        config: Optional[FrameConfig] = None,
        ratios=None,
        visuals=None, patch_config=None, patch_visuals=None
    ):
        effective_ratios = ratios if ratios is not None else row_ratios
        super().__init__(
            parent,
            ratios=effective_ratios,
            axis='y',
            padpc=padpc,
            config=config,visuals=visuals, patch_config=patch_config, patch_visuals=patch_visuals
        )



#------------------- End Framers -----------------------------------------------------

"""
Class to manage lists eg of menu items or sources to find previous and next items
    init with a a list of keys - these key are used to index a dict
    use the prev & next methods to get the previous and nexy items in the list
    use the curr method to read the current item

"""
class ListNext:
    def __init__(self, list, startItem):
        self._list       = list
        self._curr       = startItem
        self._curr_index = self.findItemIndex(self._curr)

    def findItemIndex(self, item):
        for index, element in enumerate(self._list):
            if element == item: return index
        raise ValueError("ListNext.findItemIndex> item not found in list", item, self._list)

    @property
    def curr(self):
        return self._curr

    @curr.setter
    def curr(self, v):
        if v in self._list:
            self._curr = v
        else:
            raise ValueError("ListNext.curr> item not found in list", v, self._list)

    @property
    def prev(self):
        if self._curr_index > 0:
            self._curr_index -= 1
        else:
            self._curr_index  = len(self._list)-1
        self.curr = self._list[self._curr_index]
        return self.curr

    @property
    def next(self):
        if self._curr_index < len(self._list)-1:
            self._curr_index += 1
        else:
            self._curr_index  = 0
        self.curr = self._list[self._curr_index]    
        return self.curr

    def __str__(self):
        return "list>%s, current>%s" % (self._list, self.curr)


class Colour:
    def __init__(self, theme, num_colours=256):
        self.theme      = theme                 # array of colour tuples that are blended together
        self.num_colours= num_colours           # size of array of colours to index
        if isinstance(num_colours, float) and num_colours <= 1.0:
            self.num_colours = 256
        else:
            self.num_colours = int(num_colours) if num_colours is not None else 256
        self.colours    = self.colourmap(theme) # lookup of a colour tuple from an index
        # print("Colour.__init__> theme", theme, self.num_colours )

    """
    Colour primitives
    """

    def colourmap(self, theme):
        """
        Generates an RGBA colour lookup table (LUT) via linear interpolation using pure NumPy.
        Replaces matplotlib colormaps with a lightweight vectorized array generator.
        """
        raw_range = COLOUR_THEMES[theme]['range']
        stops = np.linspace(0.0, 1.0, len(raw_range))
        colors = np.array(raw_range, dtype=np.float32) # Shape: (N, 3) or (N, 4)
        
        query_indices = np.linspace(0.0, 1.0, self.num_colours + 1, dtype=np.float32)
        
        lut = np.zeros((self.num_colours + 1, colors.shape[1]), dtype=np.float32)
        for i in range(colors.shape[1]):
            lut[:, i] = np.interp(query_indices, stops, colors[:, i])
            
        # Convert to integer RGB/RGBA tuples
        return [tuple(int(val) for val in row) for row in np.clip(lut, 0.0, 255.0)]


    def get_rgb(self, colour_index=None, flip=False):
        # depending what the index is look-up:
        # print("Colour.get> INFO :", colour_index )
        if isinstance(colour_index, (int, float)):
            if flip:
                i = min(self.num_colours, (max(0, int(self.num_colours-colour_index))))
            else:
                i = min(self.num_colours, (max(0, int(colour_index))))
            c = self.colours[int(i)]
            return [c[0], c[1], c[2]]
        elif colour_index in COLOUR_THEMES[self.theme]:
            # print("Colour.get_rgb>", colour_index, self.theme)
            return list(COLOUR_THEMES[self.theme][colour_index])
        else:
            print("Colour.get> WARN : index not known - look for purple ", colour_index)
            return purple
        
    def get(self, colour_index=None, flip=False, opacity=255):
        return self.get_rgb(colour_index, flip)+ [opacity]   
    
    def get_rgb_normalised(self, colour_index=None, flip=False, opacity=255):
        rgb = self.get_rgb(colour_index, flip)
        return [c/255 for c in rgb]  
        
    def is_colour(self, colour):
        if isinstance(colour, str):
            return colour in COLOUR_THEMES[self.theme]
        else:
            return False


class Cache:
    def __init__(self, maxitems=100):
        self.cache  = {}
        self.oldest = [''] * maxitems

    def add(self, key, value):
        self.cache[key] = value
        if self.oldest[0] in self.cache: del self.cache[self.oldest[0]]
        self.oldest.append(key)
        self.oldest.pop(0)

    def find(self, key):
        if key in self.cache:
            return self.cache[key]
        else:
            return None

class Smoother:
    """
    Collects 5 points then performs a triangle smoothing
    """
    def __init__(self, maximum, ave_size=5):
        self.size = ave_size
        self.FrameHeight = maximum
        self.smoother = [0.0]* self.size

    def add(self, data):
        self.smoother.insert(0, data)
        del self.smoother[-1]

    def smoothed(self):
        if self.size==5: #Triange smoother
            return min(self.FrameHeight, (sum(self.smoother)+2*self.smoother[2]+self.smoother[1] +self.smoother[3])/9)
        else:           #Rectangle smoother, can reduce size to 3 as well
            ave = 0
            tot = 0
            for i, v in enumerate(self.smoother):
                inc  = len(self.smoother) - i
                tot += inc
                ave += v * inc
            # return ave / (tot*0.9)  # this increased teh amplitude as the smoothing damps the range for VUs
            return ave / (tot*1.0)  # this increased teh amplitude as the smoothing damps the range for VUs

    def __str__(self):
        return f"Smoother> max={self.FrameHeight}, size={self.size}, smoother={self.smoother}"  

def get_asset_path(category: str, filename: str) -> str:
    """
    Standardized pathing: 
    - category: 'textures', 'fonts', 'backgrounds', 'VU Images'
    - handles absolute pathing based on the project root
    """
    # Get the project root (3 levels up from this file, adjust as needed)
    root = Path(__file__).parent.parent.parent.parent
    
    # Potential for resolution-aware pathing here
    # if CONFIG.high_res: category = f"hi-res/{category}"
    
    path = root / "assets" / category / filename
    
    # print("Assets ", path)
    if not path.exists():
        raise FileNotFoundError(f"Asset missing: {path}")
        
    return str(path)

""" test code

    Create a FRAME
    Resize the box
    Go through all the move options

    Rescale the FRAME
    Check that the move options

    Check the coordinates in the Border

    Check the absolute coordinates for drawing primitives

"""
# bounds=[0,0,0,0], platform=None, display=None, scalers=[1.0,1.0], Valign='bottom', Halign='left'

def testFrame(bounds):
    print("\ntestFrame> Bounds ", bounds)
    f = Frame( bounds, None, None, (1.0, 1.0), Valign='bottom', Halign='centre')
    print("Result>", f.geostr())

    f.scale((0.5,0.5))
    print("Result>", f.geostr(),"\n")

    f = Frame( bounds, None, None, (1.0, 1.0), Valign='bottom', Halign='left')
    H=['left', 'centre', 'right']
    V=['top', 'middle', 'bottom']

    for v in V:
        for h in H:
            f.V = v
            f.H = h
            f.align()
            print("Result> align ", f.V, f.H, f.geostr(),"\n")

def testAbs(bounds):
    print("\ntestAbs> Bounds", bounds)
    f = Frame( bounds, None, None, (0.5, 0.5), Valign='bottom', Halign='left')
    print("Result>", f.geostr())

def testScale(bounds):
    print("\ntestScale> Bounds", bounds)
    f = Frame( bounds, None, None, (1.0, 1.0), Valign='bottom', Halign='left')
    print("Result>", f.geostr(),"\n")

    for x in range(1,10,1):
        for y in range(1,10,1):
            f.scale((x/10, y/10))
            print("Result> scale ", x/10, y/10, f.geostr())


if __name__ == "__main__":
    try:
        testFrame( (0,0,999,499))
        # testFrame( (1000,500,1999,999))
        # b= [(641, 321, 1280, 400), (0,0,999,499)]
        # testScale(b[0]  )

        # testAbs( (0,0,999,499) )
        # testAbs( (1000,500,1999,999) )

        time.sleep(1)

    except KeyboardInterrupt:
        pass
