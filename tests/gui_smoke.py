# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds the settings window (run with a sandbox HOME!) and renders every page to a PNG. Needs a display."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Graphene, GLib, Gtk  # noqa: E402

from nebulix import config, gui, icons, themes  # noqa: E402

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
app = Adw.Application(application_id="io.github.nebulix.SmokeTest")


def pages(w):
    res = []

    def walk(x):
        if isinstance(x, Adw.PreferencesPage):
            res.append(x)
        c = x.get_first_child()
        while c:
            walk(c)
            c = c.get_next_sibling()
    walk(w)
    return res


def shot(win, name):
    w, h = win.get_width(), win.get_height()
    snap = Gtk.Snapshot()
    Gtk.WidgetPaintable.new(win).snapshot(snap, w, h)
    node = snap.to_node()
    if node is None:  # nothing drawn yet: skip the PNG instead of raising inside the timer
        print("aviso: sem conteúdo para", name, file=sys.stderr)
        return
    tex = win.get_native().get_renderer().render_texture(node, Graphene.Rect().init(0, 0, w, h))
    tex.save_to_png(str(out / f"{name}.png"))


failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)
        print("FALHOU:", msg, file=sys.stderr)


def widgets(root):
    yield root
    c = root.get_first_child()
    while c:
        yield from widgets(c)
        c = c.get_next_sibling()


def strings(row):
    m = row.get_model()
    return [m.get_string(i) for i in range(m.get_n_items())]


def check_icons_page(win):
    """The icons page: the five sets, the folders control, the preview and (set not installed) the download button."""
    check(strings(win.rows["icons"][0]) == list(gui.LABELS["icons"].values()), "seletor de conjuntos sem os rótulos de LABELS")
    check(strings(win.rows["icons"][0]) == ["Estilo macOS (WhiteSur, variante do tema)", "MacTahoe (estilo macOS recente)", "McMojave-circle (ícones redondos)",
                                            "Papirus (claro ou escuro, conforme o tema)", "Não alterar"], "rótulos dos 5 conjuntos")
    check(strings(win.rows["icon_folders"][0]) == list(gui.LABELS["icon_folders"].values()), "controle icon_folders sem os 3 rótulos")
    check(len([w for w in widgets(win) if isinstance(w, Gtk.Image) and w.get_tooltip_text() in gui.SettingsWindow.PREVIEW_ICONS]) == 8, "prévia sem 8 ícones")
    for mode in icons.SETS:
        win.cfg["icons"] = mode
        win._update_icons_view()
        want = not icons.has_theme(icons.base_name(win.cfg["theme"], mode, win.cfg["accent"]))
        check(win.dl_row.get_visible() == want, f"botão de baixar em {mode}: visível deveria ser {want}")
        if want:
            check(win.dl_btn.get_label() == f"Baixar (~{icons.SETS[mode]['size_mb']} MB)", f"rótulo do botão em {mode}: {win.dl_btn.get_label()}")
    for mode in ("papirus", "keep"):
        win.cfg["icons"] = mode
        win._update_icons_view()
        check(not win.dl_row.get_visible(), f"botão de baixar não deve aparecer em {mode}")
    win.cfg["icons"] = "whitesur"
    win._update_icons_view()


# the theme names of AC 20, with the descriptions the two Nebulix labels already carried in 0.5.0
THEME_ORDER = ["Nebulix (roxo escuro)", "Nebulix Light (roxo claro)", "macOS Dark", "macOS Light", "Catppuccin Mocha", "Catppuccin Macchiato",
               "Catppuccin Frappé", "Catppuccin Latte"]
FLAVORS = ("catppuccin-mocha", "catppuccin-macchiato", "catppuccin-frappe", "catppuccin-latte")


def choose(win, theme):
    """What the theme combo does, minus saving and applying to the session (win.set would do both)."""
    win.cfg = config.apply_theme(win.cfg, theme)
    win._sync()


def inside(win, widget):
    """Drawn, at full swatch size and entirely within the window."""
    ok, r = widget.compute_bounds(win)
    return (ok and widget.get_mapped() and r.get_width() >= 26 and r.get_height() >= 26 and r.get_x() >= 0 and r.get_y() >= 0
            and r.get_x() + r.get_width() <= win.get_width() and r.get_y() + r.get_height() <= win.get_height())


def laid_out(widgets_):
    """Waits up to 20 ticks for new widgets to get a size: the compositor may hold back frames (and so layout) for a
    while. Use with `yield from`; the checks that follow still judge whatever is on screen."""
    for _ in range(20):
        yield
        if all(w.get_width() > 0 for w in widgets_):
            return


def report(before, line):
    """Prints a check's "ok:" line only when nothing failed since `before`."""
    if len(failures) == before:
        print("ok:", line, flush=True)


def theme_checks(win, look):
    """C21, C22, C23 and C31. Each `yield` lets the window lay itself out before the next look at it."""
    original = dict(win.cfg)
    win.set_visible_page(look)
    variant, wallpaper = win.rows["variant"][0], win.rows["wallpaper"]
    opacity = win.rows["terminal_opacity"][0].get_adjustment()

    n = len(failures)
    got = strings(win.rows["theme"][0])
    check(got == THEME_ORDER, f"seletor de tema: {got}")
    report(n, "seletor de tema na ordem dos 8 temas")

    n = len(failures)
    for th in FLAVORS:
        choose(win, "nebulix")
        check(variant.get_visible(), "nebulix deveria mostrar o seletor de variante antes do sabor")
        choose(win, th)
        yield from laid_out(win._swatches.values())
        check(not variant.get_visible(), f"{th}: seletor de variante visível")
        swatches = list(win._swatches.values())
        check([b.get_tooltip_text() for b in swatches] == list(themes.accent_names(th)) and len(swatches) == 14,
              f"{th}: {len(swatches)} destaques")
        cut = [b.get_tooltip_text() for b in swatches if not inside(win, b)]
        check(not cut, f"{th}: destaques cortados ou fora da janela: {cut}")
        row, opts = wallpaper
        check(opts[row.get_selected()] == "gen-orbit", f"{th}: wallpaper mostra {opts[row.get_selected()]}")
        shot(win, f"look-{th}")
    report(n, "catppuccin esconde a variante, mostra 14 destaques inteiros e gen-orbit")

    n = len(failures)
    choose(win, "nebulix")
    yield
    check(variant.get_visible() and variant.get_mapped(), "nebulix não mostra o seletor de variante de novo")
    report(n, "nebulix mostra a variante de novo")

    n = len(failures)
    for th, lo in (("catppuccin-latte", 81), ("nebulix", 70)):
        choose(win, th)
        yield from laid_out(win._swatches.values())
        got = (opacity.get_lower(), opacity.get_upper())
        check(got == (lo, 100), f"{th}: opacidade do terminal vai de {got[0]:g} a {got[1]:g}")
    report(n, "opacidade do terminal começa no mínimo do tema")

    win.cfg = original
    win._sync()


def go(a):
    win = gui.SettingsWindow(a)
    win.set_default_size(720, 900)
    win.present()
    try:
        check_icons_page(win)
    except Exception as e:
        check(False, f"check_icons_page: {e!r}")
    pl = pages(win)
    state = {"i": 0}
    checks = theme_checks(win, pl[0])

    def step():
        try:
            if state["i"] == 0 and next(checks, StopIteration) is not StopIteration:
                return True
            i = state["i"]
            if i > 0:
                shot(win, f"page{i}-{pl[i-1].get_title()}")
            if i >= len(pl):
                a.quit()
                return False
            win.set_visible_page(pl[i])
            state["i"] += 1
            return True
        except Exception as e:  # never leave the app running: record it and quit
            check(False, f"erro no passo da captura: {e!r}")
            a.quit()
            return False
    GLib.timeout_add(1000, step)


app.connect("activate", go)
app.run(None)
sys.exit(1 if failures else 0)
