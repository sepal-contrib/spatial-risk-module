"""JNR predicts other periods with its training-period per-class rates.

The JNR benchmark (riskmapjnr ``deforate_model``; deforisk's validation and
forecast steps) takes the relative rate of each vulnerability class from the
model's own period and only quantity-adjusts it to the predicted period. The
app used each period's own observed rates instead, so scoring a JNR prediction
against its own period leaked the truth into the prediction.
"""

import types

import numpy as np
import pandas as pd
import pytest

rasterio = pytest.importorskip("rasterio")
from rasterio.transform import from_origin  # noqa: E402

from spatialrisk.mlmodels import JNRBenchmarkModel  # noqa: E402


def _tif(path, arr):
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=arr.shape[0],
        width=arr.shape[1],
        count=1,
        dtype=arr.dtype,
        crs="EPSG:3857",
        transform=from_origin(0, arr.shape[0] * 30, 30, 30),
    ) as dst:
        dst.write(arr, 1)
    return path


def _dataset(folder, name, p_near, p_far, seed):
    """Forest everywhere; near-edge pixels lose forest at p_near, far at p_far."""
    folder.mkdir()
    h, w = 40, 40
    edge = np.where(np.arange(w) < 20, 30.0, 300.0)[None, :].repeat(h, 0)
    p = np.where(edge < 100, p_near, p_far)
    defor = (np.random.default_rng(seed).random((h, w)) < p).astype("uint8")

    def var(n, a):
        return types.SimpleNamespace(name=n, path=_tif(folder / f"{n}.tif", a))

    return types.SimpleNamespace(
        name=name,
        target=var("loss", defor),
        features=[
            var("forest", np.ones((h, w), "uint8")),
            var("forest_edge", edge.astype("float32")),
            var("subj", np.ones((h, w), "uint16")),
        ],
    )


def test_other_period_uses_training_rates(tmp_path):
    """Validation rates are the training ones, scaled to validation's total."""
    cal = _dataset(tmp_path / "cal", "calibration", 0.4, 0.05, 0)
    # Validation flips which class loses more: its own rates would rank the
    # classes the other way round.
    val = _dataset(tmp_path / "val", "validation", 0.05, 0.4, 1)
    model = JNRBenchmarkModel(
        name="m",
        dataset_name="calibration",
        dist_thresh=100.0,
        dist_bins=[0.0, 100.0, 1000.0],
    )
    model.project = types.SimpleNamespace(
        folders=types.SimpleNamespace(rmj_bm=tmp_path / "rmj_bm")
    )

    table = model.training_rates(cal, 5)
    assert model.training_rates(cal, 5) == table  # built once, then reused
    assert table in model.output_files()

    pred_tab = tmp_path / "val_tab.csv"
    model._map_and_rates(val, tmp_path / "val.tif", pred_tab, 5, table)
    train = pd.read_csv(table).set_index("cat")
    pred = pd.read_csv(pred_tab).set_index("cat")

    assert set(pred.index) == set(train.index)
    np.testing.assert_allclose(pred["rate_mod"], train.loc[pred.index, "rate_mod"])
    # Quantity adjustment: the expected total is validation's observed total.
    assert np.isclose((pred["nfor"] * pred["rate_abs"]).sum(), pred["ndefor"].sum())
    # The class calibration deforested most stays the riskiest, although
    # validation's own observed rates rank it lowest.
    top = train["rate_mod"].idxmax()
    assert pred["rate_abs"].idxmax() == top
    assert pred["rate_obs"].idxmin() == top

    # Evaluation feeds the prediction's (already merged) table back in as the
    # model table; the training rates must survive the second merge.
    from spatialrisk.rmj import deforrate

    again = deforrate.defrate_per_class(
        defor_file=val.target.path,
        forest_file=val.features[0].path,
        vulnerability_file=tmp_path / "val.tif",
        time_interval=5,
        deforate_model=pred_tab,
    ).set_index("cat")
    np.testing.assert_allclose(again["rate_mod"], pred["rate_mod"])
