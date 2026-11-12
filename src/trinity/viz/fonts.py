"""Inspect original font files rather than trusting family-name availability."""

import hashlib
import os
import shutil
import subprocess
from pathlib import Path

from .editorial import resource_root, rules


def font_audit(paths=None):
    from fontTools.ttLib import TTFont, TTLibError
    from matplotlib import font_manager

    values = rules()
    required = {
        values["body_font"]: {"Regular", "Bold", "Italic", "BoldItalic"},
        values["aux_font"]: {"Regular", "Bold"},
        values["nav_font"]: {"Regular", "Bold"},
        values["math_font"]: {"Regular"},
        values["base_font"]: {"Regular"},
    }
    if paths is None:
        paths = {Path(f.fname) for f in font_manager.fontManager.ttflist}
        for directory in os.environ.get("TYPST_FONT_PATHS", "").split(os.pathsep):
            if directory and Path(directory).is_dir():
                paths.update(
                    p for p in Path(directory).iterdir() if p.suffix.lower() in {".ttf", ".otf"}
                )
        if shutil.which("kpsewhich"):
            for name in (
                "texgyreheros-regular.otf",
                "texgyreheros-bold.otf",
                "texgyretermes-math.otf",
            ):
                run = subprocess.run(
                    ["kpsewhich", name], capture_output=True, text=True, timeout=30
                )
                if run.returncode == 0 and run.stdout.strip():
                    paths.add(Path(run.stdout.strip()))
    found, files = {key: set() for key in required}, []
    for path in sorted(set(map(Path, paths))):
        try:
            with TTFont(path, lazy=True, fontNumber=0) as font:
                names = font["name"]
                family = names.getDebugName(16) or names.getDebugName(1)
                if family not in required:
                    continue
                bold = font["OS/2"].usWeightClass >= 600
                italic = font["post"].italicAngle != 0
                style = (
                    "BoldItalic"
                    if bold and italic
                    else "Bold"
                    if bold
                    else "Italic"
                    if italic
                    else "Regular"
                )
                found[family].add(style)
                files.append(
                    {
                        "family": family,
                        "style": style,
                        "path": str(path),
                        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    }
                )
        except (OSError, KeyError, ValueError, TTLibError):
            continue
    missing = {
        family: sorted(styles - found[family])
        for family, styles in required.items()
        if styles - found[family]
    }
    autoral_missing = {
        family: styles for family, styles in missing.items() if family != values["base_font"]
    }
    logo = hashlib.sha256(resource_root().joinpath("assets/logo.png").read_bytes()).hexdigest()
    canonical = Path("references/Trinity_Negro_sobre_Blanco.png")
    logo_valid = logo == values["logo_sha256"]
    if canonical.exists():
        logo_valid = logo_valid and hashlib.sha256(canonical.read_bytes()).hexdigest() == logo
    return {
        "files": files,
        "missing": missing,
        "logo_valid": logo_valid,
        "profiles": {
            "base": {
                "ready": values["base_font"] not in missing,
                "missing": {k: v for k, v in missing.items() if k == values["base_font"]},
            },
            "autoral": {"ready": not autoral_missing and logo_valid, "missing": autoral_missing},
        },
    }
