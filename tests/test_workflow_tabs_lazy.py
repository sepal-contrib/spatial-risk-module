"""WorkflowTabs builds a step's tile on its first visit, then keeps it mounted.

Every tile used to stay mounted, so a project load built ~1,760 widgets and each
project change reconciled all of them. AoiTile owns the AOI restore on load and
the draw control on the shared map, so it is built from the start. Kept, not
rebuilt per visit: a rebuild is 0.8-2.4 s in the browser (Process: 571 widgets),
and pysepal's guidance is to keep right-panel tiles mounted and hidden.
A project switch drops the kept tiles of every step but AOI and the open one.
"""

import pytest
import reacton
import solara

import gui.solara_app as solara_app

TILES = [
    "AoiTile",
    "VariablesTile",
    "ProcessTile",
    "PostProcessTile",
    "DatasetTile",
    "SamplingTile",
    "TrainTile",
    "InferenceTile",
    "EvaluationTile",
]


_open = []


@pytest.fixture(autouse=True)
def _close_renders():
    """A render left open re-renders on a later test's signal, into its stubs."""
    yield
    while _open:
        _open.pop().close()


def _render(monkeypatch):
    """Render WorkflowTabs with recording stub tiles; return (log, navigate)."""
    log = []
    nav = {}

    def stub(name):
        @solara.component
        def Tile(**kwargs):
            def effect():
                log.append(("mount", name))
                return lambda: log.append(("unmount", name))

            solara.use_effect(effect, [])
            solara.Text(name)

        return Tile

    for name in TILES:
        monkeypatch.setattr(solara_app, name, stub(name))

    @solara.component
    def Header(on_navigate, **kwargs):
        nav["go"] = on_navigate
        solara.Text("header")

    monkeypatch.setattr(solara_app, "PipelineHeader", Header)
    monkeypatch.setattr(
        solara_app, "sync_draw_control_visibility", lambda *a, **k: False
    )
    _, rc = reacton.render(
        solara_app.WorkflowTabs(map_=object(), gee_interface=None),
        handle_error=False,
    )
    _open.append(rc)
    return log, nav["go"]


def _mounted(log):
    """Names whose last recorded event is a mount."""
    state = {}
    for event, name in log:
        state[name] = event
    return {n for n, e in state.items() if e == "mount"}


def test_only_aoi_mounted_initially(monkeypatch):
    """The first render builds the AOI step only."""
    log, _ = _render(monkeypatch)
    assert _mounted(log) == {"AoiTile"}


def test_steps_mount_on_first_visit_and_stay(monkeypatch):
    """A step builds when first opened and is kept (hidden) after leaving it."""
    log, go = _render(monkeypatch)
    go(4)
    assert _mounted(log) == {"AoiTile", "DatasetTile"}
    go(6)
    go(4)
    assert _mounted(log) == {"AoiTile", "DatasetTile", "TrainTile"}
    assert not [e for e in log if e[0] == "unmount"]
    assert log.count(("mount", "DatasetTile")) == 1


def test_aoi_tile_mounted_on_every_step(monkeypatch):
    """No navigation ever unmounts AoiTile."""
    log, go = _render(monkeypatch)
    for i in range(len(TILES)):
        go(i)
    assert ("unmount", "AoiTile") not in log
    assert "AoiTile" in _mounted(log)


def test_a_project_switch_keeps_only_aoi_and_the_open_step(monkeypatch):
    """Tiles kept for the previous project are dropped, not rebuilt, on a load.

    Otherwise a load after visiting every step rebuilds all nine against the
    new project in one go, which is the cost building lazily removes.
    """
    from gui.store.state_manager import app_state

    log, go = _render(monkeypatch)
    go(4)
    go(6)
    signal = app_state.project_loaded_signal
    signal.set(signal.value + 1)
    assert _mounted(log) == {"AoiTile", "TrainTile"}
    assert ("unmount", "AoiTile") not in log
    assert ("unmount", "TrainTile") not in log
    go(4)  # built again on the next visit
    assert _mounted(log) == {"AoiTile", "DatasetTile", "TrainTile"}
