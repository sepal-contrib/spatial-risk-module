"""Which layers the New Derived Layer dialog offers as inputs (issue #77).

Edge and dist turn a binary (0/1) mask into a distance raster in metres, and
loss/gain compare two presence masks. A layer an edge/dist step produced is
neither, so it must not be offered as the input of another derived layer.
"""

from types import SimpleNamespace

import ipyvuetify as vw
import reacton
import solara

from gui.scripts import process_actions
from gui.widget.derived_layer_dialog import DerivedLayerDialog


def _var(name, year=None, tags=None, history=None):
    return SimpleNamespace(
        name=name, year=year, tags=tags or [], processing_history=history or []
    )


def _project():
    return SimpleNamespace(
        processed_variables={
            "forest_2010": _var("forest", 2010, history=["reprojected"]),
            "forest_2020": _var("forest", 2020, history=["reprojected"]),
            "roads": _var("roads", history=["rasterized"]),
            "loss_forest_2010_2020": _var(
                "loss_forest_2010_2020", tags=["loss", "change", "2010_2020"]
            ),
            "forest_dist_2010": _var(
                "forest_dist", 2010, history=["reprojected", "dist"]
            ),
            "forest_edge_2020": _var(
                "forest_edge", 2020, history=["reprojected", "edge"]
            ),
            "roads_dist": _var("roads_dist", history=["rasterized", "dist"]),
            # saved before processing_history existed: only the suffix tells
            "rivers_dist": SimpleNamespace(name="rivers_dist"),
        }
    )


def test_edge_dist_inputs_leave_out_distance_layers():
    """Masks and change layers stay; edge/dist outputs go, legacy ones too."""
    assert process_actions.postprocess_input_candidates(_project()) == [
        "forest_2010",
        "forest_2020",
        "roads",
        "loss_forest_2010_2020",
    ]


def test_change_inputs_leave_out_distance_layers():
    """An edge/dist output inherits its source's year but is not a mask."""
    assert process_actions.change_layer_candidates(_project()) == [
        "forest_2010",
        "forest_2020",
    ]


def test_the_dialog_offers_no_distance_layer_to_edge_or_dist():
    """The dist picker lists the same keys the helper returns."""
    box, rc = reacton.render(
        DerivedLayerDialog(
            project=solara.reactive(_project()),
            open_=solara.reactive(True),
            on_submit=lambda entry: None,
        ),
        handle_error=False,
    )
    try:
        op_select = next(
            s
            for s in rc.find(vw.Select).widgets
            if any(isinstance(i, dict) and i.get("value") == "dist" for i in s.items)
        )
        op_select.v_model = "dist"
        pickers = [s for s in rc.find(vw.Select).widgets if s is not op_select]
        assert len(pickers) == 1
        assert pickers[0].items == [
            "forest_2010",
            "forest_2020",
            "roads",
            "loss_forest_2010_2020",
        ]
    finally:
        rc.close()
