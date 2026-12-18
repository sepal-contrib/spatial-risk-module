"""Pure orchestration for the Process tab (no Solara).

Mirrors notebooks/2.process_factory.ipynb: download GEE layers to local,
set a reprojected base raster, then reproject/match + rasterize, and apply
edge/dist post-processing.
"""

import copy
import logging
from collections import namedtuple
from pathlib import Path
from typing import List, Optional

from spatialrisk.harmonization import harmonization_status_from_disk

logger = logging.getLogger("spatial_risk")


def _is_geevar(var) -> bool:
    """True if a variable still needs downloading (GEE-backed, not local)."""
    return type(var).__name__ == "GEEVar"


def existing_download_targets(project, keys=None) -> List[tuple]:
    """(key, path) for every pending GEEVar whose target file is already there.

    What the Variables tile needs to decide whether to ask before downloading:
    with ``overwrite=False`` each of these files would be reused as-is, which is
    right when it is the layer you already fetched and wrong when it is a stale
    or half-written one. ``keys`` restricts the check the same way
    ``materialize_raw_layers`` restricts the download (None = all pending).
    """
    targets = []
    for key, var in (project.raw_variables if project is not None else {}).items():
        if not _is_geevar(var) or (keys is not None and key not in keys):
            continue
        try:
            path = var.expected_local_path
        except Exception:  # pragma: no cover - a var with no project/name yet
            logger.debug("no expected path for %s", key, exc_info=True)
            continue
        if path.exists():
            targets.append((key, path))
    return targets


def materialize_raw_layers(
    project,
    keys=None,
    on_progress=None,
    overwrite: bool = False,
    on_wait=None,
    on_notice=None,
) -> List[str]:
    """Download raw GEEVars to local vars, replacing them in raw_variables.

    Raster GEEVars -> to_local_raster(); vector GEEVars -> to_local_vector().
    Idempotent: already-local variables are skipped. ``keys`` restricts the
    download to those raw-variable keys (None = all pending). Returns the list
    of keys that were materialized.

    ``overwrite`` re-exports layers whose file is already on disk; the default
    reuses them (see ``existing_download_targets`` for the files that affects).

    ``on_progress(layer_key, layer_idx, n_layers, tiles_done, tiles_total)``
    reports download progress: once with zero tile counts as each layer starts,
    then per completed geedim tile. Vector and already-on-disk layers produce
    only the start event (they have no tile bar).

    ``on_wait(layer_key, layer_idx, n_layers)`` fires once when a raster
    layer's export has to queue behind another download's (geedim runs one at
    a time, see ``download_ee_image``); it never fires when the layer starts
    at once.

    ``on_notice(i18n_key, kwargs)`` receives the warnings a predefined layer's
    download hook returns (e.g. ``subj`` switching to a 16-bit export, see
    ``gui.scripts.predefined.download_hooks``); without it they are logged,
    which a tracked job shows as a task step.
    """
    from spatialrisk.gee.progress import geedim_download_wait, geedim_tile_progress
    from spatialrisk.log_utils import log_progress
    from spatialrisk.variables.models import DataType

    # Snapshot pairs: to_local_*().add_as_raw() mutates raw_variables in place.
    pending = [
        (k, v)
        for k, v in list(project.raw_variables.items())
        if _is_geevar(v) and (keys is None or k in keys)
    ]
    if pending:
        logger.info("Downloading %d GEE layer(s)…", len(pending))

    n_layers = len(pending)
    materialized: List[str] = []
    failures = []
    for idx, (key, var) in enumerate(
        log_progress(pending, "Downloading layer", label=lambda kv: kv[0])
    ):
        if on_progress is not None:
            on_progress(key, idx, n_layers, 0, 0)
        tile_cb = (
            (
                lambda done, total, _k=key, _i=idx: on_progress(
                    _k, _i, n_layers, done, total
                )
            )
            if on_progress is not None
            else lambda done, total: None
        )
        wait_cb = (
            (lambda _k=key, _i=idx: on_wait(_k, _i, n_layers))
            if on_wait is not None
            else lambda: None
        )
        try:
            with geedim_tile_progress(tile_cb), geedim_download_wait(wait_cb):
                if var.data_type == DataType.vector:
                    local = var.to_local_vector(overwrite=overwrite)
                else:
                    _prepare_predefined_download(var, overwrite, on_notice)
                    local = var.to_local_raster(overwrite=overwrite)
        except Exception as exc:
            # One bad layer (e.g. a MapBiomas AOI outside its region) must not
            # skip the rest of a bulk download; the failures are raised below.
            logger.exception("Download of %s failed", key)
            failures.append((key, exc))
            continue
        # Single-image GEEVars return one var; lists are flattened defensively.
        locals_ = local if isinstance(local, list) else [local]
        for lv in locals_:
            lv.add_as_raw(auto_save=False)
        materialized.append(key)

    if materialized:
        logger.info("Downloaded %d layer(s).", len(materialized))
    if len(failures) == 1:
        raise failures[0][1]
    if failures:
        raise RuntimeError("; ".join(f"{k}: {e}" for k, e in failures))
    return materialized


def _prepare_predefined_download(var, overwrite, on_notice):
    """Run a predefined layer's download hook and deliver its notice, if any."""
    from gui.scripts.predefined import download_hooks

    notice = download_hooks.prepare_predefined_download(var, overwrite=overwrite)
    if notice is None:
        return
    key, kwargs = notice
    if on_notice is not None:
        on_notice(key, kwargs)
        return
    from gui.i18n import t

    logger.warning(t(key, **kwargs))


def auto_utm_epsg(path) -> str:
    """Compute the UTM EPSG for a raster path via calculate_utm_rioxarray."""
    from spatialrisk.geo_utils import calculate_utm_rioxarray

    epsg = calculate_utm_rioxarray(Path(path))
    epsg = str(epsg)
    return epsg if epsg.startswith("EPSG:") else f"EPSG:{epsg}"


def base_raster_resolution(var) -> "float | None":
    """Native pixel resolution (m) of a raw raster var, for pre-filling the base field.

    Prefers the var's recorded scale (``default_resolution`` / ``default_scale``, in
    metres). Falls back to the GeoTIFF's native pixel size, converting degrees -> metres
    for geographic CRSs. Returns ``None`` when nothing is available.
    """
    res = getattr(var, "default_resolution", None) or getattr(
        var, "default_scale", None
    )
    if res:
        return float(res)
    path = getattr(var, "path", None)
    if path is None:
        return None
    import rasterio

    with rasterio.open(path) as src:
        xres = abs(src.res[0])
        if src.crs is not None and src.crs.is_geographic:
            xres *= 111320.0  # approx metres per degree of longitude at the equator
    return float(xres)


def validate_projection(epsg: str, resolution: str):
    """Check a reference CRS and pixel size before any raster work starts.

    Returns ``(blocking_error, warning)`` as sentinel keys, or ``None`` for
    either. Kept free of ``t()`` so the module stays Solara-free and the rules
    stay unit-testable; the caller maps the sentinels to messages.

    ``pyproj`` is imported lazily like every other geo dependency in this
    module, and is already present via rasterio/rioxarray.
    """
    from pyproj import CRS
    from pyproj.exceptions import CRSError

    text = (epsg or "").strip()
    if not text:
        return "need_epsg", None
    # The field's placeholder invites a bare code and `auto_utm_epsg` already
    # normalises its own output this way, as does `LocalRasterVar.reproject`.
    # pyproj does not reliably parse a bare digit string, so prefix it here and
    # keep the three call sites agreeing on what a valid entry looks like.
    normalised = text if ":" in text else f"EPSG:{text}"
    try:
        crs = CRS.from_user_input(normalised)
    except (CRSError, ValueError, TypeError):
        return "bad_epsg", None

    try:
        metres = float(str(resolution).strip())
    except (TypeError, ValueError):
        return "bad_resolution", None
    if metres <= 0:
        return "bad_resolution", None

    # Resolution is metres throughout (auto_utm_epsg returns UTM;
    # base_raster_resolution documents "(m)"), so a geographic CRS silently
    # reinterprets the number as degrees. Worth saying; not worth blocking.
    return None, ("geographic_crs" if crs.is_geographic else None)


def set_base_raster(
    project, base_key: str, epsg: str, resolution: float, auto_save: bool = True
):
    """Reproject the chosen raw raster to `epsg`/`resolution` and set it as base.

    ``auto_save=False`` leaves the project unsaved so a background caller can
    check the project is still the open one before writing it to disk — see the
    reference worker in ``process_tile``.
    """
    base = project.raw_variables[base_key]
    reprojected = base.reproject(target_epsg=epsg, resolution=resolution)
    reprojected.use_as_base_raster(auto_save=auto_save)
    return reprojected


def run_processing(project, keys=None) -> dict:
    """Harmonize the raw variables that are not already on the base grid.

    ``keys`` restricts the run to those raw-variable keys (the per-row
    harmonize button in Step 3); None means every pending layer. Layers outside
    ``keys`` are reported as skipped whatever their status.

    Incremental by design: with N layers already aligned, adding one variable
    used to cost N+1 reprojections. ``harmonization_status_from_disk`` decides
    what is still pending — see ``spatialrisk/harmonization.py`` for the three
    conditions. The disk check, not the in-memory one the tile displays: this
    is about to write files, so it verifies rather than trusting a stamp.
    Re-deriving an aligned layer is a no-op in output terms, so skipping it
    is safe; a changed reference raster invalidates every layer's
    grid and they all re-run automatically.

    To force one layer through again, remove its harmonized output from the
    list (``remove_processed_variable``): that drops the registry entry, which
    is condition one, so the layer is pending on the next run.

    Status is read *after* downloading: a GEEVar has no local file to compare
    until it is materialized, and a freshly downloaded file is newer than any
    prior output, so it lands in ``pending`` on its own. A *skipped* download
    (the file was already there) is the exception, which is one of the reasons
    the nothing-pending branch saves too — see the comment there.

    Returns ``{"processed": [...], "skipped": [...]}`` — raw-variable keys.
    Requires base_raster to be set.
    """
    if project.base_raster is None:
        raise ValueError("Set a base raster before running processing.")
    if keys is None:
        materialize_raw_layers(project)
    else:
        materialize_raw_layers(project, list(keys))

    status = harmonization_status_from_disk(project)
    pending = list(status.pending)
    skipped = list(status.current)
    if keys is not None:
        wanted = set(keys)
        skipped += [k for k in pending if k not in wanted]
        pending = [k for k in pending if k in wanted]
    if not pending:
        # Unconditional: two kinds of in-memory-only change reach this branch,
        # and before Step 3 became incremental the save at the end of every run
        # persisted both.
        #  - materialize_raw_layers replaced GEEVars with local vars using
        #    add_as_raw(auto_save=False). Not hypothetical: GEEVar
        #    .to_local_raster skips the download when the file already exists
        #    (gee_var.py:164), so the "new" local file can carry an old mtime
        #    and read as current.
        #  - the Variables tile mutates raw_variables in memory only (add, edit
        #    and remove all just write the dict). A user who removes a source
        #    variable and then presses Run with nothing pending would get the
        #    removal back on the next load.
        project.save()
        logger.info(
            "All %d layer(s) are already harmonized — nothing to do.",
            len(skipped),
        )
        return {"processed": [], "skipped": skipped}

    logger.info(
        "Harmonizing %d layer(s); %d already aligned.",
        len(pending),
        len(skipped),
    )
    logger.info("Reprojecting & matching pending raw variables…")
    project.reproject_and_match_all(source="raw", keys=pending)
    logger.info("Rasterizing pending raw variables…")
    project.rasterize_all(source="raw", keys=pending)
    project.save()
    logger.info("Processing complete.")
    return {"processed": pending, "skipped": skipped}


def apply_post_processing(project, processed_key: str, step: str):
    """Apply edge/dist to a processed variable and register the result."""
    logger.info("Applying %s to %s…", step, processed_key)
    var = project.processed_variables[processed_key]
    derived = var.apply_post_processing(step)
    derived.add_as_processed()
    logger.info("%s complete for %s.", step, processed_key)
    return derived


def _is_edge_dist_output(key: str, var) -> bool:
    """True if an edge/dist step produced ``var``, i.e. it is a distance raster.

    The step is recorded in ``processing_history``; the variable-name suffix is
    the fallback for legacy variables saved before ``processing_history`` existed.
    """
    from spatialrisk.variables.models import PostProcessing

    steps = tuple(s.value for s in PostProcessing)
    history = getattr(var, "processing_history", None) or []
    name = getattr(var, "name", key)
    return any(s in steps for s in history) or name.endswith(
        tuple(f"_{s}" for s in steps)
    )


def postprocess_output_keys(project) -> List[str]:
    """Registry keys of processed variables produced by the Post-process step.

    Change layers carry a "change" tag; edge/dist outputs are told apart by
    ``_is_edge_dist_output``.
    """
    keys = []
    for key, var in project.processed_variables.items():
        tags = getattr(var, "tags", None) or []
        if "change" in tags or _is_edge_dist_output(key, var):
            keys.append(key)
    return keys


def postprocess_input_candidates(project) -> List[str]:
    """Keys of processed variables an edge/dist step can take as its input.

    Edge and dist expect a binary (0/1) mask and return distances in metres, so
    an earlier edge/dist output is left out: it is not a mask. Change layers
    stay, since distance to past loss is a valid input.
    """
    return [
        k
        for k, v in project.processed_variables.items()
        if not _is_edge_dist_output(k, v)
    ]


def processing_output_keys(project) -> List[str]:
    """Registry keys of processed variables produced by the Process step.

    Everything in ``processed_variables`` that the Post-process step did not
    produce — i.e. the reprojected/matched rasters and rasterized vectors that
    ``run_processing`` writes.
    """
    postprocess = set(postprocess_output_keys(project))
    return [k for k in project.processed_variables if k not in postprocess]


def remove_processed_variable(
    project, key: str, map_=None, legend_port=None, delete_file: bool = False
) -> bool:
    """Unregister a processed variable and drop its map layer and legend.

    Serves both lists that render ``processed_variables`` — Harmonization
    outputs and Derived layers — so removal behaves identically in either tile.
    By default this only unregisters: the raster stays on disk, so re-running
    harmonization or the derived op simply re-registers it. ``delete_file``
    (the dialog's opt-in) also removes the raster, through
    ``Project.delete_variable_files`` — which refuses anything outside the
    project folder or still used by another variable.
    ``legend_port`` is threaded through rather than imported (this module is
    Solara-free); None disables legend withdrawal.

    Returns True when an entry was actually removed.
    """
    from gui.tile.derived_map import drop_derived_from_map

    if project is None or key not in project.processed_variables:
        return False
    try:
        # Before the del: the file plan is resolved from the registry entry.
        if delete_file:
            project.delete_variable_files(key, registry="processed")
    finally:
        # A file we could not unlink is not a reason to keep a layer the user
        # asked to drop: the entry goes either way, and the error still reaches
        # the caller (the tiles toast it).
        del project.processed_variables[key]
        drop_derived_from_map(key, map_, legend_port)
    return True


def apply_display(project, key: str, vis_params: Optional[dict]) -> List[str]:
    """Set a layer's display style on every year and its harmonized copies.

    Every raw variable sharing ``project.raw_variables[key].name`` gets
    ``vis_params`` (None follows the catalogue default), and so does the
    processed copy under the same storage key. Nothing is rebuilt, downloaded
    or re-harmonized: only the look changes. Returns the touched raw keys.
    """
    name = project.raw_variables[key].name
    touched = [k for k, v in project.raw_variables.items() if v.name == name]
    for k in touched:
        targets = [project.raw_variables[k], project.processed_variables.get(k)]
        for var in filter(None, targets):
            var.vis_params = copy.deepcopy(vis_params)
    return touched


def change_layer_candidates(project) -> List[str]:
    """Sorted keys of processed temporal raster vars (change-detection inputs).

    Any two of these can be paired — same source or cross-source; both must be
    presence masks (1 = present, 0 = absent) of the same phenomenon, which is
    the user's responsibility. Edge/dist outputs inherit their source's year
    but hold distances, so they are left out.
    """
    from spatialrisk.variables.models import DataType

    return sorted(
        k
        for k, v in project.processed_variables.items()
        if getattr(v, "data_type", None) != DataType.vector
        and getattr(v, "year", None) is not None
        and not _is_edge_dist_output(k, v)
    )


def _check_same_grid(start_var, end_var) -> None:
    """Raise if the two processed rasters are not on the same grid.

    Post-alignment they always should be; a mismatch means one predates the
    current base raster — differencing it would produce garbage.
    """
    import rasterio

    with rasterio.open(start_var.path) as a, rasterio.open(end_var.path) as b:
        if a.crs != b.crs or a.transform != b.transform or a.shape != b.shape:
            raise ValueError(
                f"'{start_var.name}' and '{end_var.name}' are not on the same "
                "grid — re-run Process so both layers are aligned to the base "
                "raster."
            )


def change_output_name(project, op: str, start_key: str, end_key: str):
    """Registry name generate_change_var will use, or None while invalid.

    Single source of truth for the change-layer naming convention — the
    Post-process dialog previews it and generate_change_var registers it.
    """
    start = project.processed_variables.get(start_key)
    end = project.processed_variables.get(end_key)
    if start is None or end is None:
        return None
    y1 = getattr(start, "year", None)
    y2 = getattr(end, "year", None)
    if y1 is None or y2 is None or y1 >= y2:
        return None
    if start.name == end.name:
        return f"{op}_{start.name}_{y1}_{y2}"
    return f"{op}_{start.name}_{y1}_{end.name}_{y2}"


def postprocess_output_name(project, pp_key: str, step: str):
    """Name apply_post_processing will register.

    Source variable name + step suffix (mirrors
    LocalRasterVar._create_post_var's new_var_name).
    """
    var = project.processed_variables.get(pp_key)
    if var is None:
        return None
    return f"{var.name}_{step}"


#: What a submitted derived-layer entry will produce: the ``name`` the list
#: displays, the ``key`` it will be registered under and the ``year`` it
#: inherits from its source (None for change layers and static sources).
DerivedOutput = namedtuple("DerivedOutput", "name key year")


def derived_output(project, entry) -> "DerivedOutput | None":
    """Name and registry key the dialog entry will produce, or None if invalid.

    The two differ for edge/dist: ``add_as_processed`` stores a year-bearing
    variable under ``{name}_{year}`` and ``_create_post_var`` inherits the
    source layer's year, so ``forest`` (2010) -> dist registers as
    ``forest_dist_2010`` and displays as ``forest_dist (2010)`` (the
    ``year_label`` every layer list uses). Keying a job on the name alone
    would treat that layer as never registered, and a yearless display name
    would list two same-named sources from different years identically.

    Change layers carry no year, so their name *is* their key.
    """
    from gui.scripts.variable_labels import year_label

    op = entry["op"]
    if op in ("loss", "gain"):
        name = change_output_name(project, op, entry["start_key"], entry["end_key"])
        return None if name is None else DerivedOutput(name, name, None)

    pp_key = entry["pp_key"]
    name = postprocess_output_name(project, pp_key, op)
    if name is None:
        return None
    year = getattr(project.processed_variables[pp_key], "year", None)
    return DerivedOutput(
        year_label(name, year), f"{name}_{year}" if year else name, year
    )


def generate_change_var(project, op: str, start_key: str, end_key: str):
    """Generate a loss/gain change layer from two aligned processed masks.

    Output convention: 1 = event, 0 = stable, 255 = nodata. Registers the
    result as a static processed variable and saves the project. Always
    computes: an existing layer or output file is overwritten, because one
    left by an earlier grid, earlier inputs or a run that died mid-write
    would otherwise be handed back as the training target.
    """
    from spatialrisk.variables import LocalRasterVar
    from spatialrisk.variables.models import RasterType

    if op not in ("loss", "gain"):
        raise ValueError(f"op must be 'loss' or 'gain', got {op!r}")
    if start_key == end_key:
        raise ValueError("Choose two different layers.")

    start = project.processed_variables.get(start_key)
    end = project.processed_variables.get(end_key)
    if start is None:
        raise ValueError(f"Processed variable '{start_key}' not found.")
    if end is None:
        raise ValueError(f"Processed variable '{end_key}' not found.")

    y1 = getattr(start, "year", None)
    y2 = getattr(end, "year", None)
    if y1 is None or y2 is None:
        raise ValueError("Both layers must be temporal (have a year).")
    if y1 >= y2:
        raise ValueError("The start layer's year must be earlier than the end layer's.")

    name = change_output_name(project, op, start_key, end_key)

    _check_same_grid(start, end)

    from spatialrisk.processing import process_change_xarray

    out_path = Path(project.folders.processed_data_folder) / f"{name}.tif"
    logger.info("Generating %s layer '%s'…", op, name)
    process_change_xarray(str(start.path), str(end.path), str(out_path), op=op)

    var = LocalRasterVar(
        name=name,
        path=out_path,
        raster_type=RasterType.categorical,
        project=project,
        tags=[op, "change", f"{y1}_{y2}"],
    )
    var.add_as_processed(auto_save=False)
    project.save()
    logger.info("Change layer '%s' registered.", name)
    return var
