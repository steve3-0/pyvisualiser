# Phase 10 — Punchlist from repository inspection and visual acceptance run

Status labels: **OPEN** = needs a code change or verification; **HARNESS FIXED** = addressed in the new independent runner; **VERIFY** = requires a live Mac/Pi run.

## P0 — Startup race: metadata callback before screen menu exists

**Status: OPEN — regression test included (strict xfail).**

Observed in the user's run as:

```text
Roon Callback Error: 'ScreenController' object has no attribute 'screenmenu'
```

In `src/pyvisualiser/core/screenhandler.py`, `ScreenController.reload_screens()` instantiates the first screen before assigning `self.screenmenu`. The metadata handler can request `new_track` and then `next` while that first screen is being constructed. `screenEvents('next')` reads `self.screenmenu.next`, which is not yet available. This is a genuine initialization-order race, not a harmless Roon warning.

**Fix direction:** make startup state explicit and prevent navigation callbacks from mutating the screen selection until the initial screen/menu are ready. Queue or defer early metadata/navigation events, then drain them after initialization. Merely moving the `screenmenu` assignment earlier is insufficient if it allows a second screen to be constructed while the first is still initializing.

**Acceptance:** `tests/visual_acceptance/test_screen_controller_startup_race.py` becomes a normal passing test (remove its xfail); repeat startup with Roon connected and confirm no callback exception and no unexpected initial screen rotation.

## P1 — Visual runner assumed eager screen construction

**Status: HARNESS FIXED in this deliverable.**

The previous runner indexed `controller.screens[cls.__name__]` for every selected class. The current controller deliberately compiles only the active screen during `reload_screens()` and builds subsequent screens lazily. That explains `KeyError: 'H2'` after H1 loaded.

**Fix:** the new runner calls `controller._get_or_build_screen(class_name)` for each selected class before the interactive run. It fails with a clear error if any screen cannot be resolved. The new suite also has an independent catalog and does not rely on `tests/run.py`.

## P1 — `GraphicsDriverPi` package-level export missing in supplied archive

**Status: OPEN / VERIFY AGAINST WORKING TREE.**

`src/pyvisualiser/core/displaydriver.py` defines `GraphicsDriverPi = GraphicsDriverGL`, but `src/pyvisualiser/__init__.py` has the `GraphicsDriverPi` import commented out. If callers expect `from pyvisualiser import GraphicsDriverPi`, that public import will fail. This archive therefore does not contain the export fix mentioned in earlier project discussion.

**Acceptance:** add the export if it remains part of the public API and test `from pyvisualiser import GraphicsDriverPi` in a clean interpreter.

## P1 — Hardware-path validation still outstanding

**Status: VERIFY.**

The new acceptance runner deliberately uses synthetic inputs and the real GL renderer. It does not prove that the Pi's KMSDRM display mode, panel rotation, GLES context, audio capture or Roon integration work. Run the separate Pi driver smoke test and then the visual gallery on the actual Pi display. Preserve separate Mac and Pi screenshot baselines.

## P2 — Screenshot capture is manual

**Status: OPEN / OPTIONAL IMPROVEMENT.**

The suite writes a JSON manifest and suggested filenames but does not automate OS-level screenshot capture or pixel-diff grading. Manual capture is intentional for the first increment so that the test is not coupled to platform-specific screenshot APIs. A later increment can add capture automation and image-diff thresholds after stable reference images exist.

## P2 — Full end-to-end integration remains separate

**Status: VERIFY.**

Because this visual suite replaces audio, Roon and the web server with deterministic adapters, it cannot certify those services. Keep dedicated tests for Roon connection/callbacks, BlackHole/ALSA capture, AirPlay, web controls and real track transitions. The P0 race must be retested with the real Roon callback thread.

## Security hygiene — included runtime credential/cache files

**Status: ACTION RECOMMENDED.**

The uploaded ZIP contains files named `my_token_file`, `my_core_id_file` and `my_server_cache_file`. I did not inspect or reproduce their contents. Avoid including live credentials, tokens or private Core identifiers in future source archives. If any included file contains a live secret and this ZIP was shared beyond a trusted environment, rotate/revoke that credential and remove the file from the distribution workflow.

---

## Recommended closure order

1. Fix and close the P0 startup race.
2. Confirm the `GraphicsDriverPi` export expectation and close it if required.
3. Run all 12 deterministic screens on Mac and review the 12 screenshots.
4. Run the same suite on the Pi and establish a separate baseline.
5. Run the real integration checks: Roon, audio input, AirPlay, web controls and track-change transitions.
6. Only then add automated screenshot diffs; first capture a trusted baseline on each platform.
