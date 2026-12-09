Fix IMage hacks


This feeling is justified. What makes that code feel like a hack comes down to
three clear architectural violations:

1.  Raw I/O in a Constructor: Performing ad-hoc file I/O (pygame.image.load())
    inside VUDialMeter.__init__ bypasses your caching system and loads the image
    from disk twice (once in __init__ and again inside Image).
2.  Defeating resolve_frame_envelope(): The whole purpose of
    resolve_frame_envelope() is to output a fully resolved
    FrameConfig(lock_aspect=...). Having to call replace(resolved_config,
    lock_aspect=...) after the resolver proves the resolver didn't finish the
    job.
3.  Image is Coupled to Frame: You couldn't use Image to inspect the dimensions
    because Image.__init__ requires a live parent: Frame with initialized
    geometry.

The Clean Architecture: 2 Steps

To make this elegant, maintainable, and completely eliminate the hack:

1.  Make Image a true resource manager with a shared cache (just like
    FontCacheManager): Image should offer a classmethod
    Image.get_aspect_ratio(path_or_ref) -> float. It loads the surface once,
    puts it in the cache, and returns w / h. When VUDialMeter draws the image later,
    it hits the exact same cached surface in memory with zero disk I/O.
2.  Add an INTRINSIC_ASPECT_RATIO hook to Frame: resolve_frame_envelope()
    resolves visuals first, and then checks if the class knows its own intrinsic
    ratio based on those visuals.

Step 1: Add Shared Cache & get_aspect_ratio to Image (components.py)

In components.py, give Image a shared class-level cache (exactly like
FontCacheManager) and an inspector method:

# In src/pyvisualiser/core/components.py (inside class Image)

class Image:
    _surface_cache = {}  # Shared across all Image instances and frames!

    @classmethod
    def get_surface(cls, path_or_ref: str, default_image: str = 'blank_art.png') -> Optional[pygame.Surface]:
        """Loads and caches raw pygame surfaces without requiring a Frame handle."""
        if not path_or_ref:
            path_or_ref = get_asset_path('defaults', default_image)

        if path_or_ref in cls._surface_cache:
            return cls._surface_cache[path_or_ref]

        try:
            surf = pygame.image.load(path_or_ref).convert_alpha()
            cls._surface_cache[path_or_ref] = surf
            return surf
        except Exception as e:
            print(f"Image.get_surface> Failed to load '{path_or_ref}': {e}")
            return None

    @classmethod
    def get_aspect_ratio(cls, path_or_ref: str, default_ratio: float = 1.0) -> float:
        """Inspects image dimensions from cache/disk and returns width / height."""
        surf = cls.get_surface(path_or_ref)
        if surf is not None:
            w, h = surf.get_size()
            if h > 0:
                return float(w) / float(h)
        return default_ratio

Step 2: Add get_intrinsic_aspect_ratio() hook to Frame (framecore.py)

In Frame, let components declare how their aspect ratio is calculated from their
visuals:

# In src/pyvisualiser/core/framecore.py (inside Frame class)

    @classmethod
    def get_intrinsic_aspect_ratio(cls, visuals: Any) -> Optional[float]:
        """Override in subclasses to compute intrinsic aspect ratio from visuals/texture."""
        return getattr(cls, 'INTRINSIC_ASPECT_RATIO', None)

And in resolve_frame_envelope() in framecore.py, automatically resolve
lock_aspect using this hook:

# In resolve_frame_envelope() in framecore.py:

        # -------------------------------------------------------------
        # 1. Resolve Visuals FIRST
        # -------------------------------------------------------------
        base_visuals = _first_valid(
            visuals,
            None if is_no_profile else active_profile.get_default_visuals(cls),
            getattr(cls, "DEFAULT_PRESET", None),
        )
        resolved_visuals = merge_dataclass(base_visuals, patch_visuals) if (patch_visuals and base_visuals) else base_visuals

        # -------------------------------------------------------------
        # 2. Resolve Aspect Ratio using the Component Hook
        # -------------------------------------------------------------
        if config is not None and isinstance(config.lock_aspect, (int, float)) and config.lock_aspect > 0.0:
            resolved_aspect = float(config.lock_aspect)
        elif config is not None and config.lock_aspect is False:
            resolved_aspect = None  # Explicit opt-out
        else:
            # Automatic determination: asks the class using its resolved visuals!
            resolved_aspect = cls.get_intrinsic_aspect_ratio(resolved_visuals)

        # -------------------------------------------------------------
        # 3. Assemble FrameConfig (with lock_aspect pre-baked!)
        # -------------------------------------------------------------
        base_cfg = FrameConfig(theme=inherited_theme, outline=resolved_outline, lock_aspect=resolved_aspect)
        if patch_config:
            base_cfg = merge_dataclass(base_cfg, patch_config)
        if config and config is not NOPROFILE:
            base_cfg = merge_dataclass(base_cfg, config)

        resolved_config = base_cfg

        return resolved_config, resolved_visuals

Step 3: What VUDialMeter Looks Like Now

Now look at how clean VUDialMeter becomes. Every single line of the hack vanishes:

# In src/pyvisualiser/visualisers/vumeters.py

class VUDialMeter(Frame):
    DEFAULT_PRESET = VUAnalogPresets.DEFAULT

    @classmethod
    def get_intrinsic_aspect_ratio(cls, visuals: Optional[VUMeterStyle]) -> Optional[float]:
        """Automatically calculates aspect ratio from background texture or vector fallback."""
        if visuals and visuals.texture_path:
            path = get_asset_path('VU Images', visuals.texture_path)
            return Image.get_aspect_ratio(path, default_ratio=4.0 / 3.0)
        return 4.0 / 3.0  # Vector dial fallback

    def __init__(
        self,
        parent: Any,
        channel: int = 0,
        config: Optional[FrameConfig] = None,
        visuals: Optional[VUMeterStyle] = None,
    ) -> None:
        # resolve_frame_envelope computes lock_aspect automatically via get_intrinsic_aspect_ratio!
        resolved_config, self.style = self.resolve_frame_envelope(
            parent=parent,
            config=config,
            visuals=visuals,
        )

        super().__init__(parent=parent, config=resolved_config)
        self.channel = channel
        self.ballistics = self.style.ballistics
        self.configure()

    def configure(self):
        self.shape = self.abs_wh
        radius = self.abs_h * (0.5 - self.style.pivot)
        self.anglescale(radius, self.style.endstops, self.style.pivot)

        if self.style.texture_path is not None:
            path = get_asset_path('VU Images', self.style.texture_path)
            # Reuses the exact cached surface loaded during aspect inspection!
            self.bgdimage = Image(self, path=path, opacity=int(self.style.texture_opacity))
        else:
            self.bgdimage = None
            # ... ticks and arcs ...

Why this is the right architecture:

1.  Zero Hacks in __init__: VUDialMeter.__init__ is 5 lines of declarative setup.
2.  Zero Duplicate Disk Reads: Image._surface_cache caches the surface on the
    first lookup. When configure() builds the visualizer, it hits memory
    instantly.
3.  Universally Extensible: Any future component (MetaImages, OscilloscopeFrame,
    etc.) simply implements get_intrinsic_aspect_ratio(cls, visuals) and gets
    automatic aspect-ratio locking with no boilerplate.
