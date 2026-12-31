#!/usr/bin/env python3
"""
Automated import updater for moved files:
- pyvisualiser.core.base_defs -> pyvisualiser.styles.base_defs
- pyvisualiser.core.state     -> pyvisualiser.styles.snapshots
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Directories to update
TARGET_DIRS = [
    REPO_ROOT / "src",
    REPO_ROOT / "tests",
]

REPLACEMENTS = [
    # Full package imports
    (r"from\s+pyvisualiser\.core\.base_defs\s+import", "from pyvisualiser.styles.base_defs import"),
    (r"import\s+pyvisualiser\.core\.base_defs", "import pyvisualiser.styles.base_defs"),
    (r"from\s+pyvisualiser\.core\.state\s+import", "from pyvisualiser.styles.snapshots import"),
    (r"import\s+pyvisualiser\.core\.state", "import pyvisualiser.styles.snapshots"),

    # Relative imports within pyvisualiser packages
    # (e.g. from ..styles.base_defs import ... when inside core -> from ..styles.base_defs import ...)
    (r"from\s+\.base_defs\s+import", "from ..styles.base_defs import"),
    (r"from\s+\.state\s+import", "from ..styles.state import"),
    
    # Imports inside styles that were doing relative import from core
    (r"from\s+\.\.core\.base_defs\s+import", "from ..styles.base_defs import"),
    (r"from\s+\.\.core\.state\s+import", "from ..styles.state import"),
    
    # Imports from visualisers or other modules doing relative
    (r"from\s+\.\.core\.base_defs\s+import", "from ..styles.base_defs import"),
    (r"from\s+\.\.core\.state\s+import", "from ..styles.state import"),
]


def update_file(path: Path) -> bool:
    content = path.read_text(encoding="utf-8")
    original = content

    for pattern, repl in REPLACEMENTS:
        content = re.sub(pattern, repl, content)

    if content != original:
        path.write_text(content, encoding="utf-8")
        print(f"[UPDATED] {path.relative_to(REPO_ROOT)}")
        return True
    return False


def main():
    total_updated = 0
    for target_dir in TARGET_DIRS:
        if not target_dir.exists():
            continue
        for py_file in target_dir.rglob("*.py"):
            # Skip the rewriter script itself
            if py_file.name == "update_moved_imports.py":
                continue
            if update_file(py_file):
                total_updated += 1

    print(f"\nDone! Updated imports in {total_updated} file(s).")


if __name__ == "__main__":
    main()