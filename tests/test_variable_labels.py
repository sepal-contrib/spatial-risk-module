"""Tests for gui.scripts.variable_labels."""

from gui.i18n import t
from gui.scripts.variable_labels import raster_type_label
from spatialrisk.variables.models import RasterType


def test_raster_type_label_translates_enum_and_str():
    """Both the enum and its stored string show the catalogue name; others pass."""
    assert raster_type_label(RasterType.categorical) == t(
        "common.raster_type.categorical"
    )
    assert raster_type_label("continuous") == t("common.raster_type.continuous")
    assert raster_type_label("—") == "—"
    assert raster_type_label(None) is None
