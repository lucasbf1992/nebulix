# SPDX-License-Identifier: GPL-3.0-or-later
"""Palette themes (.specs/features/temas-paleta-catppuccin): the model (pair, AA floor, deviations, terminal opacity
minimum, wallpaper in the package) and the four Catppuccin flavours. Each test is named after the check it proves."""
import colorsys
import contextlib
import copy
import io
import json
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sandbox import ROOT, Sandbox  # noqa: E402

OFFICIAL = json.loads((ROOT / "tests/fixtures/catppuccin-palette-1.8.0.json").read_text())["flavors"]
FLAVORS = {"catppuccin-mocha": "mocha", "catppuccin-macchiato": "macchiato", "catppuccin-frappe": "frappe",
           "catppuccin-latte": "latte"}
CURRENT = ("nebulix", "nebulix-light", "macos-dark", "macos-light")
ACCENTS = ("rosewater", "flamingo", "pink", "mauve", "red", "maroon", "peach", "yellow", "green", "teal", "sky",
           "sapphire", "blue", "lavender")
NEBULIX_BG = "#0B0D17"  # nebulix bg-0 in 0.5.0


def tokens(theme, **kw):
    from nebulix import config, palette
    return palette.tokens(config.validate({"theme": theme, **kw}))[1]


def catalogue_with(change):
    """A deep copy of the real catalogue after `change(cat)`, patched in for the duration of a `with`."""
    from nebulix import themes
    cat = copy.deepcopy(themes.load_all())
    change(cat)
    return mock.patch.object(themes, "load_all", lambda: copy.deepcopy(cat))


class TestModel(unittest.TestCase):
    def test_current_themes_render_like_050(self):  # C1
        import render_golden
        want = json.loads(render_golden.FIXTURE.read_text())
        self.assertEqual(len(want), len(list(render_golden.combos())))
        for key, files in want.items():
            th, acc, var = key.split("/")
            with self.subTest(key):
                self.assertEqual(render_golden.hashes(th, acc, var), files)

    def test_package_wallpaper_only_when_theme_brings_it(self):  # C2
        from nebulix import config
        self.assertEqual(config.apply_theme(config.validate({"wallpaper": "code"}), "catppuccin-mocha")["wallpaper"], "gen-orbit")
        self.assertEqual(config.apply_theme(config.validate({"wallpaper": "horizon"}), "macos-dark")["wallpaper"], "horizon")
        for th in CURRENT:
            self.assertEqual(config.apply_theme(config.validate({"wallpaper": "circuit"}), th)["wallpaper"], "circuit", th)

    def test_pair_of_every_theme(self):  # C3
        from nebulix import config, themes
        want = {"nebulix": "nebulix-light", "nebulix-light": "nebulix", "macos-dark": "macos-light",
                "macos-light": "macos-dark", "catppuccin-mocha": "catppuccin-latte",
                "catppuccin-macchiato": "catppuccin-latte", "catppuccin-frappe": "catppuccin-latte",
                "catppuccin-latte": "catppuccin-mocha"}
        self.assertEqual(set(config.CHOICES["theme"]), set(want))
        self.assertEqual({th: themes.pair(th) for th in config.CHOICES["theme"]}, want)
        self.assertEqual(themes.catalogue_problems(), [])

    def test_pair_must_exist_and_cross_scheme(self):  # C4
        from nebulix import themes
        real = themes.load_all()
        for change, msg in ((lambda t: t.pop("pair"), "catppuccin-frappe: sem pair"),
                            (lambda t: t.update(pair="catppuccin-nada"), "catppuccin-frappe: pair 'catppuccin-nada' não existe"),
                            (lambda t: t.update(pair="catppuccin-mocha"), "catppuccin-frappe: pair 'catppuccin-mocha' tem o mesmo esquema")):
            cat = copy.deepcopy(real)
            change(cat["themes"]["catppuccin-frappe"])
            errs = themes.catalogue_problems(cat)
            self.assertEqual(len(errs), 1, errs)
            self.assertIn(msg, errs[0])

    def test_aa_floor_lowers_only_the_7_to_1_rules(self):  # C5
        from nebulix import palette
        strict = {(a, b): n for a, b, n in palette.rules("nebulix")}
        aa = {(a, b): n for a, b, n in palette.rules("catppuccin-mocha")}
        self.assertEqual(strict, {(a, b): n for a, b, n in palette.RULES})
        lowered = {("fg-0", "bg-0"): 4.5, ("fg-0", "bg-2"): 4.5, ("fg-1", "bg-1"): 4.5,
                   ("on-red", "red"): 3, ("on-green", "green"): 3, ("on-yellow", "yellow"): 3, ("on-magenta", "magenta"): 3}
        for k, n in strict.items():
            self.assertEqual(aa[k], lowered.get(k, n), k)
        self.assertEqual(set(aa), set(strict))
        for k in lowered:
            self.assertEqual(strict[k], 7 if k[0].startswith("fg") else 4.5, k)
        # the examples of AC 5: 6.2:1 on bg-2 and on-yellow at 3.3:1 pass AA and fail strict
        self.assertTrue(6.2 >= aa[("fg-0", "bg-2")] and 6.2 < strict[("fg-0", "bg-2")])
        self.assertTrue(3.3 >= aa[("on-yellow", "yellow")] and 3.3 < strict[("on-yellow", "yellow")])

    def test_build_rejects_color_below_floor_without_deviation(self):  # C6
        import build

        def drop(cat):
            t = cat["themes"]["catppuccin-latte"]
            t["base"]["yellow"] = t["deviations"].pop("yellow")["original"]
        with catalogue_with(drop):
            errs, _ = build.problems()
        output = io.StringIO()
        bad = [e for e in errs if "catppuccin-latte/" in e and "yellow sobre bg-1" in e]
        self.assertTrue(bad, errs)
        self.assertRegex(bad[0], r"^contraste catppuccin-latte/[a-z]+/dark: yellow sobre bg-1 = 2\.\d\d \(< 3\)$")
        with catalogue_with(drop), mock.patch.object(build, "render_all") as r, \
                contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as cm:
            build.main()
        self.assertNotIn(cm.exception.code, (0, None))
        self.assertIn(bad[0], output.getvalue())
        r.assert_not_called()

    def test_build_rejects_unneeded_deviation(self):  # C7
        import build

        def add(cat):
            cat["themes"]["catppuccin-mocha"]["deviations"] = {"green": {"original": "#A6E3A1"}}
        with catalogue_with(add):
            errs, _ = build.problems()
        problem = "tema catppuccin-mocha: desvio desnecessário em green (#A6E3A1 já passa no piso)"
        self.assertIn(problem, errs)
        output = io.StringIO()
        with catalogue_with(add), contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as cm:
            build.main()
        self.assertNotIn(cm.exception.code, (0, None))
        self.assertIn(problem, output.getvalue())

    def test_variant_darker_only_where_theme_has_it(self):  # C8
        import build
        from nebulix import config, themes
        seen = []
        real = config.validate
        with mock.patch.object(config, "validate", lambda raw: (seen.append(dict(raw)), real(raw))[1]):
            build.problems()
        for th in config.CHOICES["theme"]:
            variants = {r["variant"] for r in seen if r.get("theme") == th and "variant" in r}
            self.assertEqual(variants, {"dark", "darker"} if th in ("nebulix", "macos-dark") else {"dark"}, th)
            self.assertEqual(themes.has_darker(th), th in ("nebulix", "macos-dark"), th)
        for th in FLAVORS:
            cfg = config.apply_theme(config.validate({"variant": "darker"}), th)
            self.assertEqual(cfg["variant"], "dark", th)

    def test_translucent_terminal_contrast_every_theme(self):  # C9
        from nebulix import config, palette, themes
        want = {th: 70 for th in CURRENT} | {"catppuccin-mocha": 70, "catppuccin-macchiato": 72,
                                              "catppuccin-frappe": 77, "catppuccin-latte": 81}
        self.assertEqual({th: themes.terminal_opacity_min(th) for th in config.CHOICES["theme"]}, want)
        for th, lo in want.items():
            cfg = config.validate({"theme": th, "terminal_opacity": 100})
            self.assertGreaterEqual(palette.terminal_contrast(cfg, lo), 4.5, th)
            if lo > 70:
                self.assertLess(palette.terminal_contrast(cfg, lo - 1), 4.5, th)


class TestCatppuccin(unittest.TestCase):
    def test_mocha_roles_use_official_hex(self):  # C11
        t = tokens("catppuccin-mocha")
        want = {"bg-0": "#11111B", "bg-1": "#1E1E2E", "bg-2": "#313244", "bg-3": "#45475A", "fg-0": "#CDD6F4",
                "fg-1": "#BAC2DE", "fg-2": "#7F849C"}
        self.assertEqual({k: t[k].upper() for k in want}, want)

    def test_flavor_role_mapping(self):  # C12
        dark = {"bg-0": "crust", "bg-1": "base", "bg-2": "surface0", "bg-3": "surface1", "fg-0": "text",
                "fg-1": "subtext1", "fg-2": "overlay1"}
        for th in ("catppuccin-macchiato", "catppuccin-frappe"):
            t, o = tokens(th), OFFICIAL[FLAVORS[th]]
            self.assertEqual({k: t[k].upper() for k in dark}, {k: o[v] for k, v in dark.items()}, th)
        t, o = tokens("catppuccin-latte"), OFFICIAL["latte"]
        self.assertEqual((t["bg-0"].upper(), t["bg-1"].upper(), t["bg-2"].upper(), t["bg-3"].upper()),
                         ("#EFF1F5", o["mantle"], o["crust"], o["surface0"]))
        self.assertEqual(t["bg-0"].upper(), o["base"])
        self.assertEqual((t["fg-0"].upper(), t["fg-1"].upper(), t["fg-2"].upper()),
                         (o["text"], o["subtext1"], o["subtext0"]))

    def test_catppuccin_accents_and_default(self):  # C13
        from nebulix import config, themes
        for th, fl in FLAVORS.items():
            self.assertEqual(themes.accent_names(th), ACCENTS, th)
            for a in ACCENTS:
                self.assertEqual(themes.accent_hex(th, a), OFFICIAL[fl][a], f"{th}/{a}")
            self.assertEqual(themes.accent_hex(th, "auto"), OFFICIAL[fl]["mauve"], th)
            self.assertEqual(tokens(th, accent="auto")["purple"].upper(), OFFICIAL[fl]["mauve"], th)
            config.validate({"theme": th, "accent": "lavender"})

    def test_latte_deviations_yellow_green(self):  # C14
        from nebulix import palette, themes
        th = themes.get("catppuccin-latte")
        self.assertEqual(th["deviations"], {"yellow": {"original": "#DF8E1D"}, "green": {"original": "#40A02B"}})
        bg1 = th["base"]["bg-1"]
        self.assertEqual(bg1.upper(), OFFICIAL["latte"]["mantle"])
        for role, orig in (("yellow", "#DF8E1D"), ("green", "#40A02B")):
            used = th["base"][role]
            self.assertNotEqual(used.upper(), orig)
            self.assertGreaterEqual(palette.contrast(used, bg1), 3, role)
            self.assertLess(palette.contrast(orig, bg1), 3, role)
            h, lt, s = colorsys.rgb_to_hls(*(c / 255 for c in palette.rgb(used)))
            step = palette.hexs(*(round(c * 255) for c in colorsys.hls_to_rgb(h, lt + .01, s)))
            self.assertLess(palette.contrast(step, bg1), 3, f"{role}: {used} could be lighter")
        for th_id in ("catppuccin-mocha", "catppuccin-macchiato", "catppuccin-frappe"):
            self.assertEqual(themes.get(th_id).get("deviations", {}), {}, th_id)

    def test_catppuccin_package(self):  # C15
        from nebulix import config
        for th in FLAVORS:
            c = config.apply_theme(config.validate({"radius": 6, "wallpaper": "code", "variant": "darker",
                                                    "terminal_cursor": "ibeam", "dock": "ubuntu"}), th)
            got = {k: c[k] for k in ("window_buttons", "topbar", "radius", "icons", "dock", "dock_opacity", "variant",
                                     "terminal_cursor", "wallpaper", "terminal_opacity", "accent")}
            self.assertEqual(got, {"window_buttons": "gnome", "topbar": "floating", "radius": 12, "icons": "whitesur",
                                   "dock": "macos", "dock_opacity": 75, "variant": "dark", "terminal_cursor": "block",
                                   "wallpaper": "gen-orbit", "accent": "auto",
                                   "terminal_opacity": 100 if th == "catppuccin-latte" else 95}, th)

    def test_terminal_palette_dark_flavor_light_latte(self):  # C17
        from nebulix import config
        from nebulix.apply import render_all
        import tempfile
        for th in FLAVORS:
            with tempfile.TemporaryDirectory() as d:
                render_all(config.apply_theme(config.validate({}), th), Path(d), log=lambda *_: None)
                txt = (Path(d) / "terminal/nebulix.palette").read_text()
            sec = dict(re.findall(r"\[(Dark|Light)\]\nForeground=#\w+\nBackground=(#\w+)", txt))
            dark = OFFICIAL["mocha"]["crust"] if th == "catppuccin-latte" else OFFICIAL[FLAVORS[th]]["crust"]
            self.assertEqual({k: v.upper() for k, v in sec.items()}, {"Dark": dark, "Light": OFFICIAL["latte"]["base"]}, th)

    def test_ptyxis_name_by_family(self):  # C18
        from nebulix import config
        from nebulix.apply import render_all
        import tempfile
        want = {"nebulix": "Nebulix", "nebulix-light": "Nebulix", "macos-dark": "Nebulix macOS",
                "macos-light": "Nebulix macOS"} | {th: "Nebulix Catppuccin" for th in FLAVORS}
        for th, name in want.items():
            with tempfile.TemporaryDirectory() as d:
                render_all(config.apply_theme(config.validate({}), th), Path(d), log=lambda *_: None)
                txt = (Path(d) / "terminal/nebulix.palette").read_text()
            self.assertEqual(txt.splitlines()[1], f"Name={name}", th)

    def test_vscode_labels_and_uitheme(self):  # C19
        from nebulix import config
        from nebulix.apply import render_all
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            render_all(config.validate({}), Path(d), log=lambda *_: None)
            pkg = json.loads((Path(d) / "vscode/nebulix-theme/package.json").read_text())
            files = {p.name for p in (Path(d) / "vscode/nebulix-theme/themes").iterdir()}
        got = {e["label"]: (e["uiTheme"], e["path"]) for e in pkg["contributes"]["themes"]}
        for th, label, ui in (("catppuccin-mocha", "Nebulix Catppuccin Mocha", "vs-dark"),
                              ("catppuccin-macchiato", "Nebulix Catppuccin Macchiato", "vs-dark"),
                              ("catppuccin-frappe", "Nebulix Catppuccin Frappé", "vs-dark"),
                              ("catppuccin-latte", "Nebulix Catppuccin Latte", "vs")):
            self.assertEqual(got.get(label), (ui, f"./themes/{th}.json"), label)
            self.assertIn(f"{th}.json", files)

    def test_icons_overlay_auto_in_catppuccin(self):  # C20
        from nebulix import icons
        for th in FLAVORS:
            self.assertTrue(icons.uses_overlay(th, "auto"), th)
            self.assertFalse(icons.uses_overlay(th, "conjunto"), th)


class TestCatppuccinApply(Sandbox):
    def test_generated_wallpaper_uses_family_palette(self):  # C16
        from nebulix import config
        from nebulix.apply import apply
        svgs = []
        with mock.patch("nebulix.wallpapers.rasterize", lambda svg, dest: (svgs.append(svg), Path(dest).write_bytes(b"png"))):
            cfg = config.validate({**config.apply_theme(config.validate({}), "catppuccin-frappe"), "accent": "peach"})
            apply(cfg, log=lambda *_: None, only=["wallpaper"])
            self.assertEqual(len(svgs), 1)
            up = svgs[0].upper()
            self.assertIn("#303446", up)
            self.assertIn("#EF9F76", up)
            self.assertNotIn(NEBULIX_BG, up)
            svgs.clear()
            cfg = config.validate({**config.apply_theme(config.validate({}), "catppuccin-latte"), "accent": "peach"})
            apply(cfg, log=lambda *_: None, only=["wallpaper"])
            up = svgs[0].upper()
            self.assertIn(OFFICIAL["mocha"]["base"], up)  # Latte draws its wallpaper with Mocha (wallpaper_from)
            self.assertIn(OFFICIAL["mocha"]["crust"], up)
            r, g, b = (int(OFFICIAL["latte"]["peach"][i:i + 2], 16) / 255 for i in (1, 3, 5))
            self.assertIn(f"0 0 0 0 {r:.3f}  0 0 0 0 {g:.3f}  0 0 0 0 {b:.3f}", svgs[0])  # the active accent: Latte's peach

    def test_undo_after_catppuccin_restores(self):  # C24
        from nebulix import config
        from nebulix.apply import apply
        from nebulix.restore import restore
        PT = "org.gnome.Ptyxis"
        start = {f"{PT}|profile-uuids": "['abc']", f"{PT}|default-profile-uuid": "'abc'",
                 "org.gnome.desktop.background|picture-uri": "'file:///mine.png'"}
        (self.tmp / "state/gs.json").write_text(json.dumps(start))
        self.fake("dconf")  # logs every call: the profile is removed with `dconf reset -f`
        (self.home / ".config/Code/User").mkdir(parents=True)
        (self.home / ".config/Code/User/settings.json").write_text('{"workbench.colorTheme": "Mine"}')
        before_files = self.snapshot()
        cfg = config.validate({**config.apply_theme(config.validate({}), "catppuccin-latte"), "vscode_theme": "follow"})
        apply(cfg, log=lambda *_: None)
        self.assertNotEqual(self.gs(), start)
        self.assertEqual(self.profile_label(self.gs()), "'Nebulix Catppuccin'")  # AC 17: the profile is named by family
        restore("undo", log=lambda *_: None)
        gs = self.gs()
        for k, v in start.items():
            self.assertEqual(gs.get(k), v, k)
        prof = {k.split("|")[0].split("Profiles/")[1] for k in gs if k.startswith(f"{PT}.Profile:/")}
        self.assertEqual(len(prof), 1, prof)
        log = (self.tmp / "state/calls.log").read_text()
        self.assertIn(f"dconf reset -f /org/gnome/Ptyxis/Profiles/{prof.pop()}", log)
        rest = {k: v for k, v in gs.items() if k not in start and not k.startswith(f"{PT}.Profile:/")}
        self.assertTrue(all(v == "'default'" for v in rest.values()), rest)
        self.assertEqual(self.snapshot(), before_files)

    @staticmethod
    def profile_label(gs):
        return next(v for k, v in gs.items() if k.startswith("org.gnome.Ptyxis.Profile:/") and k.endswith("|label"))

    def test_cli_accepts_new_ids(self):  # C28
        from nebulix import cli, config
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["config", "set", "theme=catppuccin-frappe", "--no-apply"]), 0)
            self.assertEqual(config.load()["theme"], "catppuccin-frappe")
            self.assertEqual(cli.main(["config", "set", "theme=catppuccin", "--no-apply"]), 2)
        self.assertEqual(config.load()["theme"], "catppuccin-frappe")

    def test_cli_rejects_opacity_below_theme_minimum(self):  # C30
        from nebulix import cli, config
        for theme, opacity, minimum in (("catppuccin-latte", 80, 81), ("catppuccin-latte", 60, 81),
                                        ("catppuccin-macchiato", 71, 72), ("catppuccin-frappe", 76, 77)):
            with self.subTest(theme=theme, opacity=opacity):
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    self.assertEqual(cli.main(["config", "set", f"theme={theme}", f"terminal_opacity={opacity}", "--no-apply"]), 2)
                self.assertIn(f"terminal_opacity deve ser pelo menos {minimum} em {theme}", err.getvalue())
                self.assertNotIn("entre 70 e 100", err.getvalue())
                self.assertFalse((self.home / ".config/nebulix/config.toml").exists())
        for theme, minimum in (("catppuccin-latte", 81), ("catppuccin-macchiato", 72), ("catppuccin-frappe", 77)):
            with self.subTest(theme=theme, opacity=minimum):
                self.assertEqual(cli.main(["config", "set", f"theme={theme}", f"terminal_opacity={minimum}", "--no-apply"]), 0)
                self.assertEqual((config.load()["theme"], config.load()["terminal_opacity"]), (theme, minimum))

    def test_opacity_range_message_kept(self):  # C30
        from nebulix import config
        for theme, opacity in (("nebulix", 60), ("catppuccin-mocha", 60), ("catppuccin-latte", 101),
                               ("catppuccin-latte", "80"), ("catppuccin-latte", False)):
            with self.subTest(theme=theme, opacity=opacity), self.assertRaises(ValueError) as cm:
                config.validate({"theme": theme, "terminal_opacity": opacity})
            self.assertEqual(str(cm.exception), "terminal_opacity deve ser inteiro entre 70 e 100")

    def test_cli_help_lists_flavors(self):  # C28
        from nebulix import cli
        for theme in FLAVORS:
            self.assertIn(theme, cli.HELP)


class TestDocs(unittest.TestCase):
    def test_credits_lists_catppuccin(self):  # C25
        txt = (ROOT / "CREDITS.md").read_text()
        sec = txt[txt.index("Catppuccin"):][:600]
        self.assertIn("https://github.com/catppuccin/palette", sec)
        self.assertIn("MIT", sec)
        self.assertRegex(sec.lower(), r"não oficial|unofficial")

    @unittest.skipUnless((ROOT / "GLOSSARY.md").exists(), "GLOSSARY.md is a local file, not versioned")
    def test_glossary_terms(self):  # C26
        txt = (ROOT / "GLOSSARY.md").read_text()
        for term in ("Tema de paleta", "Família", "Sabor", "Par do tema"):
            self.assertRegex(txt, rf"\*\*{term}\*\*", term)
        par = re.search(r"\*\*Par do tema\*\*[^\n]*(?:\n(?!\*\*)[^\n]*)*", txt).group(0)
        self.assertIn("modo oposto", par)

    def test_readme_lists_catppuccin_and_latte_deviations(self):  # C27
        from nebulix import themes
        txt = (ROOT / "README.md").read_text()
        for th in FLAVORS:
            self.assertIn(f"`{th}`", txt)
        latte = themes.get("catppuccin-latte")
        for role, d in latte["deviations"].items():
            used = latte["base"][role].upper()
            self.assertRegex(txt.upper(), rf"`?{d['original']}`?\s*→\s*`?{used}`?", role)


if __name__ == "__main__":
    unittest.main()
