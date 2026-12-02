"""Take the user guide's screenshots from the demo project.

    <defo-alerts env>/bin/python -m tools.docs.capture --demo ~/spatial_risk_scratch/docs/demo \\
        --lang {en,es,fr,pt} [--only id,...] [--port 8932] [--data-dir DIR] [--out DIR] [--headed]

``--demo`` is the demo ``tools/docs/demo_project.py`` built: its project folder
(``.../martinique``) or the data directory holding it. It is only read:
:func:`copy_demo` copies it into ``--data-dir`` (default
``~/spatial_risk_scratch/docs/capture``, wiped first; a folder this script did
not make is refused) and rewrites the manifest's paths to the copy, so the
app runs on the copy.

Every ``.. shot: <id> | ...`` comment of ``doc/en.rst`` has an entry in
:data:`SHOTS` (:func:`check_shots`), run in that order on one app server: each
one reaches its state through the UI (state the demo does not hold, such as a
second project, is made in the copy through the UI, or a dialog is filled and
cancelled), checks the UI language (:func:`assert_language`), crops what its
comment describes and writes ``doc/<lang>/img/<id>.png`` (1440x900 window,
light theme, an optimized PNG under 600 KB). ``--only`` runs the listed shots
alone. A failed shot is logged with a traceback and a screenshot in
``<data-dir>/_capture/`` and the run goes on; the exit code is 1 when one failed.

Labels are read from ``gui/messages/<locale>`` of ``--lang`` and the language
is picked in the app's own selector, so the same run works in every language.
``~/.sepal-ui-config`` (theme, language) is restored at the end.
"""

import argparse
import json
import os
import re
import shutil
import sys
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from PIL import Image

try:
    from tools.docs import demo_project as demo
    from tools.docs import walklib as w
    from tools.docs.check_docs import LANGS
except ImportError:  # run as a script
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.docs import demo_project as demo
    from tools.docs import walklib as w
    from tools.docs.check_docs import LANGS

REPO = Path(__file__).resolve().parents[2]
MESSAGES = REPO / "gui" / "messages"
PROJECT = "martinique"
VIEWPORT = {"width": 1440, "height": 900}
#: Marks a data directory this script made, so a later run may wipe it.
MARKER = ".spatial-risk-docs-capture"
#: How a path under the capturing user's home is shown (the guide is public):
#: the data dir as the app's default on SEPAL, any other home path under SEPAL's home.
SEPAL_HOME = "/home/sepal-user"
SEPAL_DATA = SEPAL_HOME + "/module_results/spatial_risk_module"


@dataclass
class Run:
    lang: str = "en"
    data: Path = Path.home() / "spatial_risk_scratch" / "docs" / "capture"
    out: Path = REPO / "doc" / "en" / "img"
    port: int = 8932
    done: dict = field(default_factory=dict)
    #: The project open in the app (None after a fresh load).
    open: object = None
    #: (x, y, levels) the main map was zoomed in by (``map_home`` undoes them).
    zoomed: list = field(default_factory=list)


RUN = Run()


# ---------------------------------------------------------------- files
def copy_demo(src: Path, data_dir: Path) -> Path:
    """Copy the demo project into ``data_dir`` and return the copy's folder.

    The manifest's absolute paths are rewritten to the copy (the app would
    otherwise read, and write, the demo). ``data_dir`` is wiped first when an
    earlier run made it; any other non-empty folder is refused, and so is one
    overlapping the demo."""
    src = Path(src).expanduser().resolve()
    project = src if (src / f"{src.name}_project.json").is_file() else src / PROJECT
    if not (project / f"{project.name}_project.json").is_file():
        raise FileNotFoundError(f"no demo project in {src}")
    data_dir = Path(data_dir).expanduser().resolve()
    root = project.parent
    if (
        data_dir in (root, project)
        or root in data_dir.parents
        or data_dir in root.parents
    ):
        raise ValueError(f"{data_dir} overlaps the demo {root}")
    if data_dir.exists() and any(data_dir.iterdir()):
        if not (data_dir / MARKER).is_file():
            raise ValueError(f"{data_dir} is not empty and was not made by capture.py")
        shutil.rmtree(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / MARKER).write_text(
        "made by tools/docs/capture.py; wiped by its next run\n", encoding="utf-8"
    )
    dst = data_dir / project.name
    shutil.copytree(project, dst)
    man = dst / f"{project.name}_project.json"
    man.write_text(
        man.read_text(encoding="utf-8").replace(str(project), str(dst)),
        encoding="utf-8",
    )
    assert str(root) not in man.read_text(
        encoding="utf-8"
    ), "the copy's manifest still points at the demo"
    return dst


def optimize_png(path: Path, limit: int = 590 * 1024) -> None:
    """Rewrite ``path`` smaller with the same size: zlib at its best, then a
    256-colour palette while it is over ``limit`` (the docs checker's 600 KB)."""
    with Image.open(path) as img:
        rgb = img.convert("RGB")
    rgb.save(path, optimize=True)
    if path.stat().st_size > limit:
        rgb.quantize(
            colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
        ).save(path, optimize=True)
    if path.stat().st_size > limit:
        rgb.quantize(colors=64, method=Image.Quantize.MEDIANCUT).save(
            path, optimize=True
        )


def shot_ids(rst: Path = REPO / "doc" / "en.rst") -> list:
    """The ``.. shot: <id> | ...`` ids of the English guide, in order."""
    return re.findall(
        r"^\.\. shot: *([\w-]+) *\|", rst.read_text(encoding="utf-8"), re.MULTILINE
    )


def check_shots() -> None:
    """Every shot of ``doc/en.rst`` has a function in :data:`SHOTS`, and only those."""
    ids = set(shot_ids())
    missing, extra = sorted(ids - set(SHOTS)), sorted(set(SHOTS) - ids)
    if missing or extra:
        raise AssertionError(
            f"SHOTS and doc/en.rst differ: missing {missing}, not in the guide {extra}"
        )


# ---------------------------------------------------------------- language
#: pysepal's catalogue (the AOI selector's labels) for each guide language.
PYSEPAL_LANGS = {"en": "en", "es": "es", "fr": "fr", "pt": "pt-PT"}


def _pysepal_messages() -> Path:
    """pysepal's ``message`` folder in the app's env (not this interpreter's)."""
    prefix = Path(os.environ.get("MAMBA_ROOT_PREFIX", Path.home() / "micromamba"))
    found = sorted(
        (prefix / "envs" / w.APP_ENV).glob("lib/python*/site-packages/pysepal/message")
    )
    if not found:
        raise FileNotFoundError(f"pysepal's catalogue in the {w.APP_ENV} env")
    return found[-1]


def PT(dotted: str) -> str:
    """pysepal's text of ``dotted`` (``aoi_sel.method``) in the run's language,
    English where pysepal has none (as pysepal shows it)."""
    for code in (PYSEPAL_LANGS[RUN.lang], "en"):
        for path in sorted((_pysepal_messages() / code).glob("*.json")):
            node = json.loads(path.read_text(encoding="utf-8"))
            for part in dotted.split("."):
                node = node.get(part) if isinstance(node, dict) else None
            if isinstance(node, str) and node:
                return node
    raise KeyError(f"pysepal {RUN.lang}: {dotted}")


def T(dotted: str, **fmt) -> str:
    """The app's text of ``dotted`` in the run's language (``walklib.t``)."""
    return w.t(dotted, **fmt)


def RX(dotted: str, **fmt) -> re.Pattern:
    """A pattern for an app text whose missing ``{placeholders}`` match anything."""
    return w.t_rx(dotted, **fmt)


def EXACT(dotted: str, **fmt) -> re.Pattern:
    """The whole text of ``dotted`` (buttons are upper-cased by CSS: any case)."""
    return re.compile(rf"^\s*{RX(dotted, **fmt).pattern}\s*$", re.I)


def assert_language(page) -> None:
    """Fail unless the app shows the run's language: the Workflow panel's
    title is its catalogue text, and the step strip's tooltips start with a
    step label of that catalogue (out of English, so does every text read)."""
    title = (
        page.locator(f"{w.RIGHT} .sepal-mapapp__app-title").first.inner_text().strip()
    )
    steps = [
        s.split(" · ")[0].strip()
        for s in page.evaluate(
            "() => [...document.querySelectorAll('.right-panel [title]')].map(e => e.title)"
        )
        if " · " in s
    ][:9]
    labels = {
        T(f"workflow.{k}")
        for k in (
            "tab_aoi",
            "tab_variables",
            "tab_process",
            "tab_postprocess",
            "tab_dataset",
            "tab_sampling",
            "tab_train",
            "tab_inference",
            "tab_evaluation",
        )
    }
    wrong = [s for s in steps if s not in labels]
    if title != T("app.panel_workflow_title") or not steps or wrong:
        raise AssertionError(
            f"the app is not in {RUN.lang!r}: Workflow panel {title!r}, steps {steps[:3]!r}…"
        )


# ---------------------------------------------------------------- page helpers
def wait(page, ms):
    page.wait_for_timeout(ms)


def _visible_count(page, selector) -> int:
    return page.evaluate(
        """s => [...document.querySelectorAll(s)].filter(e => {
        const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
        return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.opacity !== '0'; }).length""",
        selector,
    )


def unfocus(page):
    """No focus ring: blur the focused element and drop Vuetify's focused look
    (a select keeps it after a pick)."""
    page.evaluate(
        """() => {
        if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
        for (const e of document.querySelectorAll('.v-input--is-focused')) {
            e.classList.remove('v-input--is-focused');
            e.querySelectorAll('.primary--text').forEach(x => x.classList.remove('primary--text'));
        } }"""
    )


def quiet(page, timeout=20.0, keep_tooltip=False):
    """Nothing in the way: the pointer off the UI, no focus ring, the toasts
    gone (waited out, then closed) and no tooltip (unless ``keep_tooltip``)."""
    if not keep_tooltip:
        page.mouse.move(VIEWPORT["width"] - 3, VIEWPORT["height"] // 2)
    unfocus(page)
    toast = ".sepal-toast, .toast-alert, .v-snack__wrapper"
    t0 = time.time()
    while time.time() - t0 < timeout and _visible_count(page, toast):
        wait(page, 400)
    for b in page.locator(f":is({toast}) button:visible").all():
        try:
            b.click(timeout=1000)
        except Exception:  # noqa: BLE001 - gone already
            pass
    t0 = time.time()
    while (
        not keep_tooltip
        and time.time() - t0 < 5
        and _visible_count(page, ".v-tooltip__content.menuable__content__active")
    ):
        wait(page, 300)
    wait(page, 400)


def boxes(page, selector) -> list:
    """The boxes ``[x, y, w, h]`` of the visible elements matching ``selector``."""
    return page.evaluate(
        """s => [...document.querySelectorAll(s)].map(e => e.getBoundingClientRect())
        .filter(r => r.width > 0 && r.height > 0).map(r => [r.x, r.y, r.width, r.height])""",
        selector,
    )


def box(page, selector, last=False) -> list:
    found = boxes(page, selector)
    if not found:
        raise AssertionError(f"nothing visible matches {selector}")
    return found[-1] if last else found[0]


def union(*bs) -> list:
    bs = [b for b in bs if b]
    x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
    x1, y1 = max(b[0] + b[2] for b in bs), max(b[1] + b[3] for b in bs)
    return [x0, y0, x1 - x0, y1 - y0]


def content_bottom(page, selector) -> float:
    """The bottom of the visible content inside ``selector``: a panel is as
    tall as the window, its content is not."""
    return page.evaluate(
        """s => { const p = [...document.querySelectorAll(s)].find(e => {
            const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
        if (!p) return null;
        const top = p.getBoundingClientRect().top; let bottom = top;
        for (const e of p.querySelectorAll('*')) {
            if (!e.children.length || e.matches('button, .v-input, .v-chip, hr')) {
                const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
                if (r.width > 0 && r.height > 0 && r.height < 600 && cs.visibility !== 'hidden')
                    bottom = Math.max(bottom, r.bottom);
            }
        }
        return bottom; }""",
        selector,
    )


def panel_box(page, pad_bottom=16) -> list:
    """The Workflow panel, from its top down to its content."""
    b = box(page, w.RIGHT)
    bottom = min(content_bottom(page, w.RIGHT) + pad_bottom, b[1] + b[3])
    return [b[0], b[1], b[2], bottom - b[1]]


def map_box(page) -> list:
    """The main map: right of the rail, left of the Workflow panel."""
    rail, panel = box(page, ".sepal-mapapp__drawer"), box(page, w.RIGHT)
    return [
        rail[0] + rail[2],
        0,
        panel[0] - rail[0] - rail[2],
        page.viewport_size["height"],
    ]


def map_and_panel(page) -> list:
    """The window right of the rail: the main map and the Workflow panel."""
    rail = box(page, ".sepal-mapapp__drawer")
    return [
        rail[0] + rail[2],
        0,
        page.viewport_size["width"] - rail[0] - rail[2],
        page.viewport_size["height"],
    ]


def modal_box(page) -> list:
    """The dialog's card, cut to the dialog (a card taller than the dialog scrolls inside it)."""
    x, y, wd, h = box(page, f"{w.MODAL} .v-card", last=True)
    dx, dy, dw, dh = box(page, w.MODAL, last=True)
    top, bottom = max(y, dy), min(y + h, dy + dh)
    return [x, top, wd, bottom - top]


def rail_box(page) -> list:
    return box(page, w.RAIL_DIALOG)


def tall(page, height):
    """A taller window (same width, so the same layout) for a dialog or panel
    that would scroll in 900 px."""
    page.set_viewport_size({"width": VIEWPORT["width"], "height": int(height)})
    wait(page, 1200)


def normal(page):
    if page.viewport_size != VIEWPORT:
        page.set_viewport_size(VIEWPORT)
        wait(page, 800)


def fit_modal(page):
    """The window as tall as the open dialog needs (it scrolls inside otherwise)."""
    need = page.evaluate(
        """s => { const d = [...document.querySelectorAll(s)].pop();
        if (!d) return 0; let h = d.scrollHeight;
        for (const e of d.querySelectorAll('*')) if (e.scrollHeight > e.clientHeight + 2
            && ['auto', 'scroll'].includes(getComputedStyle(e).overflowY)) h += e.scrollHeight - e.clientHeight;
        return h; }""",
        w.MODAL,
    )
    if need > page.viewport_size["height"] - 80:
        tall(page, need + 140)


def fit_panel(page):
    """The window as tall as the Workflow panel's content needs."""
    need = page.evaluate(
        """() => { const b = document.querySelector('.right-panel .sepal-right-panel__body');
        return b ? b.scrollHeight + b.getBoundingClientRect().top : 0; }"""
    )
    if need > page.viewport_size["height"]:
        tall(page, need + 24)


_MASK_HOME = """([data, sdata, home, sepal]) => {
  let n = 0;
  const fix = s => s.split(data).join(sdata).split(home).join(sepal);
  for (const el of document.querySelectorAll('input, textarea'))
    if (el.value.includes(home)) { el.value = fix(el.value); n++; }
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let t; (t = walk.nextNode());)
    if (t.nodeValue.includes(home)) { t.nodeValue = fix(t.nodeValue); n++; }
  for (const el of document.querySelectorAll('[title]'))
    if (el.title.includes(home)) { el.title = fix(el.title); n++; }
  return n;
}"""


def save(page, shot_id, clip=None, pad=0):
    """Check the language, take the window (or ``clip`` grown by ``pad``,
    kept inside the window) and write the optimized PNG. A path under the
    capturing user's home reads as SEPAL's (``/home/sepal-user``): the guide
    is public."""
    assert_language(page)
    if page.evaluate(
        _MASK_HOME, [str(RUN.data), SEPAL_DATA, str(Path.home()), SEPAL_HOME]
    ):
        w.log(f"shot {shot_id}: home path shown as {SEPAL_HOME}")
    RUN.out.mkdir(parents=True, exist_ok=True)
    path = RUN.out / f"{shot_id}.png"
    kw = {}
    if clip:
        vw, vh = page.viewport_size["width"], page.viewport_size["height"]
        x0, y0 = max(0, clip[0] - pad), max(0, clip[1] - pad)
        x1, y1 = min(vw, clip[0] + clip[2] + pad), min(vh, clip[1] + clip[3] + pad)
        kw["clip"] = {
            "x": round(x0),
            "y": round(y0),
            "width": round(x1 - x0),
            "height": round(y1 - y0),
        }
    page.screenshot(path=str(path), **kw)
    optimize_png(path)
    w.log(f"shot {shot_id}: {path} ({path.stat().st_size // 1024} KB)")


def modal_shot(page, shot_id, keep_tooltip=False):
    fit_modal(page)
    quiet(page, keep_tooltip=keep_tooltip)
    save(page, shot_id, modal_box(page))


def rail_shot(page, shot_id):
    quiet(page)
    save(page, shot_id, rail_box(page))


def panel_shot(page, shot_id):
    fit_panel(page)
    quiet(page)
    save(page, shot_id, panel_box(page))


def btn(page, dotted, scope="body", **fmt):
    """The visible button reading catalogue text ``dotted``."""
    return w.button(page, EXACT(dotted, **fmt), scope)


def close_menus(page):
    """Close open select menus: a click on the dialog's title (Escape does not
    always reach them), else Escape."""
    for _ in range(3):
        if not _visible_count(page, f"{w.MENU}:not(.v-tooltip__content)"):
            return
        title = page.locator(f"{w.MODAL} .v-card__title")
        if title.count() and title.first.is_visible():
            title.first.click(position={"x": 5, "y": 5})
        else:
            page.keyboard.press("Escape")
        wait(page, 500)


def close_modal(page):
    """Close the open dialog without saving: its Cancel or Close button, else Escape."""
    close_menus(page)
    for _ in range(4):
        if not w.modal_open(page):
            return
        for key in ("common.cancel", "common.close"):
            b = btn(page, key, w.MODAL)
            if b.count():
                try:
                    b.click(timeout=5000)
                    break
                except Exception:  # noqa: BLE001 - hidden or covered: Escape below
                    pass
        else:
            page.keyboard.press("Escape")
        wait(page, 900)
    if w.modal_open(page):
        raise AssertionError(f"the dialog does not close: {w.modal_text(page)[:200]}")


def reset(page):
    """No menu or dialog open (what an earlier shot may leave), the window 1440x900."""
    close_menus(page)
    close_modal(page)
    w.close_rail_dialog(page)
    normal(page)


def step(page, key, wait_ms=2500):
    """The Workflow step ``key`` (``tab_variables``), nothing open over it."""
    reset(page)
    w.goto_step(page, f"workflow.{key}", wait_ms)


def open_new(page, key):
    """The panel's New … button (catalogue key ``key``), then its dialog."""
    w.button(page, RX(key), w.RIGHT).click()
    w.wait_for(lambda: w.modal_open(page), 15, f"the {T(key)} dialog")
    wait(page, 900)


def action(page, row, dotted, extra=None, scope=w.RIGHT):
    """Click the action ``dotted`` (``action_open``…) of the list row ``row``."""
    w.row_action(
        page, row, T(f"widgets.product_table.{dotted}"), extra=extra, scope=scope
    ).click()


def map_ready(page, timeout=180):
    """The main map drawn: no tile loading, every tile image decoded and no
    loading spinner over the map."""

    def ready():
        return page.evaluate(
            """() => {
            const m = document.querySelector('.leaflet-container');
            if (!m || m.querySelector('.leaflet-tile-loading')) return false;
            const imgs = [...m.querySelectorAll('img.leaflet-tile')];
            if (!imgs.every(i => i.complete)) return false;
            const spin = [...document.querySelectorAll('.v-progress-circular, .sepal-map-loading, .leaflet-control .mdi-loading')]
                .filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && m.contains(e); });
            return spin.length === 0;
        }"""
        )

    w.wait_for(ready, timeout, "the map tiles drawn")
    wait(page, 2500)
    w.wait_for(ready, timeout, "the map tiles drawn")


def tab(page, dotted, scope=w.MODAL):
    """Open the tab reading catalogue text ``dotted`` in ``scope``."""
    t = page.locator(
        f"{scope} .v-tab", has_text=re.compile(rf"^\s*{re.escape(T(dotted))}\s*$", re.I)
    ).last
    w.wait_for(lambda: t.count() and t.is_visible(), 30, f"the {T(dotted)} tab")
    t.click()
    wait(page, 1500)


def map_state(page, row, on, extra=None, scope=w.RIGHT):
    """Show (``on``) or hide the list row ``row`` on the main map; the row's
    toggle reads the other action once done, then the tiles are drawn."""
    want, other = (
        ("action_map_off", "action_map_on")
        if on
        else ("action_map_on", "action_map_off")
    )
    r = w.row(page, row, extra, scope)
    assert r is not None, f"no row {row} {extra or ''}"
    if r.locator(f'button[aria-label="{T("widgets.product_table." + want)}"]').count():
        return
    action(page, row, other, extra, scope)
    w.wait_for(
        lambda: w.row(page, row, extra, scope)
        .locator(f'button[aria-label="{T("widgets.product_table." + want)}"]')
        .count(),
        60,
        f"{row} {'on' if on else 'off'} the map",
    )
    if on:
        map_ready(page)


def pick_file(page, path: Path, scope=w.MODAL):
    """pysepal's file picker (its button with the magnifier): walk from
    $HOME down to ``path``."""
    # two kinds: a magnifier icon button, or the "Select … file" button (class pysepal-file-input-btn)
    page.locator(
        f"{scope} button:is(.pysepal-file-input-btn, :has(i.mdi-magnify))"
    ).last.click()
    wait(page, 1500)
    for name in Path(path).relative_to(Path.home()).parts:
        item = page.locator(
            f"{w.MENU} .v-list-item",
            has=page.locator(
                ".v-list-item__title",
                has_text=re.compile(rf"^\s*{re.escape(name)}\s*$"),
            ),
        ).first
        w.wait_for(lambda: item.count(), 30, f"{name} in the file picker")
        item.scroll_into_view_if_needed()
        item.click()
        wait(page, 1200)
    w.wait_for(
        lambda: not page.locator(w.MENU).count()
        or not page.locator(w.MENU).last.is_visible(),
        15,
        "the file picker closed",
    )
    wait(page, 1500)


def inputs_dir() -> Path:
    """Files a user would bring (a concessions mask, an elevation raster, a
    risk map made elsewhere), copied from the demo into the capture's data dir."""
    d = RUN.data / "my_files"
    if not d.is_dir():
        d.mkdir()
        p = RUN.data / PROJECT
        shutil.copy2(p / "data_raw" / "protected_area.tif", d / "concessions.tif")
        shutil.copy2(p / "data_raw" / "altitude.tif", d / "elevation.tif")
        shutil.copy2(
            p / "far_glm" / "glm_v1__validation__forest_tmf_2010" / "validation.tif",
            d / "risk_map_qgis.tif",
        )
    return d


# ---------------------------------------------------------------- app states
#: The capture's extra projects (Manage projects and the Continue card show three).
SIDE_PROJECTS = ("guadeloupe", "saint_lucia")


def launch(page):
    """Load the app afresh in the run's language (no project open)."""
    normal(page)
    page.goto(f"http://127.0.0.1:{RUN.port}/", wait_until="load", timeout=180000)
    w.wait_for(
        lambda: w.rail_dialog_visible(page) and page.locator(w.RIGHT).count(),
        300,
        "the app",
    )
    wait(page, 2000)
    if RUN.lang != "en":
        w.set_language(page, LANGS[RUN.lang])
        w.wait_for(
            lambda: page.locator(f"{w.RIGHT} .sepal-mapapp__app-title")
            .first.inner_text()
            .strip()
            == T("app.panel_workflow_title"),
            30,
            f"the app in {RUN.lang}",
        )
    RUN.open = None
    RUN.zoomed.clear()


def ensure_open(page, name=PROJECT):
    """``name`` open (through Manage projects → Load), nothing over it."""
    reset(page)
    if getattr(RUN, "open", None) != name:
        w.load_project(page, name)
        RUN.open = name
        quiet(page)
    w.close_rail_dialog(page)


def project_file(name) -> Path:
    return RUN.data / name / f"{name}_project.json"


def backdate_sides():
    """The extra projects older than the demo, so the Continue card offers the demo."""
    demo = project_file(PROJECT).stat().st_mtime
    for i, name in enumerate(SIDE_PROJECTS):
        if project_file(name).is_file():
            stamp = demo - 86400 * (i + 1)
            os.utime(project_file(name), (stamp, stamp))


def new_project_form(page, name):
    w.open_rail(page, 1)
    w.button(
        page,
        RX("project.button_new_project")
        if not RUN.open
        else EXACT("project.button_new"),
        w.RAIL_DIALOG,
    ).click()
    wait(page, 900)
    if T("project.dialog_discard_title") in w.modal_text(
        page
    ):  # the open project has unsaved changes
        page.locator(f"{w.MODAL} {w.ENTER_BUTTON}").locator("visible=true").last.click()
    field_ = page.locator(
        f'{w.MODAL} .v-text-field:has(label:text-is("{T("project.dialog_new_name_label")}")) input'
    )
    w.wait_for(
        lambda: field_.count() and field_.first.is_visible(), 15, "the New Project form"
    )
    field_.first.fill(name)
    wait(page, 900)


def create_project(page, name):
    """The New Project form submitted for ``name`` (then the demo is no longer open)."""
    w.click_when_enabled(
        page,
        page.locator(f"{w.MODAL} {w.ENTER_BUTTON}").locator("visible=true").last,
        15,
        "Create",
    )
    w.wait_for(lambda: not w.modal_open(page), 30, "the New Project form closed")
    wait(page, 1500)
    w.close_rail_dialog(page)
    RUN.open = name


def ensure_sides(page):
    for name in SIDE_PROJECTS:
        if not project_file(name).is_file():
            reset(page)
            new_project_form(page, name)
            create_project(page, name)
            w.save_project(page)
    backdate_sides()


# ---------------------------------------------------------------- shots: project
def shot_intro_project_new(page):
    """The New Project form over the Project dialog, a new name typed and
    Create enabled (the demo's own name is taken in the copy, so the form
    gets the first extra project's name); then created."""
    reset(page)
    new_project_form(page, SIDE_PROJECTS[0])
    create = page.locator(f"{w.MODAL} {w.ENTER_BUTTON}").locator("visible=true").last
    w.wait_for(lambda: create.is_enabled(), 15, "Create enabled")
    modal_shot(page, "intro-project-new")
    if project_file(SIDE_PROJECTS[0]).is_file():
        close_modal(page)
        return
    create_project(page, SIDE_PROJECTS[0])
    w.save_project(page)


def shot_intro_project_continue(page):
    """Right after the app starts, three saved projects, none open: the
    Continue card offers the demo."""
    ensure_sides(page)
    launch(page)
    w.wait_for(
        lambda: T("project.continue_title") in page.locator(w.RAIL_DIALOG).inner_text(),
        15,
        "Continue card",
    )
    w.wait_for(
        lambda: PROJECT in page.locator(w.RAIL_DIALOG).inner_text(),
        15,
        "the demo offered",
    )
    rail_shot(page, "intro-project-continue")


def shot_intro_project_open(page):
    """The Project dialog with the demo open and saved."""
    ensure_open(page)
    w.open_rail(page, 1)
    w.wait_for(
        lambda: T("project.chip_saved")
        in page.locator(w.RAIL_DIALOG).inner_text().split("\n"),
        15,
        "saved chip",
    )
    rail_shot(page, "intro-project-open")
    w.close_rail_dialog(page)


def shot_intro_project_manage(page):
    """Manage projects with the three projects, the demo selected (it is open)."""
    ensure_sides(page)
    ensure_open(page)
    w.open_rail(page, 1)
    w.button(page, EXACT("project.button_manage"), w.RAIL_DIALOG).click()
    w.wait_for(
        lambda: w.modal_open(page)
        and all(n in w.modal_text(page) for n in (PROJECT,) + SIDE_PROJECTS),
        30,
        "the three projects listed",
    )
    page.locator(w.MODAL).get_by_text(PROJECT).locator(
        "visible=true"
    ).first.click()  # select it
    wait(page, 1500)
    modal_shot(page, "intro-project-manage")
    close_modal(page)
    w.close_rail_dialog(page)


def shot_intro_summary_models(page):
    """The Project Summary dialog on its Trained models tab."""
    ensure_open(page)
    w.open_rail(page, 2)
    tab(page, "tiles.summary.tab_trained_models", w.RAIL_DIALOG)
    rail_shot(page, "intro-summary-models")
    w.close_rail_dialog(page)


def shot_intro_window(page):
    """The whole window: the demo on Harmonization, forest_tmf (2010) on the map with its legend."""
    ensure_open(page)
    step(page, "tab_process")
    map_state(page, "forest_tmf", True, "2010")
    w.wait_for(lambda: page.locator(".sepal-legend").count(), 30, "the legend")
    quiet(page)
    map_ready(page)
    save(page, "intro-window")
    map_state(page, "forest_tmf", False, "2010")


def shot_intro_workflow_header(page):
    """The top of the Workflow panel on Harmonization: the strip and the step row."""
    ensure_open(page)
    step(page, "tab_process")
    quiet(page)
    panel = box(page, w.RIGHT)
    jump = box(page, f"{w.RIGHT} .sr-step-jump")
    save(
        page,
        "intro-workflow-header",
        [panel[0], panel[1], panel[2], jump[1] + jump[3] + 14 - panel[1]],
    )


def shot_intro_task_log(page):
    """The Logger panel after a harmonization: forest_gfc_tc30_2020 (added and
    downloaded by variables-download) harmonized with its row's Harmonize icon."""
    ensure_added(page)
    step(page, "tab_process")
    name, year = ADDED[0]
    if T("widgets.product_table.status_pending") in w.row_text(page, name, year).split(
        "\n"
    ):
        w.row(page, name, year).locator(
            f'button[aria-label="{T("widgets.product_table.verb_harmonize")}"]'
        ).first.click()
        w.wait_status(
            page,
            name,
            T("widgets.product_table.status_ready").lower(),
            year,
            timeout=600,
        )
    page.locator("button:has(i.mdi-history)").last.click()
    w.wait_for(lambda: page.locator(".pill-log-header").count(), 15, "the Logger")
    wait(page, 1200)
    quiet(page)
    log = page.locator(".pill-log-header").first.evaluate_handle("e => e.parentElement")
    b = log.evaluate(
        "e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }"
    )
    save(page, "intro-task-log", b, pad=6)
    page.locator(".pill-log-header button").first.click()
    wait(page, 600)


# ---------------------------------------------------------------- shots: AOI
def shot_aoi_admin(page):
    """The AOI step of the demo (Country/Province = Martinique): its outline on the map."""
    ensure_open(page)
    step(page, "tab_aoi")
    quiet(page)
    map_ready(page)
    save(page, "aoi-admin", map_and_panel(page))


def shot_aoi_methods(page):
    """The AOI selection method list open (its menu shown at full height)."""
    ensure_open(page)
    step(page, "tab_aoi")
    page.locator(
        f'{w.RIGHT} .v-select:has(label:text-is("{PT("aoi_sel.method")}")) .v-select__slot'
    ).first.click()
    w.wait_for(lambda: page.locator(w.MENU).count(), 15, "the method list")
    page.evaluate(
        "s => { const m = [...document.querySelectorAll(s)].pop(); m.style.maxHeight = 'none'; }",
        w.MENU,
    )
    wait(page, 800)
    quiet(page)
    menu = box(page, w.MENU, last=True)
    panel = box(page, w.RIGHT)
    save(
        page,
        "aoi-methods",
        [panel[0], panel[1], panel[2], max(menu[1] + menu[3] + 16, 400) - panel[1]],
    )
    page.keyboard.press("Escape")
    wait(page, 600)


# ---------------------------------------------------------------- shots: variables
#: The variables the capture adds to the copy (Hansen forest cover, 30 % tree
#: cover): their rows read (name, year).
ADDED = (("forest_gfc_tc30", "2020"), ("forest_gfc_tc30", "2010"))


def fill_predefined(page, year):
    open_new(page, "tiles.variables.add_variable_button")
    w.select(
        page, T("vars.modal.predefined_variable_label"), T("vars.predefined.forest_gfc")
    )
    wait(page, 1500)
    w.fill(page, T("vars.modal.predefined_year_label"), year)
    w.wait_for(
        lambda: f"'forest_gfc_tc30_{year}'" in w.modal_text(page),
        30,
        "the name announced",
    )


def submit(page, what):
    """The open form's default button (Add, Create…), until it closes."""
    w.click_when_enabled(
        page,
        page.locator(f"{w.MODAL} {w.ENTER_BUTTON}").locator("visible=true").last,
        60,
        what,
    )
    w.wait_for(
        lambda: not w.modal_open(page),
        120,
        f"{what} done (dialog: {w.modal_text(page)[-300:]})",
    )
    wait(page, 1500)


def ensure_listed(page):
    """The ADDED variables in the Variables list (added, maybe not downloaded)."""
    ensure_open(page)
    step(page, "tab_variables")
    for name, year in ADDED:
        if w.row(page, name, year) is None:
            fill_predefined(page, year)
            submit(page, f"Add {name} {year}")


def downloads_done(page) -> bool:
    rows = w.list_rows(page)[1:]
    return not w.button(
        page, RX("tiles.variables.download_button"), w.RIGHT
    ).count() and all(T("widgets.product_table.status_ready") in r for r in rows)


def ensure_added(page):
    """The ADDED variables listed and downloaded."""
    ensure_listed(page)
    b = w.button(page, RX("tiles.variables.download_button"), w.RIGHT)
    if b.count():
        b.click()
        confirm_keep(page)
    w.wait_for(lambda: downloads_done(page), 900, "the downloads", poll=3)


def confirm_keep(page):
    wait(page, 1500)
    if w.modal_open(page):  # some files exist already: keep them
        w.button(page, RX("tiles.variables.confirm_overwrite_keep"), w.MODAL).click()
        wait(page, 1000)


def shot_use_case_variables(page):
    """The Variables step after the downloads, forest_tmf (2010) on the map. No crop."""
    ensure_open(page)
    step(page, "tab_variables")
    map_state(page, "forest_tmf", True, "2010")
    quiet(page)
    map_ready(page)
    save(page, "use-case-variables")
    map_state(page, "forest_tmf", False, "2010")


def shot_variables_remove(page):
    """The Remove variable? dialog of altitude; cancelled."""
    ensure_open(page)
    step(page, "tab_variables")
    action(page, "altitude", "action_delete")
    w.wait_for(
        lambda: T("tiles.variables.confirm_remove_title") in w.modal_text(page),
        15,
        "Remove variable?",
    )
    modal_shot(page, "variables-remove")
    close_modal(page)


def user_form(page, name, file_name, raster_type):
    open_new(page, "tiles.variables.add_variable_button")
    w.select(page, T("vars.modal.source_label"), T("vars.modal.source_user"))
    wait(page, 1000)
    w.fill(page, T("vars.modal.custom_name_label"), name)
    w.select(page, T("vars.modal.custom_type_label"), T("vars.modal.type_local_raster"))
    wait(page, 1000)
    pick_file(page, inputs_dir() / file_name)
    w.select(
        page,
        T("vars.modal.custom_raster_type_label"),
        T(f"common.raster_type.{raster_type}"),
    )
    wait(page, 1200)
    w.expand(page, T("vars.modal.display_toggle"))
    wait(page, 1500)


def shot_variables_add_custom(page):
    """A User variable: concessions, a local 0/1 GeoTIFF, categorical, its classes; cancelled."""
    ensure_open(page)
    step(page, "tab_variables")
    user_form(page, "concessions", "concessions.tif", "categorical")
    w.wait_for(
        lambda: T("legend.class.present") in w.modal_text(page),
        30,
        "the default classes",
    )
    modal_shot(page, "variables-add-custom")
    close_modal(page)


def shot_variables_vis_continuous(page):
    """A User variable, continuous, Viridis, stretched to its values; cancelled."""
    ensure_open(page)
    step(page, "tab_variables")
    user_form(page, "elevation", "elevation.tif", "continuous")
    w.select(page, T("vars.modal.ramp_label"), T("vars.modal.ramp_viridis"))
    w.button(page, RX("vars.modal.stretch"), w.MODAL).click()
    mn = w._input_box(page, T("vars.modal.range_min"), w.MODAL).locator("input").first
    w.wait_for(lambda: mn.input_value(), 120, "Min filled")
    wait(page, 1500)
    modal_shot(page, "variables-vis-continuous")
    close_modal(page)


def shot_variables_add_predefined(page):
    """The Add Variable form for Hansen forest cover 2020; then added (with its 2010 twin)."""
    ensure_open(page)
    step(page, "tab_variables")
    if w.row(page, *ADDED[0]) is None:
        fill_predefined(page, ADDED[0][1])
        modal_shot(page, "variables-add-predefined")
        submit(page, "Add forest_gfc_tc30_2020")
    else:  # added by an earlier run of this shot: the same form, cancelled
        fill_predefined(page, ADDED[0][1])
        modal_shot(page, "variables-add-predefined")
        close_modal(page)
    ensure_listed(page)


def shot_variables_list(page):
    """The Variables step with the two added variables still to download."""
    ensure_listed(page)
    w.wait_for(
        lambda: w.button(page, RX("tiles.variables.download_button"), w.RIGHT).count(),
        30,
        "Download N pending",
    )
    panel_shot(page, "variables-list")


def shot_variables_download(page):
    """The Variables step during the bulk download, with its task notification."""
    ensure_listed(page)
    b = w.button(page, RX("tiles.variables.download_button"), w.RIGHT)
    w.wait_for(lambda: b.count(), 30, "Download N pending")
    fit_panel(page)
    b.click()
    confirm_keep(page)
    running = T("widgets.product_table.status_running")
    # a small AOI downloads in seconds: catch the rows while they run, the toast if it is up already
    w.wait_for(
        lambda: any(running in r for r in w.list_rows(page)),
        120,
        "the downloads running",
        poll=0.2,
    )
    wait(page, 600)
    page.mouse.move(VIEWPORT["width"] // 3, 40)
    toasts = boxes(page, ".toast-alert")
    save(page, "variables-download", union(panel_box(page), *toasts))
    w.wait_for(lambda: downloads_done(page), 900, "the downloads", poll=3)
    normal(page)


# ---------------------------------------------------------------- shots: harmonization
def open_reference(page):
    step(page, "tab_process")
    page.locator(f"{w.RIGHT} .v-window-item--active").get_by_text(
        T("tiles.process.reference_label"), exact=True
    ).first.click()
    w.wait_for(
        lambda: T("tiles.process.reference_dialog_title") in w.modal_text(page),
        15,
        "the Reference dialog",
    )
    res = (
        w._input_box(page, T("tiles.process.resolution_label"), w.MODAL)
        .locator("input")
        .first
    )
    w.wait_for(lambda: res.input_value(), 60, "the resolution read")
    wait(page, 800)


def shot_use_case_reference(page):
    """The Reference & projection dialog as the demo set it; cancelled."""
    ensure_open(page)
    open_reference(page)
    modal_shot(page, "use-case-reference")
    close_modal(page)


def shot_harmonization_reference(page):
    """The Reference & projection dialog, EPSG suggested by the ⌖ icon, its
    tooltip shown; cancelled (the demo keeps its EPSG:5490)."""
    ensure_open(page)
    open_reference(page)
    epsg = w._input_box(page, T("tiles.process.epsg_label"), w.MODAL)
    before = epsg.locator("input").first.input_value()
    icon = epsg.locator(
        f'button[aria-label="{T("tiles.process.auto_utm_tooltip")}"]'
    ).first
    icon.click()
    w.wait_for(
        lambda: epsg.locator("input").first.input_value() != before,
        120,
        "the UTM suggestion",
    )
    wait(page, 800)
    page.evaluate("() => document.activeElement && document.activeElement.blur()")
    icon.hover()
    tip = page.locator(
        ".v-tooltip__content.menuable__content__active",
        has_text=T("tiles.process.auto_utm_tooltip"),
    )
    w.wait_for(lambda: tip.count() and tip.first.is_visible(), 15, "the tooltip")
    wait(page, 600)
    save(
        page,
        "harmonization-reference",
        union(
            modal_box(page), box(page, ".v-tooltip__content.menuable__content__active")
        ),
        pad=4,
    )
    page.mouse.move(5, 5)
    close_modal(page)


def shot_harmonization_details(page):
    """The details of the harmonized forest_tmf (2010)."""
    ensure_open(page)
    step(page, "tab_process")
    action(page, "forest_tmf", "action_open", "2010")
    w.wait_for(lambda: w.modal_open(page), 15, "the details")
    wait(page, 1500)
    modal_shot(page, "harmonization-details")
    close_modal(page)


def shot_harmonization_list(page):
    """Harmonization with the added 2010 Hansen layer still pending (its
    2020 twin harmonized by intro-task-log) and Harmonize 1 pending."""
    ensure_added(page)
    step(page, "tab_process")
    w.wait_for(
        lambda: w.button(
            page, RX("tiles.process.harmonize_all_button"), w.RIGHT
        ).count(),
        30,
        "Harmonize N pending",
    )
    panel_shot(page, "harmonization-list")


# ---------------------------------------------------------------- shots: derived layers
def shot_derived_list(page):
    ensure_open(page)
    step(page, "tab_postprocess")
    panel_shot(page, "derived-list")


def derived_form(page, op, fields):
    step(page, "tab_postprocess")
    open_new(page, "tiles.postprocess.new_button")
    w.select(page, T("tiles.postprocess.operation_label"), T(f"tiles.postprocess.{op}"))
    for label, value in fields.items():
        w.select(page, T(f"tiles.postprocess.{label}"), value)
    wait(page, 1200)


def shot_derived_dialog_loss(page):
    """New derived layer, Loss 2001 → 2010 (the demo has it: the name is taken); cancelled."""
    ensure_open(page)
    derived_form(
        page,
        "op_label_loss",
        {"start_layer_label": "forest_tmf_2001", "end_layer_label": "forest_tmf_2010"},
    )
    modal_shot(page, "derived-dialog-loss")
    close_modal(page)


def shot_derived_dialog_dist(page):
    ensure_open(page)
    derived_form(page, "op_label_dist", {"processed_variable_label": "roads"})
    modal_shot(page, "derived-dialog-dist")
    close_modal(page)


#: A deforestation front of Martinique (east of the centre) in the 1440x900
#: window, the map on the AOI's extent: the map shots zoom in around it.
FRONT = (790, 560)


def zoom_at(page, x, y, clicks):
    """Zoom the main map in around the window point ``x, y``, one level per
    double-click (Leaflet zooms around the pointer); ``map_home`` undoes it."""
    for _ in range(clicks):
        page.mouse.dblclick(x, y)
        wait(page, 900)
    RUN.zoomed.append((x, y, clicks))


def map_home(page):
    """The main map back where it was: a shift+double-click (zoom out) per level, at the same points."""
    while RUN.zoomed:
        x, y, clicks = RUN.zoomed.pop()
        page.keyboard.down("Shift")
        for _ in range(clicks):
            page.mouse.dblclick(x, y)
            wait(page, 900)
        page.keyboard.up("Shift")


def shot_use_case_derived(page):
    """The Derived layers step, loss_forest_tmf_2001_2010 on the map. No crop."""
    ensure_open(page)
    step(page, "tab_postprocess")
    map_state(page, "loss_forest_tmf_2001_2010", True)
    zoom_at(page, *FRONT, 2)
    quiet(page)
    map_ready(page)
    save(page, "use-case-derived")
    map_home(page)
    map_state(page, "loss_forest_tmf_2001_2010", False)


# ---------------------------------------------------------------- shots: dataset
#: The calibration dataset's features, as the feature menu lists them.
FEATURES = [f.format(y=demo.DATASETS["calibration"][1]) for f in demo.FEATURES]


def shot_dataset_list(page):
    ensure_open(page)
    step(page, "tab_dataset")
    panel_shot(page, "dataset-list")


def dataset_form(page, features=FEATURES, name="calibration"):
    step(page, "tab_dataset")
    open_new(page, "tiles.dataset.new_button")
    w.select(
        page, T("tiles.dataset.target_variable_label"), "loss_forest_tmf_2001_2010"
    )
    label = T("tiles.dataset.feature_variables_label")
    chips = w._input_box(page, label, w.MODAL, ".v-select").locator(".v-chip__content")
    for _ in range(3):  # a pick now and then does not take: pick the missing ones again
        missing = [
            f for f in features if f not in [c.strip() for c in chips.all_inner_texts()]
        ]
        if not missing:
            break
        w.select(page, label, missing)
    assert not missing, f"features not picked: {missing}"
    w.fill(page, T("tiles.dataset.dataset_name_label"), name)
    wait(page, 1000)


def shot_use_case_dataset(page):
    """New dataset filled as the demo's calibration (the name is taken in the copy); cancelled."""
    ensure_open(page)
    dataset_form(page)
    modal_shot(page, "use-case-dataset")
    close_modal(page)


def shot_dataset_form(page):
    """New dataset filled as calibration, the feature menu open on the
    forest_tmf years (the chosen year's twins greyed); cancelled."""
    ensure_open(page)
    dataset_form(page)
    sel = w._input_box(
        page, T("tiles.dataset.feature_variables_label"), w.MODAL, ".v-select"
    )
    for _ in range(5):
        if _visible_count(page, w.MENU):
            break
        sel.locator(".v-input__append-inner").first.click()
        wait(page, 1000)
    w.wait_for(lambda: _visible_count(page, w.MENU), 5, "the feature menu")
    wait(page, 1200)
    # the menu opens over the dialog: move it beside the dialog so both show whole
    sel.evaluate(
        """(f, [menuSel, modalSel]) => {
        const b = f.getBoundingClientRect(), m = document.querySelectorAll(menuSel);
        const d = document.querySelector(modalSel).getBoundingClientRect(), menu = m[m.length - 1];
        Object.assign(menu.style, {top: b.top + 'px', left: (d.right + 8) + 'px', minWidth: '0', width: '300px',
                                   maxHeight: Math.max(240, d.bottom - b.top) + 'px'}); }""",
        [w.MENU, w.MODAL],
    )
    wait(page, 400)
    item = (
        page.locator(w.MENU)
        .last.locator(".v-list-item", has_text="forest_tmf_edge (2010)")
        .first
    )
    item.evaluate("e => e.scrollIntoView({block: 'end'})")
    wait(page, 600)
    page.mouse.move(5, 5)
    save(
        page,
        "dataset-form",
        union(modal_box(page), box(page, w.MENU, last=True)),
        pad=4,
    )
    close_modal(page)


def shot_dataset_details(page):
    ensure_open(page)
    step(page, "tab_dataset")
    action(page, "calibration", "action_open")
    w.wait_for(lambda: w.modal_open(page), 15, "the dataset details")
    wait(page, 1200)
    modal_shot(page, "dataset-details")
    close_modal(page)


# ---------------------------------------------------------------- shots: sampling
SAMPLE = demo.SAMPLE


def shot_sampling_list(page):
    """The Sampling step, the demo's sample shown on the map (its icon on)."""
    ensure_open(page)
    step(page, "tab_sampling")
    map_state(page, SAMPLE, True)
    panel_shot(page, "sampling-list")


def shot_sampling_map(page):
    """The sample's points over a deforestation front (the map zoomed in), with the panel."""
    ensure_open(page)
    step(page, "tab_sampling")
    map_state(page, SAMPLE, True)
    zoom_at(page, *FRONT, 2)
    quiet(page)
    map_ready(page)
    save(page, "sampling-map", map_and_panel(page))
    map_home(page)
    map_state(page, SAMPLE, False)


def shot_sampling_form_stratified(page):
    """New sampling design filled as the demo's, Advanced open; cancelled."""
    ensure_open(page)
    step(page, "tab_sampling")
    open_new(page, "tiles.sampling.new_button")
    w.select(page, T("tiles.sampling.strategy_label"), "stratified")
    w.select(
        page,
        T("tiles.sampling.raster_variable_label_strata"),
        "loss_forest_tmf_2001_2010",
    )
    w.select(page, T("tiles.sampling.mask_variable_label"), "forest_tmf (2001)")
    w.select(page, T("tiles.sampling.allocation_label"), "deforisk")
    w.fill(page, T("tiles.sampling.n_samples_label"), "10000")
    w.button(page, EXACT("common.advanced"), w.MODAL).click()
    wait(page, 900)
    w.fill(page, T("tiles.sampling.seed_label"), "1234")
    w.fill(page, T("tiles.sampling.sample_name_label"), SAMPLE)
    wait(page, 900)
    modal_shot(page, "sampling-form-stratified")
    close_modal(page)


# ---------------------------------------------------------------- shots: train
def shot_train_list(page):
    ensure_open(page)
    step(page, "tab_train")
    panel_shot(page, "train-list")


def model_form(page, family, fields, advanced=False):
    """New model: the family (``glm``…), its selects, the Advanced panel open or not."""
    step(page, "tab_train")
    open_new(page, "tiles.train.new_button")
    w.select(page, T("tiles.train.model_select_label"), T(f"models.{family}.label"))
    wait(page, 1200)
    for label, value in fields.items():
        w.select(page, label, value)
        wait(page, 600)
    if advanced:
        w.expand(page, T("tiles.train.advanced_parameters_header"))
        area = (
            w._input_box(page, T("tiles.train.formula_label"), w.MODAL)
            .locator("textarea, input")
            .first
        )
        w.wait_for(lambda: "~" in area.input_value(), 120, "the formula generated")
        if family in (
            "glm",
            "rf",
            "icar",
        ):  # as the demo trained them: without C(forest_tmf)
            f = re.sub(r"\s*\+\s*C\(forest_tmf\)", "", area.input_value())
            area.fill(re.sub(r"~\s*C\(forest_tmf\)\s*\+\s*", "~ ", f))
            area.dispatch_event("change")
    wait(page, 1500)


def far_fields():
    return {
        T("tiles.train.dataset_select_label"): "calibration",
        T("tiles.train.sample_select_label"): SAMPLE,
    }


def jnr_fields():
    return {
        T("tiles.train.dataset_select_label"): "calibration",
        T("models.jnr.params.defor_var.label"): "loss_forest_tmf_2001_2010",
        T("models.jnr.params.forest_edge_var.label"): "forest_tmf_edge",
        T("models.jnr.params.forest_var.label"): "forest_tmf",
        T("models.jnr.params.subj_var.label"): "subj",
    }


def shot_train_form_glm(page):
    """New model, GLM, the Advanced parameters open (the demo's glm_v1 exists: the name is taken); cancelled."""
    ensure_open(page)
    model_form(page, "glm", far_fields(), advanced=True)
    modal_shot(page, "train-form-glm")
    close_modal(page)


def shot_train_form_jnr(page):
    ensure_open(page)
    model_form(page, "jnr", jnr_fields())
    modal_shot(page, "train-form-jnr")
    close_modal(page)


def shot_use_case_train_jnr(page):
    ensure_open(page)
    model_form(page, "jnr", jnr_fields())
    modal_shot(page, "use-case-train-jnr")
    close_modal(page)


def shot_train_form_icar_warning(page):
    """New model, iCAR on the calibration dataset (it holds subj): the slow-training warning; cancelled."""
    ensure_open(page)
    model_form(page, "icar", far_fields())
    warning = RX("tiles.train.icar_slow_warning")
    w.wait_for(
        lambda: warning.search(w.modal_text(page).replace("\n", " ")),
        60,
        "the training-time warning",
    )
    modal_shot(page, "train-form-icar-warning")
    close_modal(page)


def model_details(page, key, tab_key):
    step(page, "tab_train")
    action(page, key, "action_open")
    w.wait_for(lambda: w.modal_open(page), 15, f"{key} details")
    wait(page, 1200)
    tab(page, f"tiles.train.stats.{tab_key}")
    wait(page, 2500)


def shot_train_details_config(page):
    ensure_open(page)
    model_details(page, "glm_v1", "tab_config")
    w.expand(page, T("tiles.train.advanced_parameters_header"))
    modal_shot(page, "train-details-config")
    close_modal(page)


def shot_train_stats_glm(page):
    ensure_open(page)
    model_details(page, "glm_v1", "tab_statistics")
    modal_shot(page, "train-stats-glm")
    close_modal(page)


def shot_train_stats_rf(page):
    ensure_open(page)
    model_details(page, "rf_v1", "tab_statistics")
    modal_shot(page, "train-stats-rf")
    close_modal(page)


def shot_train_stats_icar(page):
    ensure_open(page)
    model_details(page, "icar_v1", "tab_statistics")
    w.expand(page, T("tiles.train.stats.icar_mcmc_header"))
    modal_shot(page, "train-stats-icar")
    close_modal(page)


def shot_train_stats_jnr(page):
    ensure_open(page)
    model_details(page, "jnr_v1", "tab_statistics")
    modal_shot(page, "train-stats-jnr")
    close_modal(page)


# ---------------------------------------------------------------- shots: inference
GLM_MAP = "glm_v1__validation__forest_tmf_2010"


def shot_inference_list(page):
    """The Inference step, the GLM validation map shown on the map."""
    ensure_open(page)
    step(page, "tab_inference")
    map_state(page, GLM_MAP, True)
    panel_shot(page, "inference-list")


def shot_inference_map(page):
    """The GLM prediction on the map with its legend, and its row (map icon on)."""
    ensure_open(page)
    step(page, "tab_inference")
    map_state(page, GLM_MAP, True)
    quiet(page)
    map_ready(page)
    r = w.row(page, GLM_MAP)
    rb = r.evaluate(
        "e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; }"
    )
    save(page, "inference-map", union(map_box(page), rb))


def shot_use_case_risk_map(page):
    """The Inference step, the GLM validation map over the whole island. No crop."""
    ensure_open(page)
    step(page, "tab_inference")
    map_state(page, GLM_MAP, True)
    quiet(page)
    map_ready(page)
    save(page, "use-case-risk-map")
    map_state(page, GLM_MAP, False)


def shot_inference_form_model(page):
    """New prediction: the GLM on the validation dataset, masked by forest_tmf (2010); cancelled."""
    ensure_open(page)
    step(page, "tab_inference")
    open_new(page, "tiles.inference.new_button")
    w.select(page, T("tiles.inference.model_select_label"), "glm_v1")
    wait(page, 800)
    w.select(page, T("tiles.inference.dataset_select_label"), "validation")
    wait(page, 1000)
    w.select(page, T("tiles.inference.mask_layer_label"), "forest_tmf (2010)")
    wait(page, 1200)
    modal_shot(page, "inference-form-model")
    close_modal(page)


def shot_inference_form_import(page):
    """New prediction, Import a raster: a GeoTIFF picked, Probability 0..1; cancelled."""
    ensure_open(page)
    step(page, "tab_inference")
    open_new(page, "tiles.inference.new_button")
    w.select(
        page, T("tiles.inference.source_label"), T("tiles.inference.source_import")
    )
    wait(page, 1200)
    pick_file(page, inputs_dir() / "risk_map_qgis.tif")
    w.select(
        page,
        T("widgets.prediction_import_modal.label_scale"),
        T("widgets.prediction_import_modal.scale_probability"),
    )
    wait(page, 1500)
    modal_shot(page, "inference-form-import")
    close_modal(page)


# ---------------------------------------------------------------- shots: evaluation
def shot_evaluation_list(page):
    ensure_open(page)
    step(page, "tab_evaluation")
    panel_shot(page, "evaluation-list")


def shot_evaluation_form(page):
    """New evaluation filled as the demo's (all maps: none chosen); cancelled."""
    ensure_open(page)
    step(page, "tab_evaluation")
    open_new(page, "tiles.evaluation.new_button")
    w.select(page, T("tiles.evaluation.truth_label"), "loss_forest_tmf_2010_2020")
    wait(page, 1000)
    w.select(page, T("tiles.evaluation.forest_label"), "forest_tmf (2010)")
    w.fill(page, T("tiles.evaluation.csizes_label"), "50, 100")
    wait(page, 1000)
    modal_shot(page, "evaluation-form")
    close_modal(page)


def evaluation_results(page, tab_key):
    step(page, "tab_evaluation")
    rows = w.list_rows(page)[1:]
    action(page, rows[0][0], "action_open")
    w.wait_for(lambda: w.modal_open(page), 30, "the evaluation results")
    wait(page, 2500)
    tab(page, f"widgets.evaluation_results.{tab_key}")
    wait(page, 3000)


def shot_evaluation_table(page):
    ensure_open(page)
    evaluation_results(page, "tab_table")
    modal_shot(page, "evaluation-table")
    close_modal(page)


def shot_use_case_evaluation(page):
    ensure_open(page)
    evaluation_results(page, "tab_table")
    modal_shot(page, "use-case-evaluation")
    close_modal(page)


def shot_evaluation_charts(page):
    ensure_open(page)
    evaluation_results(page, "tab_charts")
    modal_shot(page, "evaluation-charts")
    close_modal(page)


def pred_obs(page, csize):
    evaluation_results(page, "tab_figures")
    w.select(page, T("widgets.evaluation_results.csize_select_label"), csize)
    w.wait_for(
        lambda: page.evaluate(
            """m => [...document.querySelector(m).querySelectorAll('svg')]
        .filter(e => e.clientWidth > 200 && e.querySelectorAll('path').length > 100).length >= 9""",
            w.MODAL,
        ),
        60,
        "the nine scatters drawn",
    )
    wait(page, 2000)


def shot_evaluation_pred_obs(page):
    """Pred. vs obs. at 50 px, the tooltip of one point open."""
    ensure_open(page)
    pred_obs(page, "50")
    fit_modal(page)
    quiet(page)
    # a point of the first scatter (SVG circles), at the 70th percentile of x: away from the dense corner
    xy = page.evaluate(
        """(modal) => {
        const svg = [...document.querySelector(modal).querySelectorAll('svg')].find(e => e.clientWidth > 200);
        const pts = [...svg.querySelectorAll('path')].map(p => p.getBoundingClientRect())
            .filter(b => b.width > 3 && b.width < 14 && b.height < 14).sort((a, b) => a.x - b.x);
        const b = pts[Math.floor(pts.length * 0.7)];
        return [b.x + b.width / 2, b.y + b.height / 2]; }""",
        w.MODAL,
    )
    page.mouse.move(*xy)
    w.wait_for(
        lambda: _visible_count(page, f"{w.MODAL} div[style*='z-index: 9999999']"),
        15,
        "the point's tooltip",
    )
    wait(page, 700)
    save(page, "evaluation-pred-obs", modal_box(page))
    page.mouse.move(5, 5)
    close_modal(page)


def shot_use_case_pred_obs(page):
    ensure_open(page)
    pred_obs(page, "50")
    modal_shot(page, "use-case-pred-obs")
    close_modal(page)


# ---------------------------------------------------------------- shots: tools
def tools(page):
    reset(page)
    w.open_rail(page, 3)
    w.wait_for(lambda: w.list_rows(page, w.RAIL_DIALOG)[1:], 30, "the allocation runs")
    wait(page, 1000)


def shot_tools_panel(page):
    ensure_open(page)
    tools(page)
    rail_shot(page, "tools-panel")
    w.close_rail_dialog(page)


def shot_tools_allocation_details(page):
    ensure_open(page)
    tools(page)
    run = w.list_rows(page, w.RAIL_DIALOG)[1][0]
    action(page, run, "action_open", scope=w.RAIL_DIALOG)
    w.wait_for(lambda: w.modal_open(page), 15, "the run's details")
    wait(page, 1200)
    modal_shot(page, "tools-allocation-details")
    close_modal(page)
    w.close_rail_dialog(page)


def shot_tools_allocation_form(page):
    """New allocation filled as the demo's run (the risk map: the best
    map of the evaluation); cancelled."""
    ensure_open(page)
    tools(page)
    w.button(page, RX("toolbox.allocation.new"), w.RAIL_DIALOG).click()
    w.wait_for(lambda: w.modal_open(page), 15, "the allocation form")
    wait(page, 1000)
    a = "toolbox.allocation."
    best = demo.best_prediction(RUN.data)["prediction"]
    w.select(page, T(a + "field_riskmap"), f"· {best} —", exact=False)
    wait(page, 2000)
    forest = w._input_box(page, T(a + "field_forest"), w.MODAL, ".v-select")
    if forest.count():
        w.select(page, T(a + "field_forest"), "forest_tmf (2010)", exact=False)
    w.select(page, T(a + "field_borders"), T(a + "borders_method_admin2"))
    wait(page, 1500)
    for label, value in zip(
        (PT("aoi_sel.adm.0"), PT("aoi_sel.adm.1"), PT("aoi_sel.adm.2")), demo.BORDERS
    ):
        w.select(page, label, value, timeout=120)
        wait(page, 2500)
    w.select(page, T(a + "field_mask"), "forest_tmf_2020")
    w.fill(page, T(a + "field_juris_ha"), demo.JURIS_HA)
    w.fill(page, T(a + "field_years"), demo.YEARS_FORECAST)
    w.select(page, T(a + "field_density"), T(a + "density_option_project"))
    wait(page, 1000)
    modal_shot(page, "tools-allocation-form")
    close_modal(page)
    w.close_rail_dialog(page)


#: Gros-Morne (the demo run's borders) in the 1440x900 window, the map on the AOI's extent.
GROS_MORNE = (600, 340)


def shot_use_case_allocation(page):
    """The run's density map on the map, zoomed on Gros-Morne, with its
    legend; the Tools dialog closed (open, it covers the map). No crop."""
    ensure_open(page)
    tools(page)
    run = w.list_rows(page, w.RAIL_DIALOG)[1][0]
    map_state(page, run, True, scope=w.RAIL_DIALOG)
    w.wait_for(
        lambda: page.locator(
            ".sepal-legend", has_text=T("legend.density.title")
        ).count(),
        60,
        "the density legend",
    )
    w.close_rail_dialog(page)
    zoom_at(page, *GROS_MORNE, 2)
    quiet(page)
    map_ready(page)
    save(page, "use-case-allocation")
    map_home(page)
    tools(page)
    map_state(page, run, False, scope=w.RAIL_DIALOG)
    w.close_rail_dialog(page)


# ---------------------------------------------------------------- the run
#: Every shot of the guide, in the order a full run takes them: the project
#: dialogs first (they make the extra projects), then the demo as built, and
#: last the shots that add to it (two Hansen layers: added, downloaded, one
#: harmonized), so the earlier ones show the demo unchanged.
SHOTS: dict[str, Callable] = {
    "intro-project-new": shot_intro_project_new,
    "intro-project-continue": shot_intro_project_continue,
    "intro-project-open": shot_intro_project_open,
    "intro-project-manage": shot_intro_project_manage,
    "intro-summary-models": shot_intro_summary_models,
    "intro-window": shot_intro_window,
    "intro-workflow-header": shot_intro_workflow_header,
    "aoi-admin": shot_aoi_admin,
    "aoi-methods": shot_aoi_methods,
    "use-case-variables": shot_use_case_variables,
    "variables-remove": shot_variables_remove,
    "variables-add-custom": shot_variables_add_custom,
    "variables-vis-continuous": shot_variables_vis_continuous,
    "use-case-reference": shot_use_case_reference,
    "harmonization-reference": shot_harmonization_reference,
    "harmonization-details": shot_harmonization_details,
    "derived-list": shot_derived_list,
    "derived-dialog-loss": shot_derived_dialog_loss,
    "derived-dialog-dist": shot_derived_dialog_dist,
    "use-case-derived": shot_use_case_derived,
    "dataset-list": shot_dataset_list,
    "dataset-form": shot_dataset_form,
    "use-case-dataset": shot_use_case_dataset,
    "dataset-details": shot_dataset_details,
    "sampling-list": shot_sampling_list,
    "sampling-map": shot_sampling_map,
    "sampling-form-stratified": shot_sampling_form_stratified,
    "train-list": shot_train_list,
    "train-form-glm": shot_train_form_glm,
    "train-form-jnr": shot_train_form_jnr,
    "use-case-train-jnr": shot_use_case_train_jnr,
    "train-form-icar-warning": shot_train_form_icar_warning,
    "train-details-config": shot_train_details_config,
    "train-stats-glm": shot_train_stats_glm,
    "train-stats-rf": shot_train_stats_rf,
    "train-stats-icar": shot_train_stats_icar,
    "train-stats-jnr": shot_train_stats_jnr,
    "inference-list": shot_inference_list,
    "inference-map": shot_inference_map,
    "use-case-risk-map": shot_use_case_risk_map,
    "inference-form-model": shot_inference_form_model,
    "inference-form-import": shot_inference_form_import,
    "evaluation-list": shot_evaluation_list,
    "evaluation-form": shot_evaluation_form,
    "evaluation-table": shot_evaluation_table,
    "use-case-evaluation": shot_use_case_evaluation,
    "evaluation-charts": shot_evaluation_charts,
    "evaluation-pred-obs": shot_evaluation_pred_obs,
    "use-case-pred-obs": shot_use_case_pred_obs,
    "tools-panel": shot_tools_panel,
    "tools-allocation-form": shot_tools_allocation_form,
    "tools-allocation-details": shot_tools_allocation_details,
    "use-case-allocation": shot_use_case_allocation,
    "variables-add-predefined": shot_variables_add_predefined,
    "variables-list": shot_variables_list,
    "variables-download": shot_variables_download,
    "intro-task-log": shot_intro_task_log,
    "harmonization-list": shot_harmonization_list,
}


def ee_tile_route(route):
    """Earth Engine tiles answer 429 Too Many Requests when the map asks for
    many at once: ask again (a grey tile would end up in the picture)."""
    for i in range(5):
        resp = route.fetch()
        if resp.status != 429:
            break
        time.sleep(
            1 + i
        )  # shortcut: blocks the other handlers meanwhile; fine for a few tiles
    route.fulfill(response=resp)


def main(argv=None) -> int:
    from playwright.sync_api import sync_playwright

    global RUN
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--demo",
        type=Path,
        required=True,
        help="the built demo (its project folder or data directory)",
    )
    ap.add_argument("--lang", choices=sorted(LANGS), default="en")
    ap.add_argument(
        "--only", default="", help="comma-separated shot ids (default: all, in order)"
    )
    ap.add_argument("--port", type=int, default=8932)
    ap.add_argument(
        "--data-dir",
        type=Path,
        default=Path.home() / "spatial_risk_scratch" / "docs" / "capture",
        help="where the demo is copied and the app runs (wiped first); keep it under $HOME",
    )
    ap.add_argument(
        "--out", type=Path, help="where the PNGs go (default: doc/<lang>/img)"
    )
    ap.add_argument("--headed", action="store_true", help="show the browser")
    args = ap.parse_args(argv)
    check_shots()
    only = [s.strip() for s in args.only.split(",") if s.strip()]
    unknown = sorted(set(only) - set(SHOTS))
    if unknown:
        ap.error(f"unknown shot ids: {', '.join(unknown)}")
    todo = [s for s in SHOTS if not only or s in only]

    data = args.data_dir.expanduser().resolve()
    if not data.is_relative_to(Path.home()):
        ap.error("--data-dir must be under $HOME (the file pickers start there)")
    project = copy_demo(args.demo, data)
    demo_json = Path(args.demo).expanduser().resolve()
    demo_json = (
        demo_json if demo_json.name == PROJECT else demo_json / PROJECT
    ) / f"{PROJECT}_project.json"
    stamp = (
        demo_json.stat().st_mtime
    )  # the copy is as old as the demo (the Continue card's "modified …")
    os.utime(project / f"{PROJECT}_project.json", (stamp, stamp))
    log_dir = data / "_capture"
    log_dir.mkdir(exist_ok=True)
    w.LOCALE = LANGS[args.lang]
    RUN = Run(
        lang=args.lang,
        data=data,
        out=(args.out or REPO / "doc" / args.lang / "img").resolve(),
        port=args.port,
    )
    w.log(f"demo copied to {data}; {len(todo)} shots in {args.lang} → {RUN.out}")

    config = Path.home() / ".sepal-ui-config"
    backup = log_dir / "sepal-ui-config.backup"
    if config.is_file():
        shutil.copy2(config, backup)
    t_start = time.time()
    proc = w.start_server(args.port, data, log_dir / "server.log")
    failed = {}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=not args.headed)
            context = browser.new_context(
                viewport=VIEWPORT,
                device_scale_factor=1,
                color_scheme="light",
                locale=LANGS[args.lang],
            )
            context.route(
                re.compile(r"^https://earthengine\.googleapis\.com/.*/tiles/"),
                ee_tile_route,
            )
            page = context.new_page()
            launch(page)
            for shot_id in todo:
                t0 = time.time()
                try:
                    SHOTS[shot_id](page)
                except Exception as e:  # noqa: BLE001 - report it, go on with the next shot
                    failed[shot_id] = f"{e.__class__.__name__}: {e}"
                    w.log(f"FAILED {shot_id}: {failed[shot_id]}")
                    (log_dir / f"failed-{shot_id}.txt").write_text(
                        traceback.format_exc(), encoding="utf-8"
                    )
                    try:
                        page.screenshot(path=str(log_dir / f"failed-{shot_id}.png"))
                        launch(page)
                    except Exception:  # noqa: BLE001
                        traceback.print_exc()
                RUN.done[shot_id] = round(time.time() - t0)
            context.unroute_all(behavior="ignoreErrors")
            browser.close()
    finally:
        w.stop_server(proc)
        if backup.is_file():
            shutil.copy2(backup, config)
    total = round(time.time() - t_start)
    (log_dir / "report.json").write_text(
        json.dumps(
            {
                "lang": args.lang,
                "seconds_total": total,
                "seconds": RUN.done,
                "failed": failed,
            },
            indent=1,
        ),
        encoding="utf-8",
    )
    w.log(
        f"{len(todo) - len(failed)} of {len(todo)} shots taken in {total} s"
        + (f"; failed: {', '.join(failed)}" if failed else "")
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
