"""ProjectPanel: the Continue card, and a rename driven from the Manage list."""

import functools
import json
import threading
import time

import ipyvuetify as vw

from gui.i18n import t

t("common.cancel")  # warm the translator before the first render

from _notification_host import render_under_notifications  # noqa: E402

import gui.solara_app as app  # noqa: E402
from gui.scripts.project_io import list_projects, rename_project  # noqa: E402
from gui.store.state_manager import app_state  # noqa: E402


def _wait(check, timeout=10.0):
    """Poll until ``check()`` holds.

    The panel renders from worker threads too (the folder-size count, the
    rename task). A state change made while one of them is mid-render is
    drawn by that thread a moment later, not before the setter returns, so
    nothing here may be read or clicked straight after an action.
    """
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if check():
            return True
        time.sleep(0.02)
    return check()


def _found(rc, cls, match):
    """The first ``cls`` widget for which ``match`` holds, once it is rendered."""
    hit = []

    def look():
        hit[:] = [w for w in rc.find(cls).widgets if match(w)][:1]
        return bool(hit)

    assert _wait(look), f"no matching {cls.__name__} was rendered"
    return hit[0]


def _button(rc, label):
    return _found(rc, vw.Btn, lambda b: label in b.children)


def _icon_button(rc, icon):
    return _found(
        rc,
        vw.Btn,
        lambda b: any(
            isinstance(c, vw.Icon) and c.children == [icon] for c in b.children
        ),
    )


def _name_field(rc):
    return _found(
        rc, vw.TextField, lambda f: f.label == t("project.dialog_new_name_label")
    )


def _click_when_enabled(rc, label):
    """Click as a user can: only once the render that enables the button landed.

    Clicked earlier, the button still runs the handler of the previous render
    (the old name), which is a no-op.
    """
    assert _wait(lambda: not _button(rc, label).disabled)
    _button(rc, label).fire_event("click", None)


def _panel(tmp_path, monkeypatch):
    for name in ("alpha", "other"):
        (tmp_path / name).mkdir()
        (tmp_path / name / f"{name}_project.json").write_text(
            json.dumps({"project_name": name}), encoding="utf-8"
        )
    monkeypatch.setattr(app, "DATA_DIR", tmp_path)
    monkeypatch.setattr(
        app, "rename_project", functools.partial(rename_project, data_dir=tmp_path)
    )
    if app_state.project.value is not None:
        app_state.close_project_state()
    return render_under_notifications(lambda: app.ProjectPanel(), handle_error=False)


def test_continue_card_replaces_the_empty_state(tmp_path, monkeypatch):
    """With saved projects the start window offers Continue, not the empty state."""
    box, rc = _panel(tmp_path, monkeypatch)
    try:
        assert _button(rc, t("project.button_continue")) is not None
        assert not [
            w
            for w in rc.find(vw.Html).widgets
            if w.children == [t("project.empty_heading")]
        ]
    finally:
        rc.close()


def test_rename_from_the_manage_list(tmp_path, monkeypatch):
    """The row pencil opens a prefilled form; Rename moves the folder and the list."""
    box, rc = _panel(tmp_path, monkeypatch)
    try:
        _button(rc, t("project.manage_count", count=2)).fire_event("click", None)
        _icon_button(rc, "mdi-pencil-outline").fire_event("click", None)  # row "alpha"
        field = _name_field(rc)
        assert field.v_model == "alpha"  # prefilled with the current name
        assert _button(rc, t("project.button_rename")).disabled  # unchanged name

        field.v_model = "other"
        assert _button(rc, t("project.button_rename")).disabled  # taken

        field.v_model = "beta"
        _click_when_enabled(rc, t("project.button_rename"))

        def titles():
            return [w.children[0] for w in rc.find(vw.ListItemTitle).widgets]

        # the folder moved, and the open Manage list followed
        assert _wait(lambda: titles() == ["beta", "other"])
        assert list_projects(tmp_path) == ["beta", "other"]
    finally:
        rc.close()


def test_a_rename_in_flight_cannot_be_cancelled_or_started_twice(tmp_path, monkeypatch):
    """The rename runs in a background task: it takes seconds on SEPAL.

    While the move runs Cancel is disabled, and a second press does not start
    a second rename.
    """
    box, rc = _panel(tmp_path, monkeypatch)
    release, calls = threading.Event(), []

    def slow_rename(old, new):
        calls.append((old, new))
        release.wait(10)
        rename_project(old, new, data_dir=tmp_path)

    monkeypatch.setattr(app, "rename_project", slow_rename)

    def rename():
        return _button(rc, t("project.button_rename"))

    try:
        _button(rc, t("project.manage_count", count=2)).fire_event("click", None)
        _icon_button(rc, "mdi-pencil-outline").fire_event("click", None)
        field = _name_field(rc)
        field.v_model = "beta"
        _click_when_enabled(rc, t("project.button_rename"))

        assert _wait(lambda: _button(rc, t("common.cancel")).disabled)
        rename().fire_event("click", None)  # Enter, or a click that got through
        release.set()

        assert _wait(lambda: list_projects(tmp_path) == ["beta", "other"])
        assert calls == [("alpha", "beta")]
    finally:
        release.set()
        rc.close()


def test_new_refuses_a_saved_projects_name(tmp_path, monkeypatch):
    """A taken name cannot be created; the form offers to load that project."""
    box, rc = _panel(tmp_path, monkeypatch)
    try:
        _button(rc, t("project.button_new_project")).fire_event("click", None)
        field = _name_field(rc)
        field.v_model = "alpha"
        assert _button(rc, t("common.create")).disabled
        assert _button(rc, t("project.dialog_new_load_instead")) is not None
        field.v_model = "gamma"
        assert _wait(lambda: not _button(rc, t("common.create")).disabled)
    finally:
        rc.close()
