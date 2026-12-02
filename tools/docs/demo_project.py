"""Build the user guide's demo project, ``martinique``, through the app's UI.

    <defo-alerts env>/bin/python -m tools.docs.demo_project \\
        --data-dir ~/spatial_risk_scratch/docs/demo [--port 8931] [--only stage,...] [--headed]

Starts the app (``walklib.start_server``: ``solara run gui/solara_app.py`` in
the ``spatial_risk_pysepalv4`` env, ``SPATIAL_RISK_DATA_DIR`` = ``--data-dir``,
the machine's own Earth Engine credentials) and drives it with Playwright the
way a user builds the project of the guide's *Use case* chapter: project,
AOI, variables (added and downloaded), harmonization, derived layers,
datasets, sampling, five models, inference, evaluation and allocation.

Every stage is skipped when its output is in the project's manifest
(``<data-dir>/martinique/martinique_project.json``), so a run that failed or
was stopped is simply run again; ``--only`` runs the named stages whatever the
manifest says. The project is saved (Project → Save) after every stage.

``<data-dir>/_build/`` gets ``report.json`` (per stage: status, seconds and
key facts), one screenshot per stage and ``server.log``. Never commit it.
``~/.sepal-ui-config`` (theme, language) is restored at the end.
"""

import argparse
import json
import re
import shutil
import sys
import time
import traceback
from pathlib import Path

from playwright.sync_api import sync_playwright

try:
    from tools.docs import walklib as w
except ImportError:  # run as a script
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.docs import walklib as w

PROJECT = "martinique"
COUNTRY = "Martinique"
FOREST = "Forest cover (JRC TMF)"
#: TMF forest starts in 2001 in the app (the tutorial's 2000 is not offered).
YEARS = ("2001", "2010", "2020")
#: (catalogue key of the predefined layer, year or None, name the app saves it as)
VARIABLES = [("vars.predefined.forest_tmf", y, f"forest_tmf_{y}") for y in YEARS] + [
    ("vars.predefined.subj", None, "subj"),
    ("vars.predefined.altitude", None, "altitude"),
    ("vars.predefined.slope", None, "slope"),
    ("vars.predefined.roads", None, "roads"),
    ("vars.predefined.rivers", None, "rivers"),
    ("vars.predefined.towns", "2010", "towns_2010"),
    ("vars.predefined.protected_area", None, "protected_area"),
]
EPSG = "EPSG:5490"
LONG = 3 * 3600


# ------------------------------------------------------------------ manifest
def manifest(data: Path):
    path = data / PROJECT / f"{PROJECT}_project.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def mget(data, key):
    return (manifest(data) or {}).get(key) or {}


def downloaded(data) -> set:
    """Keys of the raw variables that have a local file (cloud ones are recipes)."""
    return set(mget(data, "raw_variables"))


def all_variables(data) -> set:
    return downloaded(data) | set(mget(data, "cloud_variables"))


# ------------------------------------------------------------------ stages
def st_project(page, rec, ctx):
    w.create_project(page, PROJECT)


def st_aoi(page, rec, ctx):
    w.goto_step(page, "workflow.tab_aoi")
    # The AOI selector is pysepal's AoiView: its labels are pysepal's catalogue.
    w.select(page, "AOI selection method", "Country/Province", scope=w.RIGHT)
    w.select(page, "Country/Province", COUNTRY, scope=w.RIGHT, timeout=120)
    w.button(page, re.compile(r"^\s*select aoi\s*$", re.I), w.RIGHT).click()
    w.wait_for(lambda: "MTQ" in w.active_step(page), 120, "the AOI selected")
    page.wait_for_timeout(3000)
    rec["aoi_badge"] = w.active_step(page).split("\n")


def add_variable(page, label_key, year, name):
    w.button(page, w.en_rx("tiles.variables.add_variable_button"), w.RIGHT).click()
    w.wait_for(lambda: w.modal_open(page), 15, "the Add Variable dialog")
    page.wait_for_timeout(800)
    w.select(page, w.en("vars.modal.predefined_variable_label"), w.en(label_key))
    page.wait_for_timeout(1500)
    if year:
        w.fill(page, w.en("vars.modal.predefined_year_label"), year)
        page.wait_for_timeout(1000)
    w.wait_for(
        lambda: f"'{name}'" in w.modal_text(page), 30, f"the dialog announcing {name}"
    )
    w.click_when_enabled(
        page, w.button(page, w.en_rx("common.add"), w.MODAL), 120, "Add"
    )
    w.wait_for(lambda: not w.modal_open(page), 120, f"{name} added")
    page.wait_for_timeout(1500)


def st_variables(page, rec, ctx):
    w.goto_step(page, "workflow.tab_variables")
    have = all_variables(ctx["data"])
    for key, year, name in VARIABLES:
        if name in have:
            continue
        add_variable(page, key, year, name)
    w.save_project(page)
    w.goto_step(page, "workflow.tab_variables")
    btn = w.button(page, w.en_rx("tiles.variables.download_button"), w.RIGHT)
    if btn.count():
        rec["download_button"] = btn.inner_text()
        t0 = time.time()
        btn.click()
        page.wait_for_timeout(1500)
        if w.modal_open(page):  # some files exist already: keep them
            w.button(
                page, w.en_rx("tiles.variables.confirm_overwrite_keep"), w.MODAL
            ).click()
        w.wait_for(
            lambda: all(
                r[-1] != "pending" and "running" not in r and "queued" not in r
                for r in w.list_rows(page)[1:]
            )
            and not w.button(
                page, w.en_rx("tiles.variables.download_button"), w.RIGHT
            ).count(),
            LONG,
            "the downloads",
            poll=5,
        )
        rec["download_seconds"] = round(time.time() - t0)
    rec["rows"] = w.list_rows(page)[1:]
    w.shot(page, ctx["shots"], "variables")


def st_harmonization(page, rec, ctx):
    w.goto_step(page, "workflow.tab_process")
    if not mget(ctx["data"], "base_raster"):
        page.locator(f"{w.RIGHT} .v-window-item--active").get_by_text(
            w.en("tiles.process.reference_unset")
        ).first.click()
        w.wait_for(lambda: w.modal_open(page), 15, "the Reference & projection dialog")
        page.wait_for_timeout(1000)
        w.select(
            page, w.en("tiles.process.base_raster_label"), f"forest_tmf_{YEARS[0]}"
        )
        epsg = w._input_box(page, w.en("tiles.process.epsg_label"), w.MODAL)
        resolution = (
            w._input_box(page, w.en("tiles.process.resolution_label"), w.MODAL)
            .locator("input")
            .first
        )
        w.wait_for(
            lambda: resolution.input_value(), 120, "the resolution read from the layer"
        )
        rec["resolution_filled"] = resolution.input_value()
        # what the ⌖ icon suggests, for the report; then the tutorial's projection typed in
        epsg.locator(
            f'button[aria-label="{w.en("tiles.process.auto_utm_tooltip")}"]'
        ).click()
        w.wait_for(
            lambda: epsg.locator("input").first.input_value(), 120, "the UTM suggestion"
        )
        rec["utm_suggested"] = epsg.locator("input").first.input_value()
        w.fill(page, w.en("tiles.process.epsg_label"), EPSG)
        page.wait_for_timeout(1000)
        w.shot(page, ctx["shots"], "harmonization_reference")
        w.click_when_enabled(
            page,
            w.button(page, w.en_rx("tiles.process.set_base_button"), w.MODAL),
            60,
            "Set reference",
        )
        w.wait_for(
            lambda: not w.modal_open(page),
            300,
            f"the reference set (dialog: {w.modal_text(page)[-300:]})",
        )
        page.wait_for_timeout(2000)
    btn = w.button(page, w.en_rx("tiles.process.harmonize_all_button"), w.RIGHT)
    w.wait_for(
        lambda: btn.count() and btn.is_enabled(), 120, "Harmonize N pending enabled"
    )
    rec["harmonize_button"] = btn.inner_text()
    t0 = time.time()
    btn.click()
    page.wait_for_timeout(3000)
    w.wait_for(
        lambda: all(r[-1] == "ready" for r in w.list_rows(page)[1:]),
        LONG,
        "every row ready",
        poll=3,
    )
    rec["harmonize_seconds"] = round(time.time() - t0)
    base = mget(ctx["data"], "base_raster") or {}
    rec["reference"] = (
        page.locator(f"{w.RIGHT} .v-window-item--active").inner_text().split("\n")[1:3]
    )
    rec["grid_signature"] = base.get("grid_signature")


#: (operation key, {field label key: harmonized variable}) of the Derived layers step
DERIVED = (
    (
        "op_label_loss",
        {"start_layer_label": "forest_tmf_2001", "end_layer_label": "forest_tmf_2010"},
    ),
    (
        "op_label_loss",
        {"start_layer_label": "forest_tmf_2010", "end_layer_label": "forest_tmf_2020"},
    ),
    ("op_label_edge", {"processed_variable_label": "forest_tmf_2001"}),
    ("op_label_edge", {"processed_variable_label": "forest_tmf_2010"}),
    ("op_label_dist", {"processed_variable_label": "roads"}),
    ("op_label_dist", {"processed_variable_label": "rivers"}),
    ("op_label_dist", {"processed_variable_label": "towns_2010"}),
)
DERIVED_EXPECTED = (
    "loss_forest_tmf_2001_2010",
    "loss_forest_tmf_2010_2020",
    "forest_tmf_edge_2001",
    "forest_tmf_edge_2010",
    "roads_dist",
    "rivers_dist",
    "towns_dist_2010",
)


def derived_names(data) -> set:
    raw = set(mget(data, "raw_variables"))
    return set(mget(data, "processed_variables")) - raw


def st_derived(page, rec, ctx):
    w.goto_step(page, "workflow.tab_postprocess")
    have = derived_names(ctx["data"])
    rec["created"] = []
    for op, fields in DERIVED:
        w.button(page, w.en_rx("tiles.postprocess.new_button"), w.RIGHT).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the New derived layer dialog")
        page.wait_for_timeout(800)
        w.select(
            page,
            w.en("tiles.postprocess.operation_label"),
            w.en(f"tiles.postprocess.{op}"),
        )
        for label, value in fields.items():
            w.select(page, w.en(f"tiles.postprocess.{label}"), value)
        page.wait_for_timeout(800)
        found = re.search(
            w.en_rx("tiles.postprocess.output_preview").pattern.replace(".*?", "(.*?)"),
            w.modal_text(page),
            re.I,
        )
        name = found.group(1) if found else None
        if (
            name and re.sub(r" \((\d{4})\)$", r"_\1", name) in have
        ):  # "forest_tmf_edge (2001)"
            w.button(page, w.en_rx("common.cancel"), w.MODAL).click()
            w.wait_for(lambda: not w.modal_open(page), 15, "the dialog closed")
            continue
        rec["created"].append(name)
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 60, f"Add {name}"
        )
        w.wait_for(lambda: not w.modal_open(page), 60, f"{name} submitted")
        page.wait_for_timeout(1500)
    t0 = time.time()
    w.wait_for(
        lambda: all(r[-1] == "ready" for r in w.list_rows(page)[1:]),
        LONG,
        "every derived layer ready",
        poll=3,
    )
    rec["wait_seconds"] = round(time.time() - t0)
    rec["rows"] = w.list_rows(page)[1:]


FEATURES = [
    "forest_tmf ({y})",
    "forest_tmf_edge ({y})",
    "subj",
    "altitude",
    "slope",
    "roads_dist",
    "rivers_dist",
    "towns_dist",
    "protected_area",
]
#: name -> (target, start year of the features)
DATASETS = {
    "calibration": ("loss_forest_tmf_2001_2010", "2001"),
    "validation": ("loss_forest_tmf_2010_2020", "2010"),
}


def st_datasets(page, rec, ctx):
    w.goto_step(page, "workflow.tab_dataset")
    have = set(mget(ctx["data"], "datasets"))
    target_l, features_l = w.en("tiles.dataset.target_variable_label"), w.en(
        "tiles.dataset.feature_variables_label"
    )
    name_l = w.en("tiles.dataset.dataset_name_label")
    if "calibration" not in have:
        target, y = DATASETS["calibration"]
        w.button(page, w.en_rx("tiles.dataset.new_button"), w.RIGHT).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the New dataset dialog")
        page.wait_for_timeout(800)
        w.select(page, target_l, target)
        w.select(page, features_l, [f.format(y=y) for f in FEATURES])
        w.fill(page, name_l, "calibration")
        w.shot(page, ctx["shots"], "datasets_calibration_dialog")
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 30, "Add"
        )
        w.wait_for(lambda: not w.modal_open(page), 60, "calibration added")
        page.wait_for_timeout(1500)
    if "validation" not in have:
        target, y = DATASETS["validation"]
        old = DATASETS["calibration"][1]
        w.row_action(
            page, "calibration", w.en("widgets.product_table.action_duplicate")
        ).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the Duplicate dataset dialog")
        page.wait_for_timeout(1000)
        w.select(page, target_l, target)
        w.select(
            page,
            features_l,
            [f"forest_tmf ({old})", f"forest_tmf_edge ({old})"],
            toggle=True,
        )
        w.select(page, features_l, [f"forest_tmf ({y})", f"forest_tmf_edge ({y})"])
        w.fill(page, name_l, "validation")
        page.wait_for_timeout(500)
        rec["validation_dialog"] = w.modal_text(page)
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 30, "Add"
        )
        w.wait_for(lambda: not w.modal_open(page), 60, "validation added")
        page.wait_for_timeout(1500)
    rec["rows"] = w.list_rows(page)[1:]


SAMPLE = "sample_2001_2010"


def st_sampling(page, rec, ctx):
    w.goto_step(page, "workflow.tab_sampling")
    if SAMPLE not in mget(ctx["data"], "samples") and not w.row(page, SAMPLE):
        w.button(page, w.en_rx("tiles.sampling.new_button"), w.RIGHT).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the New sampling design dialog")
        page.wait_for_timeout(800)
        w.select(page, w.en("tiles.sampling.strategy_label"), "stratified")
        w.select(
            page,
            w.en("tiles.sampling.raster_variable_label_strata"),
            DATASETS["calibration"][0],
        )
        w.select(page, w.en("tiles.sampling.mask_variable_label"), "forest_tmf (2001)")
        w.select(page, w.en("tiles.sampling.allocation_label"), "deforisk")
        n = (
            w._input_box(page, w.en("tiles.sampling.n_samples_label"), w.MODAL)
            .locator("input")
            .first
        )
        rec["n_samples_default"] = n.input_value()
        w.fill(page, w.en("tiles.sampling.n_samples_label"), "10000")
        w.button(page, re.compile(r"^\s*advanced\s*$", re.I), w.MODAL).click()
        page.wait_for_timeout(800)
        seed = (
            w._input_box(page, w.en("tiles.sampling.seed_label"), w.MODAL)
            .locator("input")
            .first
        )
        rec["seed_default"] = seed.input_value()
        w.fill(page, w.en("tiles.sampling.seed_label"), "1234")
        w.fill(page, w.en("tiles.sampling.sample_name_label"), SAMPLE)
        page.wait_for_timeout(800)
        w.shot(page, ctx["shots"], "sampling_dialog")
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 30, "Add"
        )
        w.wait_for(lambda: not w.modal_open(page), 60, f"{SAMPLE} submitted")
    t0 = time.time()
    rec["row"] = w.wait_status(page, SAMPLE, "ready", timeout=LONG)
    rec["wait_seconds"] = round(time.time() - t0)
    rec["manifest"] = {
        k: v
        for k, v in (mget(ctx["data"], "samples").get(SAMPLE) or {}).items()
        if k
        in ("strategy", "n_samples", "allocation", "seed", "n_total", "class_counts")
    }


def _m(dotted):
    return w.en(f"models.{dotted}")


def MODELS():
    """key -> (Model label, {select label: value}, {advanced field label: value}, drop C(forest_tmf) from the
    formula). A function: the labels are read from the catalogue."""
    far = {
        w.en("tiles.train.dataset_select_label"): "calibration",
        w.en("tiles.train.sample_select_label"): SAMPLE,
    }
    jnr = {
        w.en("tiles.train.dataset_select_label"): "calibration",
        _m("jnr.params.defor_var.label"): DATASETS["calibration"][0],
        _m("jnr.params.forest_edge_var.label"): "forest_tmf_edge",
        _m("jnr.params.forest_var.label"): "forest_tmf",
    }
    return {
        "jnr_v1": (
            _m("jnr.label"),
            {**jnr, _m("jnr.params.subj_var.label"): "subj"},
            {},
            False,
        ),
        "mw_v1": (
            _m("mw.label"),
            jnr,
            {_m("mw.params.win_size_list.label"): "11, 21"},
            False,
        ),
        "glm_v1": (_m("glm.label"), far, {}, True),
        "rf_v1": (_m("rf.label"), far, {}, True),
        "icar_v1": (_m("icar.label"), far, {}, True),
    }


MODEL_KEYS = ("jnr_v1", "mw_v1", "glm_v1", "rf_v1", "icar_v1")


def train_model(page, rec, key, label, fields, advanced, drop_forest):
    """New model → the family, its selects, its advanced fields, name v1 → Add."""
    w.button(page, w.en_rx("tiles.train.new_button"), w.RIGHT).click()
    w.wait_for(lambda: w.modal_open(page), 15, "the New model dialog")
    page.wait_for_timeout(800)
    w.select(page, w.en("tiles.train.model_select_label"), label)
    page.wait_for_timeout(1000)
    for field, value in fields.items():
        w.select(page, field, value)
        page.wait_for_timeout(500)
    if advanced or drop_forest:
        w.expand(page, w.en("tiles.train.advanced_parameters_header"))
    for field, value in advanced.items():
        box = w._input_box(page, field, w.MODAL).locator("input").first
        rec.setdefault("advanced_defaults", {})[f"{key}: {field}"] = box.input_value()
        w.fill(page, field, value)
    if drop_forest:
        area = (
            w._input_box(page, w.en("tiles.train.formula_label"), w.MODAL)
            .locator("textarea, input")
            .first
        )
        w.wait_for(lambda: "~" in area.input_value(), 120, "the formula generated")
        before = area.input_value()
        after = re.sub(r"\s*\+\s*C\(forest_tmf\)", "", before)
        after = re.sub(r"~\s*C\(forest_tmf\)\s*\+\s*", "~ ", after)
        area.fill(after)
        area.dispatch_event("change")
        page.wait_for_timeout(800)
        rec.setdefault("formulas", {})[key] = {"default": before, "used": after}
    name = (
        w._input_box(page, w.en("tiles.train.model_name_label"), w.MODAL)
        .locator("input")
        .first
    )
    assert name.input_value() == "v1", name.input_value()
    w.wait_for(
        lambda: f"'{key}'" in w.modal_text(page), 15, f"the dialog announcing {key}"
    )
    text = w.modal_text(page)
    warning = [ln for ln in text.split("\n") if "could take about" in ln]
    if warning:
        rec.setdefault("warnings", {})[key] = warning
    w.shot(page, rec["_shots"], f"train_{key}_dialog")
    w.click_when_enabled(
        page, w.button(page, w.en_rx("common.add"), w.MODAL), 60, f"Add {key}"
    )
    page.wait_for_timeout(1500)
    if w.modal_open(page) and w.en(
        "tiles.train.confirm_overwrite_title"
    ) in w.modal_text(page):
        raise AssertionError(f"{key} exists already")
    w.wait_for(
        lambda: not w.modal_open(page),
        60,
        f"{key} submitted (dialog: {w.modal_text(page)[-400:]})",
    )


def st_train(page, rec, ctx):
    w.goto_step(page, "workflow.tab_train")
    rec["_shots"] = ctx["shots"]
    rec["seconds"] = {}
    for key, (label, fields, advanced, drop) in MODELS().items():
        if key in mget(ctx["data"], "models"):
            continue
        txt = w.row_text(page, key)
        if not txt or "failed" in txt.split("\n"):
            if (
                txt
            ):  # a failed run of an earlier build: run it again under the same name
                w.row_action(
                    page, key, w.en("widgets.product_table.action_delete")
                ).click()
                page.wait_for_timeout(800)
                if w.modal_open(page):
                    page.locator(f"{w.MODAL} {w.ENTER_BUTTON}").locator(
                        "visible=true"
                    ).last.click()
                    page.wait_for_timeout(1500)
            train_model(page, rec, key, label, fields, advanced, drop)
        t0 = time.time()
        rec.setdefault("rows", {})[key] = w.wait_status(
            page, key, "ready", timeout=LONG
        )
        rec["seconds"][key] = round(time.time() - t0)
        w.save_project(page)
        w.goto_step(page, "workflow.tab_train")
    rec.pop("_shots")
    jnr = mget(ctx["data"], "models").get("jnr_v1") or {}
    rec["jnr_distance_threshold_m"] = jnr.get("dist_thresh")
    rec["jnr_percent_deforestation_within"] = (jnr.get("stats") or {}).get(
        "perc_thresh"
    )


#: (trained model, dataset, mask layer or None). JNR/MW only on the dataset holding their forest-loss layer.
PREDICTIONS = (
    [("jnr_v1", "calibration", None), ("mw_v1", "calibration", None)]
    + [(m, "calibration", "forest_tmf (2001)") for m in ("glm_v1", "rf_v1", "icar_v1")]
    + [(m, "validation", "forest_tmf (2010)") for m in ("glm_v1", "rf_v1", "icar_v1")]
)


def prediction_runs(data) -> set:
    """(model, dataset) of the predictions in the manifest."""
    out = set()
    for key, p in mget(data, "predictions").items():
        m, _, rest = key.partition("__")
        out.add((m, rest.split("__")[0].split("_w")[0]))
    return out


def st_inference(page, rec, ctx):
    w.goto_step(page, "workflow.tab_inference")
    rec["seconds"], rec["names"] = {}, {}
    for model, dataset, mask in PREDICTIONS:
        if (model, dataset) in prediction_runs(ctx["data"]):
            continue
        w.button(page, w.en_rx("tiles.inference.new_button"), w.RIGHT).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the New prediction dialog")
        page.wait_for_timeout(800)
        w.select(page, w.en("tiles.inference.model_select_label"), model)
        page.wait_for_timeout(800)
        w.select(page, w.en("tiles.inference.dataset_select_label"), dataset)
        page.wait_for_timeout(1000)
        windows = w.en("tiles.inference.windows_label")
        if w._input_box(page, windows, w.MODAL, ".v-select").count():
            rec.setdefault("windows", {})[model] = w.select_value(page, windows)
        if mask:
            rec.setdefault("mask_default", {})[f"{model} {dataset}"] = w.select_value(
                page, w.en("tiles.inference.mask_layer_label")
            )
            w.select(page, w.en("tiles.inference.mask_layer_label"), mask)
        page.wait_for_timeout(800)
        name = (
            w._input_box(page, w.en("tiles.inference.pred_name_label"), w.MODAL)
            .locator("input")
            .first.input_value()
        )
        rec["names"][f"{model} {dataset}"] = name
        w.shot(page, ctx["shots"], f"inference_{model}_{dataset}_dialog")
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 60, f"Add {name}"
        )
        w.wait_for(
            lambda: not w.modal_open(page),
            60,
            f"{name} submitted (dialog: {w.modal_text(page)[-400:]})",
        )
        page.wait_for_timeout(1500)
        t0 = time.time()
        w.wait_for(
            lambda: prediction_runs_on_screen(page, model, dataset),
            LONG,
            f"{model} on {dataset} ready",
            poll=3,
        )
        rec["seconds"][f"{model} {dataset}"] = round(time.time() - t0)
        w.save_project(page)
        w.goto_step(page, "workflow.tab_inference")
    rec["rows"] = w.list_rows(page)[1:]


def prediction_runs_on_screen(page, model, dataset):
    """Whether the rows of ``model`` on ``dataset`` are all ready (raise on a failed one)."""
    rows = [r for r in w.list_rows(page)[1:] if r[0].startswith(f"{model}__{dataset}")]
    if any("failed" in r for r in rows):
        raise w.Failed(f"{model} on {dataset} failed: {rows}")
    return rows and all("ready" in r for r in rows)


TRUTH, TRUTH_FOREST, CSIZES = DATASETS["validation"][0], "forest_tmf (2010)", "50, 100"


def evaluation(data):
    """The evaluation record of the validation truth, or None."""
    runs = [
        r for r in mget(data, "evaluations").values() if r.get("truth_tag") == TRUTH
    ]
    return runs[-1] if runs else None


def st_evaluation(page, rec, ctx):
    w.goto_step(page, "workflow.tab_evaluation")
    if not any(r and TRUTH in " ".join(r) for r in w.list_rows(page)[1:]):
        w.button(page, w.en_rx("tiles.evaluation.new_button"), w.RIGHT).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the New evaluation dialog")
        page.wait_for_timeout(800)
        w.select(page, w.en("tiles.evaluation.truth_label"), TRUTH)
        page.wait_for_timeout(1000)
        w.select(page, w.en("tiles.evaluation.forest_label"), TRUTH_FOREST)
        interval = (
            w._input_box(page, w.en("tiles.evaluation.interval_label"), w.MODAL)
            .locator("input")
            .first
        )
        rec["interval_filled"] = interval.input_value()
        w.fill(page, w.en("tiles.evaluation.csizes_label"), CSIZES)
        page.wait_for_timeout(800)
        w.shot(page, ctx["shots"], "evaluation_dialog")
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 60, "Add"
        )
        w.wait_for(
            lambda: not w.modal_open(page),
            60,
            f"the evaluation submitted (dialog: {w.modal_text(page)[-400:]})",
        )
        page.wait_for_timeout(2000)
    t0 = time.time()

    def finished():
        rows = [r for r in w.list_rows(page)[1:] if TRUTH in " ".join(r)]
        if any("failed" in r for r in rows):
            raise w.Failed(f"evaluation failed: {rows}")
        return (
            rows
            and all("running" not in r and "queued" not in r for r in rows)
            and rows
        )

    rec["rows"] = w.wait_for(finished, LONG, "the evaluation finished", poll=3)
    rec["wait_seconds"] = round(time.time() - t0)
    w.save_project(page)
    run = evaluation(ctx["data"]) or {}
    rec["record"] = {
        k: run.get(k)
        for k in ("name", "truth_tag", "time_interval", "csizes", "prediction_keys")
    }
    rec["table"] = [
        {
            k: i.get(k)
            for k in (
                "model",
                "csize_coarse_grid",
                "ncell",
                "MedAE",
                "R2",
                "RMSE",
                "wRMSE",
            )
        }
        for i in sorted(
            run.get("indices") or [], key=lambda i: (i["csize_coarse_grid"], i["wRMSE"])
        )
    ]
    rec["best"] = best_prediction(ctx["data"])
    # the results dialog, Table tab, for the record
    w.row_action(
        page, rec["rows"][0][0], w.en("widgets.product_table.action_open")
    ).click()
    w.wait_for(lambda: w.modal_open(page), 30, "the evaluation details")
    page.wait_for_timeout(3000)
    w.shot(page, ctx["shots"], "evaluation_details")
    page.keyboard.press("Escape")
    page.wait_for_timeout(1000)


def best_prediction(data):
    """The prediction key ranked first on wRMSE at the smallest cell size (R² alongside)."""
    run = evaluation(data) or {}
    idx = run.get("indices") or []
    if not idx:
        return None
    small = min(i["csize_coarse_grid"] for i in idx)
    top = min(
        (i for i in idx if i["csize_coarse_grid"] == small), key=lambda i: i["wRMSE"]
    )
    # "GLM_glm_v1__calibration__forest_tmf_2001" -> the prediction key
    key = top["model"].split("_", 1)[1]
    return {"prediction": key, "csize": small, "wRMSE": top["wRMSE"], "R2": top["R2"]}


#: Project borders: District → Martinique → arrondissement → commune (the picker is pysepal's admin cascade).
BORDERS = ("Martinique", "La Trinite", "Gros-Morne")
JURIS_HA, YEARS_FORECAST = "4000", "10"


def allocation(data):
    runs = list(mget(data, "allocations").values())
    return runs[-1] if runs else None


def st_allocation(page, rec, ctx):
    best = best_prediction(ctx["data"])
    assert best, "no evaluation to choose the risk map from"
    rec["risk_map"] = best
    w.open_rail(page, 3)
    rail = w.RAIL_DIALOG
    if not w.list_rows(page, rail)[1:]:
        w.button(page, w.en_rx("toolbox.allocation.new"), rail).click()
        w.wait_for(lambda: w.modal_open(page), 15, "the allocation dialog")
        page.wait_for_timeout(1000)
        w.select(
            page,
            w.en("toolbox.allocation.field_riskmap"),
            f"· {best['prediction']} —",
            exact=False,
        )
        page.wait_for_timeout(2000)
        rec["defrate"] = w.select_value(page, w.en("toolbox.allocation.field_defrate"))
        forest = w._input_box(
            page, w.en("toolbox.allocation.field_forest"), w.MODAL, ".v-select"
        )
        if forest.count():
            rec["rate_table_forest"] = w.select_value(
                page, w.en("toolbox.allocation.field_forest")
            )
        w.select(
            page,
            w.en("toolbox.allocation.field_borders"),
            w.en("toolbox.allocation.borders_method_admin2"),
        )
        page.wait_for_timeout(1500)
        # pysepal's AdminLevelSelector labels (its own catalogue: aoi_sel.adm.0/1/2)
        for label, value in zip(
            ("Country/Province", "Admin level 1", "Admin level 2"), BORDERS
        ):
            w.select(page, label, value, timeout=120)
            page.wait_for_timeout(2500)
        w.select(page, w.en("toolbox.allocation.field_mask"), "forest_tmf_2020")
        w.fill(page, w.en("toolbox.allocation.field_juris_ha"), JURIS_HA)
        w.fill(page, w.en("toolbox.allocation.field_years"), YEARS_FORECAST)
        w.select(
            page,
            w.en("toolbox.allocation.field_density"),
            w.en("toolbox.allocation.density_option_project"),
        )
        rec["run_name"] = (
            w._input_box(page, w.en("toolbox.allocation.field_name"), w.MODAL)
            .locator("input")
            .first.input_value()
        )
        page.wait_for_timeout(800)
        w.shot(page, ctx["shots"], "allocation_dialog")
        w.click_when_enabled(
            page, w.button(page, w.en_rx("common.add"), w.MODAL), 60, "Add"
        )
        w.wait_for(
            lambda: not w.modal_open(page),
            60,
            f"the allocation submitted (dialog: {w.modal_text(page)[-400:]})",
        )
        page.wait_for_timeout(2000)
    t0 = time.time()

    def finished():
        rows = w.list_rows(page, rail)[1:]
        if any("failed" in r for r in rows):
            raise w.Failed(f"allocation failed: {rows}")
        return (
            rows
            and all("running" not in r and "queued" not in r for r in rows)
            and rows
        )

    rec["rows"] = w.wait_for(finished, LONG, "the allocation finished", poll=3)
    rec["wait_seconds"] = round(time.time() - t0)
    w.close_rail_dialog(page)
    w.save_project(page)
    run = allocation(ctx["data"]) or {}
    rec["record"] = {
        k: run.get(k)
        for k in (
            "name",
            "prediction_key",
            "borders_source",
            "defor_juris_ha",
            "years_forecast",
            "annual_ha",
            "total_ha",
            "density_extent",
        )
    }
    w.open_rail(page, 3)  # the row with its Annual figure, for the stage's screenshot


STAGES = (
    ("project", lambda d: manifest(d) is not None, st_project),
    ("aoi", lambda d: bool(mget(d, "aoi")), st_aoi),
    (
        "variables",
        lambda d: {n for _, _, n in VARIABLES} <= downloaded(d),
        st_variables,
    ),
    (
        "harmonization",
        lambda d: {n for _, _, n in VARIABLES} <= set(mget(d, "processed_variables")),
        st_harmonization,
    ),
    ("derived", lambda d: len(derived_names(d)) >= len(DERIVED), st_derived),
    ("datasets", lambda d: set(DATASETS) <= set(mget(d, "datasets")), st_datasets),
    ("sampling", lambda d: SAMPLE in mget(d, "samples"), st_sampling),
    ("train", lambda d: set(MODEL_KEYS) <= set(mget(d, "models")), st_train),
    (
        "inference",
        lambda d: {(m, ds) for m, ds, _ in PREDICTIONS} <= prediction_runs(d),
        st_inference,
    ),
    ("evaluation", lambda d: evaluation(d) is not None, st_evaluation),
    ("allocation", lambda d: allocation(d) is not None, st_allocation),
)


# ------------------------------------------------------------------ main
def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--data-dir",
        type=Path,
        required=True,
        help="SPATIAL_RISK_DATA_DIR; keep it under $HOME",
    )
    ap.add_argument("--port", type=int, default=8931)
    ap.add_argument(
        "--only",
        default="",
        help="comma-separated stages to run whatever the manifest says",
    )
    ap.add_argument("--headed", action="store_true")
    args = ap.parse_args(argv)
    data = args.data_dir.expanduser().resolve()
    assert data.is_relative_to(Path.home()) and "module_results" not in data.parts, data
    build = data / "_build"
    build.mkdir(parents=True, exist_ok=True)
    only = {s for s in args.only.split(",") if s}
    unknown = only - {n for n, _, _ in STAGES}
    assert not unknown, f"unknown stages: {unknown}"
    report_path = build / "report.json"
    report = json.loads(report_path.read_text()) if report_path.is_file() else {}
    report.setdefault("stages", {})
    report["started"] = time.strftime("%Y-%m-%d %H:%M:%S")

    def save_report():
        report_path.write_text(
            json.dumps(report, indent=1, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def wanted(name, done):
        return name in only if only else not done(data)

    todo = [n for n, done, _ in STAGES if wanted(n, done)]
    if not todo:
        w.log("nothing to do: every stage's output exists")
        return 0
    w.log(f"stages to run: {', '.join(todo)}")
    for n, _, _ in STAGES:
        if n not in todo:
            report["stages"].setdefault(n, {"ok": True})["skipped"] = time.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
    config = Path.home() / ".sepal-ui-config"
    backup = build / "sepal-ui-config.backup"
    if config.is_file():
        shutil.copy2(config, backup)
    ok = True
    proc = w.start_server(args.port, data, build / "server.log")
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=not args.headed)
            # pysepal's theme starts at "auto" (follows the browser) and its language at English
            page = browser.new_page(
                viewport={"width": 1400, "height": 1000},
                color_scheme="light",
                locale="en-US",
            )
            ctx = {"data": data, "shots": build}
            w.open_app(page, args.port)
            if manifest(data) is not None:
                w.load_project(page, PROJECT)
            w.close_rail_dialog(page)
            for name, done, run in STAGES:
                if name not in todo:
                    continue
                w.log(f"=== {name} ===")
                rec, t0 = {}, time.time()
                try:
                    run(page, rec, ctx)
                    w.save_project(page)
                    rec["ok"] = done(data)
                    if not rec["ok"]:
                        rec[
                            "error"
                        ] = "the stage ran but its output is not in the manifest"
                except Exception as e:  # noqa: BLE001
                    rec.update(
                        ok=False,
                        error=f"{e.__class__.__name__}: {e}",
                        trace=traceback.format_exc()[-2500:],
                    )
                rec["stage_seconds"] = round(time.time() - t0)
                w.shot(page, build, f"{name}" if rec["ok"] else f"failed_{name}")
                report["stages"][name] = rec
                save_report()
                w.log(
                    f"{name}: {'ok' if rec['ok'] else 'FAILED: ' + rec['error']} ({rec['stage_seconds']} s)"
                )
                if not rec["ok"]:
                    ok = False
                    break
            browser.close()
    except Exception:  # noqa: BLE001
        report["error"] = traceback.format_exc()[-2500:]
        traceback.print_exc()
        ok = False
    finally:
        w.stop_server(proc)
        if backup.is_file():
            shutil.copy2(backup, config)
    report["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_report()
    w.log(
        f"demo {'READY' if ok else 'INCOMPLETE (run again to resume)'}; report: {report_path}"
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
