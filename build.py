#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dev/CI build: checks contrast for every theme x accent x variant, renders the default theme into dist/."""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from nebulix import config, palette, themes  # noqa: E402
from nebulix.apply import render_all  # noqa: E402


def problems():
    """Every catalogue, deviation and contrast failure, one message each; also returns how many combinations ran."""
    errs = list(themes.catalogue_problems())
    n = 0
    for th in config.CHOICES["theme"]:
        errs += palette.deviation_problems(th)
        variants = config.CHOICES["variant"] if themes.has_darker(th) else ("dark",)
        for acc in ("auto", *themes.accent_names(th)):
            for var in variants:
                n += 1
                cfg = config.validate({"theme": th, "accent": acc, "variant": var})
                for a, b, c, need in palette.contrast_report(cfg):
                    if c < need:
                        errs.append(f"contraste {th}/{acc}/{var}: {a} sobre {b} = {c:.2f} (< {need})")
    for th in config.CHOICES["theme"]:
        lo = themes.terminal_opacity_min(th)
        cfg = config.validate({"theme": th, "terminal_opacity": 100})
        c = palette.terminal_contrast(cfg, lo)
        if c < 4.5:
            errs.append(f"terminal translúcido a {lo}% em {th}: texto = {c:.2f} (< 4.5)")
        elif lo > 70 and palette.terminal_contrast(cfg, lo - 1) >= 4.5:
            errs.append(f"terminal_opacity_min de {th} pode ser {lo - 1} ou menos (texto ainda a 4.5)")
    return errs, n


def main():
    errs, n = problems()
    for e in errs:
        print(e)
    if errs:
        sys.exit(f"{len(errs)} problemas no catálogo de temas ou de contraste")
    print(f"contraste ok em {n} combinações de tema x destaque x variante")
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir()
    cfg = config.validate({})
    t = render_all(cfg, dist)
    shutil.copytree(ROOT / "images" / "wallpapers", dist / "wallpapers")
    print("ok")


if __name__ == "__main__":
    main()
