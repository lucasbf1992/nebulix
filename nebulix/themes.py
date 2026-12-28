# SPDX-License-Identifier: GPL-3.0-or-later
"""Theme catalogue (palette.json): base colours, accents and the default package of each theme."""
import json

from . import paths

ALIASES = {"macos": "macos-dark", "claro": "macos-light", "light": "macos-light", "macos-claro": "macos-light",
           "nebulix-claro": "nebulix-light"}
# keys a theme changes when it is chosen ("pacote"); each stays adjustable afterwards
PACKAGE_KEYS = ("window_buttons", "topbar", "radius", "icons", "dock", "dock_opacity", "variant",
                "terminal_opacity", "terminal_cursor", "wallpaper")  # wallpaper: only palette themes carry it


def pair(name: str) -> str:
    """The theme the terminal shows in the opposite system scheme (its `pair` field; several dark flavours can share
    one light twin, so it is not symmetric)."""
    return get(name)["pair"]


def has_darker(name: str) -> bool:
    """Whether the theme offers the `darker` (OLED) variant; palette themes do not, their flavours are the variants."""
    return "darker" in get(name)


def contrast_level(name: str) -> str:
    """`strict` (own themes, the 0.5 rules) or `aa` (palette themes: official colours, 7:1 rules lowered to 4.5:1)."""
    return get(name).get("contrast", "strict")


def terminal_opacity_min(name: str) -> int:
    """Lowest terminal opacity (%) that keeps terminal text at 4.5:1 over any desktop; 70 unless the theme says more."""
    return get(name).get("terminal_opacity_min", 70)


def catalogue_problems(cat=None):
    """Structural errors of the theme catalogue: every theme needs a `pair` that exists and has the other scheme."""
    th = (cat or load_all())["themes"]
    errs = []
    for name, t in th.items():
        p = t.get("pair")
        if p is None:
            errs.append(f"tema {name}: sem pair")
        elif p not in th:
            errs.append(f"tema {name}: pair {p!r} não existe")
        elif th[p]["scheme"] == t["scheme"]:
            errs.append(f"tema {name}: pair {p!r} tem o mesmo esquema ({t['scheme']})")
    return errs


def load_all() -> dict:
    return json.loads((paths.data_dir() / "palette.json").read_text())


def ids():
    return tuple(load_all()["themes"])


def resolve(name: str) -> str:
    name = ALIASES.get(name, name)
    if name not in load_all()["themes"]:
        raise ValueError(f"tema inválido: {name!r} (use {', '.join(ids())})")
    return name


def get(name: str) -> dict:
    return load_all()["themes"][name]


def accent_names(name: str):
    return tuple(get(name)["accents"])


def accent_hex(theme: str, accent: str) -> str:
    th = get(theme)
    if accent == "auto":
        accent = th["default_accent"]
    a = th["accents"].get(accent)
    return (a["hex"] if a else accent).upper()


def gnome_accent(theme: str, accent: str) -> str:
    th = get(theme)
    if accent == "auto":
        accent = th["default_accent"]
    a = th["accents"].get(accent)
    return a["gnome"] if a else th["gnome_accent_default"]
