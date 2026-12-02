"""Playwright helpers that drive the Spatial Risk app (Solara) like a user.

Used by ``tools/docs/demo_project.py`` (builds the guide's demo project) and
meant for the screenshot script that follows it. Only Playwright and the
standard library: run with an interpreter that has Playwright (the
``defo-alerts`` env); the app itself runs in its own env (``start_server``).

Selectors the app gives us:

- the rail (``[data-step-id=N]``: 1 Project, 2 Project summary, 3 Tools)
  opens a *rail dialog* (``.dialog-card``);
- the workflow panel is ``RIGHT``; its header's jump menu
  (``.sr-step-jump``) lists the steps by their catalogue label;
- every other dialog (a step's form, Manage projects, a confirmation) is
  ``MODAL``; the open form's default button carries ``ENTER_BUTTON``.

Labels come from the app's catalogue, never copies of it: ``en(key)`` in
English, ``t(key)`` in :data:`LOCALE` (``capture.py`` sets it to the run's
language; the helpers below use ``t``).
Vuetify upper-cases button text, so buttons are matched by role and a
case-insensitive name. Every Playwright page is its own Solara session.
"""

import json
import os
import re
import signal
import subprocess
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MESSAGES = REPO / "gui" / "messages"
MESSAGES_EN = MESSAGES / "en"
#: The locale of the app's catalogue ``t`` reads (a folder of ``gui/messages``).
LOCALE = "en"
#: The micromamba env the app runs in.
APP_ENV = os.environ.get("SPATIAL_RISK_APP_ENV", "spatial_risk_pysepalv4")

RIGHT = ".right-panel"
#: Every open dialog but MapApp's rail dialog (content class ``dialog-container``).
MODAL = ".v-dialog--active:not(.dialog-container)"
RAIL_DIALOG = ".dialog-card"
ENTER_BUTTON = "button.sr-enter-default"
MENU = ".menuable__content__active"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def _lookup(locale: str, dotted: str):
    for path in sorted((MESSAGES / locale).glob("*.json")):
        node = json.loads(path.read_text(encoding="utf-8"))
        for part in dotted.split("."):
            node = node.get(part) if isinstance(node, dict) else None
        if isinstance(node, str):
            return node
    return None


def en(dotted: str, **fmt) -> str:
    """The English text of catalogue key ``dotted`` (``tiles.variables.add``)."""
    text = _lookup("en", dotted)
    if text is None:
        raise KeyError(dotted)
    return text.format(**fmt) if fmt else text


def t(dotted: str, **fmt) -> str:
    """The text of catalogue key ``dotted`` in :data:`LOCALE`, English where
    that catalogue has none (as the app shows it)."""
    text = _lookup(LOCALE, dotted) or en(dotted)
    return text.format(**fmt) if fmt else text


def en_rx(dotted: str, **fmt) -> re.Pattern:
    """A case-insensitive pattern for a catalogue text whose ``{placeholders}``
    not given in ``fmt`` match anything (``Download {n} pending``)."""
    return t_rx(dotted, _text=en(dotted), **fmt)


def t_rx(dotted: str, _text=None, **fmt) -> re.Pattern:
    """:func:`en_rx` in :data:`LOCALE`."""
    text = _text if _text is not None else t(dotted)
    parts = re.split(r"(\{[^}]*\})", text)
    rx = "".join(
        re.escape(str(fmt.get(p[1:-1])))
        if p.startswith("{") and p[1:-1] in fmt
        else (".*?" if p.startswith("{") else re.escape(p))
        for p in parts
    )
    return re.compile(rx, re.I)


# ------------------------------------------------------------------ server
def start_server(
    port: int, data_dir: Path, log_path: Path, extra_env=None
) -> subprocess.Popen:
    """``solara run gui/solara_app.py`` (as ``run_solara.sh`` does, without its
    ``.env``) on ``port`` with ``data_dir`` as ``SPATIAL_RISK_DATA_DIR``. Earth
    Engine uses the machine's own credentials (``PYSEPAL_LOCAL_EE``)."""
    env = dict(os.environ)
    env.update(
        {
            "SPATIAL_RISK_DATA_DIR": str(data_dir),
            "PYSEPAL_LOCAL_EE": "1",
            "PYTHONPATH": str(REPO),
            "CPL_TMPDIR": f"/tmp/spatial_risk_gdal_{os.getuid()}",
        }
    )
    env.update(extra_env or {})
    Path(env["CPL_TMPDIR"]).mkdir(parents=True, exist_ok=True)
    Path(data_dir).mkdir(parents=True, exist_ok=True)
    log_file = open(log_path, "a")
    proc = subprocess.Popen(
        [
            "micromamba",
            "run",
            "-n",
            APP_ENV,
            "solara",
            "run",
            "gui/solara_app.py",
            "--port",
            str(port),
            "--host",
            "127.0.0.1",
            "--no-open",
        ],
        cwd=REPO,
        env=env,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    deadline = time.time() + 180
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"the app server exited; see {log_path}")
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=2)
            return proc
        except Exception:  # noqa: BLE001 - not up yet
            time.sleep(1)
    stop_server(proc)
    raise RuntimeError(f"solara did not start on {port}; see {log_path}")


def stop_server(proc: subprocess.Popen) -> None:
    if proc.poll() is None:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)


# ------------------------------------------------------------------ basics
class Failed(RuntimeError):
    """The app reports a failure: ``wait_for`` stops at once."""


def wait_for(fn, timeout, what, poll=0.5):
    """Poll ``fn`` until truthy; a :class:`Failed` it raises stops the wait,
    any other exception (a detached element) is retried."""
    t0, last = time.time(), None
    while time.time() - t0 < timeout:
        try:
            last = fn()
            if last:
                return last
        except Failed:
            raise
        except Exception as e:  # noqa: BLE001
            last = f"exc: {e}"
        time.sleep(poll)
    raise AssertionError(f"timeout waiting for {what} (last={last!r})")


def shot(page, out_dir, name):
    try:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(Path(out_dir) / f"{name}.png"))
    except Exception as e:  # noqa: BLE001
        log(f"screenshot {name} failed: {e}")


def button(page, name, scope="body"):
    """The visible button named ``name`` (text or pattern) inside ``scope``."""
    rx = (
        name
        if isinstance(name, re.Pattern)
        else re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)
    )
    return (
        page.locator(scope).get_by_role("button", name=rx).locator("visible=true").last
    )


def click_when_enabled(page, loc, timeout=60, what="the button"):
    wait_for(lambda: loc.count() and loc.is_enabled(), timeout, f"{what} enabled")
    loc.click()


def modal_open(page) -> bool:
    return page.locator(f"{MODAL}:visible").count() > 0


def modal_text(page) -> str:
    m = page.locator(f"{MODAL}:visible").last
    return m.inner_text() if m.count() else ""


def toasts(page) -> list:
    """The toasts on screen now (pysepal's notification stack)."""
    return page.evaluate(
        """() => [...document.querySelectorAll('.v-snack, .toast-alert, .v-alert')]
        .filter(e => e.getBoundingClientRect().width > 0).map(e => e.innerText.trim()).filter(Boolean)"""
    )


# ------------------------------------------------------------------ rail dialogs
def rail_dialog_visible(page) -> bool:
    return page.evaluate(
        """() => [...document.querySelectorAll('.dialog-card')]
        .some(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; })"""
    )


def close_rail_dialog(page):
    """Close the open rail dialog (Project, Summary, Tools) by its ✕."""
    if rail_dialog_visible(page):
        page.locator(f"{RAIL_DIALOG} .v-card__title button:has(i.mdi-close)").locator(
            "visible=true"
        ).first.click()
        wait_for(lambda: not rail_dialog_visible(page), 15, "the rail dialog closed")
        page.wait_for_timeout(500)


def open_rail(page, step_id: int):
    """Open rail dialog ``step_id`` (1 Project, 2 Project summary, 3 Tools)."""
    close_rail_dialog(page)
    page.locator(f'[data-step-id="{step_id}"]').first.click()
    wait_for(lambda: rail_dialog_visible(page), 30, f"rail dialog {step_id}")
    page.wait_for_timeout(800)


def open_app(page, port, lang="en"):
    """Load the app; it opens on the Project dialog, which is left open."""
    page.goto(f"http://127.0.0.1:{port}/", wait_until="load", timeout=180000)
    wait_for(
        lambda: rail_dialog_visible(page) and page.locator(RIGHT).count(),
        300,
        "the app",
    )
    page.wait_for_timeout(2000)
    if lang:
        set_language(page, lang)


def create_project(page, name):
    """Project → New project → name → Create."""
    open_rail(page, 1)
    button(page, t_rx("project.button_new_project"), RAIL_DIALOG).click()
    field = page.locator(
        f'{MODAL} .v-text-field:has(label:text-is("{t("project.dialog_new_name_label")}")) input'
    )
    wait_for(
        lambda: field.count() and field.first.is_visible(), 15, "the New Project form"
    )
    field.first.fill(name)
    page.wait_for_timeout(600)
    click_when_enabled(
        page,
        page.locator(f"{MODAL} {ENTER_BUTTON}").locator("visible=true").last,
        15,
        "Create",
    )
    wait_for(lambda: not modal_open(page), 30, "the New Project form closed")
    page.wait_for_timeout(1000)
    close_rail_dialog(page)


def load_project(page, name):
    """Project → Manage projects → click ``name`` until selected → Load."""
    open_rail(page, 1)
    manage = re.compile(
        rf"^\s*({re.escape(t('project.button_manage'))}|{t_rx('project.manage_count').pattern})\s*$",
        re.I,
    )
    page.locator(RAIL_DIALOG).get_by_role("button", name=manage).locator(
        "visible=true"
    ).first.click()
    wait_for(lambda: modal_open(page), 15, "Manage projects")
    row = page.locator(
        f"{MODAL} .v-list-item",
        has=page.locator(
            ".v-list-item__title", has_text=re.compile(rf"^\s*{re.escape(name)}(\s|$)")
        ),
    ).first
    wait_for(lambda: row.count(), 30, f"{name} in Manage projects")
    for _ in range(5):
        if "v-list-item--active" in (row.get_attribute("class") or ""):
            break
        row.locator(".v-list-item__title").first.click()
        page.wait_for_timeout(700)
    click_when_enabled(page, button(page, t_rx("common.load"), MODAL), 15, "Load")
    wait_for(lambda: not modal_open(page), 120, f"{name} loaded")
    page.wait_for_timeout(2000)
    close_rail_dialog(page)


def save_project(page):
    """Project → Save (confirming an overwrite), then close the dialog."""
    open_rail(page, 1)
    button(page, t_rx("project.button_save"), RAIL_DIALOG).click()
    page.wait_for_timeout(1200)
    if modal_open(page) and t("project.dialog_overwrite_title") in modal_text(page):
        page.locator(f"{MODAL} {ENTER_BUTTON}").locator("visible=true").last.click()
        page.wait_for_timeout(1500)
    close_rail_dialog(page)


# ------------------------------------------------------------------ workflow
def active_step(page) -> str:
    """The label of the workflow step on screen (the jump menu's title)."""
    return page.locator(f"{RIGHT} .sr-step-jump").first.inner_text()


def goto_step(page, label_key, wait=1500):
    """Workflow step by catalogue key (``workflow.tab_variables``) through the
    header's jump menu."""
    label = t(label_key)
    if re.search(rf"\b{re.escape(label)}\b", active_step(page)):
        return
    page.locator(f"{RIGHT} .sr-step-jump").first.click()
    row = page.locator(
        f"{MENU} .v-list-item",
        has=page.locator(
            ".v-list-item__title", has_text=re.compile(rf"^\s*{re.escape(label)}\s*$")
        ),
    ).first
    wait_for(lambda: row.count(), 15, f"{label} in the steps menu")
    assert "v-list-item--disabled" not in (
        row.get_attribute("class") or ""
    ), f"{label} is locked: {row.inner_text()}"
    row.click()
    wait_for(lambda: label in active_step(page), 30, f"step {label}")
    page.wait_for_timeout(wait)


def panel_text(page) -> str:
    """The text of the active workflow step (the panel's visible tab)."""
    loc = page.locator(f"{RIGHT} .v-window-item--active")
    return (
        loc.first.inner_text()
        if loc.count()
        else page.locator(RIGHT).first.inner_text()
    )


# ------------------------------------------------------------------ fields
def _input_box(page, label, scope, kind=".v-input"):
    return (
        page.locator(f'{scope} {kind}:has(label:text-is("{label}"))')
        .locator("visible=true")
        .last
    )


def fill(page, label, value, scope=MODAL):
    """Type ``value`` into the visible text field labelled ``label``."""
    box = _input_box(page, label, scope)
    wait_for(lambda: box.count(), 30, f"field {label}")
    inp = box.locator("input, textarea").first
    if inp.get_attribute("readonly") is not None and "v-select" in (
        box.get_attribute("class") or ""
    ):
        return select(
            page, label, str(value), scope
        )  # a read-only select (a Year list)
    inp.fill(str(value))
    inp.dispatch_event("change")
    page.wait_for_timeout(500)


def select(page, label, option, scope=MODAL, timeout=60, exact=True, toggle=False):
    """Pick ``option`` in the visible select labelled ``label`` (scrolling its
    menu for long lists). ``option`` may be a list for a multiple select;
    there an item already chosen is left alone, unless ``toggle`` (to unpick it)."""
    options = option if isinstance(option, (list, tuple)) else [option]
    sel = _input_box(page, label, scope, ".v-select")
    wait_for(
        lambda: sel.count()
        and "v-input--is-disabled" not in (sel.get_attribute("class") or "")
        and "v-input--is-loading" not in (sel.get_attribute("class") or ""),
        timeout,
        f"{label} enabled",
    )
    for opt in options:
        rx = (
            opt
            if isinstance(opt, re.Pattern)
            else (
                re.compile(rf"^\s*{re.escape(opt)}\s*$", re.I)
                if exact
                else re.compile(re.escape(opt), re.I)
            )
        )
        menu = page.locator(MENU).last
        item = menu.locator(
            ".v-list-item", has=page.locator(".v-list-item__title", has_text=rx)
        ).first
        t0 = time.time()
        while True:
            if time.time() - t0 > timeout:
                seen = menu.inner_text() if menu.count() else ""
                raise AssertionError(f"{opt!r} not found in {label}: {seen[-800:]!r}")
            if not menu.count() or not menu.is_visible():
                sel.locator(".v-select__slot").first.click()
                page.wait_for_timeout(700)
                continue
            if item.count():
                item.scroll_into_view_if_needed()
                if (
                    toggle
                    or len(options) == 1
                    or "v-list-item--active" not in (item.get_attribute("class") or "")
                ):
                    item.click()
                page.wait_for_timeout(700)
                break
            menu.evaluate("e => { e.scrollTop = e.scrollTop + e.clientHeight / 2; }")
            page.wait_for_timeout(300)
    if page.locator(MENU).count() and page.locator(MENU).last.is_visible():
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)


def expand(page, title, scope=MODAL):
    """Open the expansion panel titled ``title`` (Advanced parameters) when closed."""
    panel = (
        page.locator(
            f"{scope} .v-expansion-panel",
            has=page.locator(".v-expansion-panel-header", has_text=title),
        )
        .locator("visible=true")
        .last
    )
    wait_for(lambda: panel.count(), 15, f"the {title} panel")
    if "v-expansion-panel--active" not in (panel.get_attribute("class") or ""):
        panel.locator(".v-expansion-panel-header").first.click()
        page.wait_for_timeout(1000)


def select_value(page, label, scope=MODAL) -> str:
    box = _input_box(page, label, scope, ".v-select")
    return (
        box.locator(".v-select__selections").first.inner_text() if box.count() else ""
    )


def set_switch(page, label, on=True, scope=MODAL):
    box = _input_box(page, label, scope)
    if box.locator("input").first.is_checked() != on:
        box.locator(".v-input--selection-controls__input").first.click()
        page.wait_for_timeout(600)


def set_language(page, code="en"):
    """The rail's language selector (``mdi-translate``) set to ``code`` (a
    ``gui/messages`` folder: ``en``, ``es-ES``...). It opens a dialog listing
    "Spanish (es-ES)"..."""
    btn = page.locator(
        "button:has(i.mdi-translate), .v-list-item:has(i.mdi-translate)"
    ).first
    if not btn.count() or btn.inner_text().strip().lower() == code.lower():
        return
    if rail_dialog_visible(page):  # its overlay intercepts the click
        close_rail_dialog(page)
    btn.click()
    item = page.locator(f"{MODAL} .v-list-item", has_text=f"({code})").first
    wait_for(
        lambda: item.count() and item.is_visible(),
        15,
        f"{code} in the language selector",
    )
    item.click()
    wait_for(lambda: not modal_open(page), 15, "the language selector closed")
    page.wait_for_timeout(1500)


# ------------------------------------------------------------------ lists
#: A product-list row (``gui/widget/product_table._Row``): a grid div with a bottom border.
_ROWS_JS = """([scope, name, extra]) => {
    const rows = [...document.querySelectorAll(scope)].flatMap(s => [...s.querySelectorAll('div')])
      .filter(e => (e.getAttribute('style') || '').includes('display: grid') && e.offsetParent);
    const lines = e => e.innerText.split('\\n').map(x => x.trim()).filter(Boolean);
    return rows.map((e, i) => [i, lines(e)]).filter(([i, l]) => l.length && (name === null || l[0] === name)
      && (extra === null || l.includes(extra)));
}"""


def _scope(scope):
    return f"{RIGHT} .v-window-item--active" if scope == RIGHT else scope


def list_rows(page, scope=RIGHT) -> list:
    """Every visible list row of ``scope`` as its lines of text (header included)."""
    return [lines for _, lines in page.evaluate(_ROWS_JS, [_scope(scope), None, None])]


def row(page, name, extra=None, scope=RIGHT):
    """The locator of the visible list row whose first line is ``name`` (and
    with a line equal to ``extra``, a year), or None."""
    found = page.evaluate(_ROWS_JS, [_scope(scope), name, extra])
    if not found:
        return None
    # the JS indexes the visible grid divs in document order, as this locator does
    return (
        page.locator(_scope(scope))
        .locator("div[style*='display: grid']")
        .locator("visible=true")
        .nth(found[-1][0])
    )


def row_text(page, name, extra=None, scope=RIGHT) -> str:
    found = page.evaluate(_ROWS_JS, [_scope(scope), name, extra])
    return "\n".join(found[-1][1]) if found else ""


def row_action(page, name, label, extra=None, scope=RIGHT):
    """The action button ``label`` (its aria-label) on the row of ``name``,
    opening the row's ⋮ menu when the action is in there."""
    r = row(page, name, extra, scope)
    assert r is not None, f"no row {name} {extra or ''}"
    btn = r.locator(f'button[aria-label="{label}"]')
    if btn.count():
        return btn.first
    r.locator(
        f'button[aria-label="{t("widgets.product_table.action_more")}"]'
    ).first.click()
    page.wait_for_timeout(600)
    item = page.locator(
        f"{MENU} .v-list-item",
        has_text=re.compile(rf"^\s*{re.escape(label)}\s*$", re.I),
    ).first
    if not item.count():
        item = page.locator(MENU).get_by_text(label, exact=True).first
    return item


def wait_status(
    page, name, status="ready", extra=None, timeout=600, scope=RIGHT, fail=("failed",)
):
    """Wait until the row of ``name`` has a line ``status``; raise at once on
    a ``fail`` line (the row's error line is returned in the message)."""
    t0, txt = time.time(), ""
    while time.time() - t0 < timeout:
        txt = row_text(page, name, extra, scope)
        lines = [x.lower() for x in txt.split("\n")]
        if status in lines:
            return txt
        if any(f in lines for f in fail):
            raise Failed(f"{name} {extra or ''} failed: {txt}")
        time.sleep(2)
    raise AssertionError(
        f"timeout waiting for {name} {extra or ''} {status} (row: {txt!r})"
    )
