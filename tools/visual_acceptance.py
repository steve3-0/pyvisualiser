#!/usr/bin/env python3
"""Run pyvisualiser's real visual screens for independent human acceptance.

This deliberately delegates rendering, screen lifecycle, navigation, and title
handling to the project's existing ScreenController. It does not substitute a
mock renderer or reimplement screen drawing.

Run from the repository root:
    python tools/visual_acceptance.py --list
    python tools/visual_acceptance.py --group all
    python tools/visual_acceptance.py --group spectrum --group back
    python tools/visual_acceptance.py --class H1 TrackScreen
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
TEST_RUNNER = ROOT / "tests" / "run.py"


def load_existing_suite():
    if not TEST_RUNNER.is_file():
        raise FileNotFoundError(f"Expected existing interactive runner: {TEST_RUNNER}")
    spec = importlib.util.spec_from_file_location("pyvisualiser_visual_suite", TEST_RUNNER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load test runner: {TEST_RUNNER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def unique(items: Iterable[type]) -> list[type]:
    return list(dict.fromkeys(items))


def screen_title(screen) -> str:
    """Use the screen's @property title where present, without hiding failures."""
    title = getattr(screen, "title", None)
    if isinstance(title, str) and title.strip():
        return title.strip()
    return type(screen).__name__


def build_parser(groups: dict) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--group", action="append", choices=sorted(groups),
                   help="Screen group to run; repeat to combine groups. Defaults to all.")
    p.add_argument("--class", dest="classes", nargs="+",
                   help="Explicit screen class names exported by tests/run.py")
    p.add_argument("--list", action="store_true", help="List registered groups and screens; do not start graphics/audio")
    p.add_argument("--manifest", type=Path, help="Write the selected screen inventory as JSON")
    p.add_argument("--profile", choices=("archetypes", "embedded", "desktop", "test1", "headless"),
                   default="archetypes", help="Profile used for the run (default: archetypes)")
    return p


def main() -> int:
    suite = load_existing_suite()
    groups = suite.SCREEN_GROUPS
    parser = build_parser(groups)
    args = parser.parse_args()

    selected: list[type] = []
    if args.classes:
        for name in args.classes:
            cls = getattr(suite, name, None)
            if not isinstance(cls, type):
                parser.error(f"'{name}' is not an exported screen class in tests/run.py")
            selected.append(cls)
    else:
        names = args.group or ["all"]
        for name in names:
            selected.extend(groups[name][0])
    selected = unique(selected)

    # `--list` is intentionally metadata-only: it does not construct a GPU,
    # audio capture device, Roon endpoint, or ScreenController.
    if args.list:
        for group_name, (classes, description) in groups.items():
            print(f"\n[{group_name}] {description}")
            for cls in classes:
                print(f"  {cls.__name__}")
        return 0

    if not selected:
        parser.error("No screens selected")

    from pyvisualiser import ScreenController
    from pyvisualiser.core.profile import ProfileManager
    from pyvisualiser.profiles.standard_profiles import (
        ArchetypesProfile, DesktopWidgetProfile, EmbeddedHiFiProfile,
        HeadlessTestProfile, Test1Profile,
    )

    profiles = {
        "archetypes": ArchetypesProfile,
        "embedded": EmbeddedHiFiProfile,
        "desktop": DesktopWidgetProfile,
        "test1": Test1Profile,
        "headless": HeadlessTestProfile,
    }
    # Match the profile registration used by tests/run.py, but make the
    # selected profile explicit and deterministic for this acceptance run.
    ordered_profiles = [ArchetypesProfile, Test1Profile, EmbeddedHiFiProfile,
                        DesktopWidgetProfile, HeadlessTestProfile]
    for profile_cls in ordered_profiles:
        ProfileManager.register(profile_cls(), set_active=(profile_cls is profiles[args.profile]))

    print("\nVISUAL ACCEPTANCE RUN")
    print(f"Platform: {suite.machine()}")
    print(f"Profile:  {args.profile}")
    print(f"Screens:  {len(selected)}")
    print("\nThe controller will use each screen's `title` property and append its Python class name.")
    print("The existing graphics driver receives this as the display/window caption on each frame.")
    print("\nSelected screen inventory:")

    # Controller construction instantiates the actual screen classes against
    # the real platform. Read the actual property values from those instances.
    controller = ScreenController(tuple(selected), hw_platform=suite.machine())
    inventory = []
    for cls in selected:
        instance = controller.screens[cls.__name__]
        record = {
            "class": cls.__name__,
            "module": cls.__module__,
            "title": screen_title(instance),
            "display_caption": f"Profile -> [ {controller.active_profile.name} ] : {screen_title(instance)} > {cls.__name__}",
        }
        inventory.append(record)
        print(f"  {record['class']:<36} | {record['title']}")

    if args.manifest:
        output = args.manifest if args.manifest.is_absolute() else ROOT / args.manifest
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({
            "platform": suite.machine(),
            "profile": args.profile,
            "screens": inventory,
        }, indent=2), encoding="utf-8")
        print(f"\nWrote inventory: {output}")

    print("\nNavigate with the same controls as the normal runner: LEFT/RIGHT change screens, UP/DOWN change profiles, SPACE exits.")
    try:
        controller.run()
    except KeyboardInterrupt:
        pass
    finally:
        controller.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
