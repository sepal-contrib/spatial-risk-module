"""WorkflowTabs renders only the active step's tile; AoiTile always stays mounted.

Every tile used to stay mounted, so a project load built ~1,760 widgets and each
project change reconciled all of them. AoiTile owns the AOI restore on load and
the draw control on the shared map, so it must survive every navigation.
"""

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
    reacton.render(
        solara_app.WorkflowTabs(map_=object(), gee_interface=None),
        handle_error=False,
    )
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


def test_navigating_mounts_target_and_unmounts_previous(monkeypatch):
    """Moving between steps swaps the step tile, keeping AoiTile."""
    log, go = _render(monkeypatch)
    go(4)
    assert _mounted(log) == {"AoiTile", "DatasetTile"}
    go(6)
    assert ("unmount", "DatasetTile") in log
    assert _mounted(log) == {"AoiTile", "TrainTile"}


def test_aoi_tile_mounted_on_every_step(monkeypatch):
    """No navigation ever unmounts AoiTile."""
    log, go = _render(monkeypatch)
    for i in range(len(TILES)):
        go(i)
    assert ("unmount", "AoiTile") not in log
    assert "AoiTile" in _mounted(log)
