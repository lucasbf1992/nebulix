# SPDX-License-Identifier: GPL-3.0-or-later
"""Hashes of everything a theme renders (templates, generated formats, generated wallpapers), so a later change can
prove the existing themes come out byte for byte the same. `python3 tests/render_golden.py` rewrites the fixture."""
import hashlib
import json
import sys
import tempfile
from itertools import product
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "0.5.0" / "render-hashes.json"
THEMES = ("nebulix", "nebulix-light", "macos-dark", "macos-light")
SKIP = {"vscode/nebulix-theme/package.json"}  # lists every theme: grows when themes are added


def combos():
    from nebulix import themes
    for th in THEMES:
        variants = ("dark", "darker") if "darker" in themes.get(th) else ("dark",)
        for acc, var in product(("auto", *themes.accent_names(th)), variants):
            yield th, acc, var


def hashes(theme, accent, variant):
    from nebulix import apply, config, palette, themes, wallpapers
    cfg = config.validate({"theme": theme, "accent": accent, "variant": variant})
    out = {}
    with tempfile.TemporaryDirectory() as d, mock.patch.object(apply, "has_font", lambda *_: False):
        t = apply.render_all(cfg, Path(d), log=lambda *_: None)
        for f in sorted(Path(d).rglob("*")):
            rel = f.relative_to(d).as_posix()
            if f.is_file() and rel not in SKIP and not (rel.startswith("vscode/nebulix-theme/themes/")
                                                        and Path(rel).stem not in THEMES):
                out[rel] = hashlib.sha256(f.read_bytes()).hexdigest()
    wcfg = dict(cfg, theme=themes.get(theme)["wallpaper_from"], accent=t["purple"])
    wt = palette.tokens(wcfg)[1]
    for name in sorted(wallpapers.GEN):
        out[f"wallpaper/gen-{name}.svg"] = hashlib.sha256(wallpapers.svg(name, 320, 180, wt).encode()).hexdigest()
    return out


def all_hashes():
    return {f"{th}/{acc}/{var}": hashes(th, acc, var) for th, acc, var in combos()}


if __name__ == "__main__":
    FIXTURE.write_text(json.dumps(all_hashes(), indent=1, sort_keys=True) + "\n")
    print("escrito", FIXTURE)
