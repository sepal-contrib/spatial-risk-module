"""MapBiomas asset registry: verified asset ids, layouts and coverage.

Pure data plus lookups. There is deliberately no ``ee`` import, so the modal, the
validators and the tests can read the registry without Earth Engine.

Every record was probed read-only on 2026-10-09 (re-verified 2026-12-18) against
``projects/mapbiomas-public/assets/``. When MapBiomas publishes a new collection,
update the record here and the pinned facts in
``tests/test_mapbiomas_registry.py`` together.

Layouts:

- ``"bands"``: one ``ee.Image`` with one band per year. ``band`` is a format
  string containing ``{year}``.
- ``"year_month_collection"``: an ``ee.ImageCollection`` with one image per
  year-month, a fixed ``band`` and ``year``/``month`` properties. The month
  property is an int (``month_value="int"``) or a ``"01"``..``"12"`` string
  (``"zero_padded"``).
- ``"month_collection"``: 12 images keyed by an int ``month`` property, each
  with one band per year (``band`` contains ``{year}``).
"""

import copy
import re

ROOT = "projects/mapbiomas-public/assets/"
LICENSE = "CC-BY-SA 4.0"

MAPBIOMAS_REGIONS = (
    "brazil",
    "amazon",
    "bolivia",
    "colombia",
    "ecuador",
    "paraguay",
    "peru",
    "venezuela",
)

_REGION_NAMES = {
    "brazil": "Brazil",
    "amazon": "Pan-Amazon",
    "bolivia": "Bolivia",
    "colombia": "Colombia",
    "ecuador": "Ecuador",
    "paraguay": "Paraguay",
    "peru": "Peru",
    "venezuela": "Venezuela",
}

# Level-1 grouping of the MapBiomas LULC legend, which all the collections above
# share. Each code is in exactly one group. 0 (no data) and 27 (not observed)
# are nodata. The source is the eight legends (fetched 2026-12-18):
# brasil.mapbiomas.org/wp-content/uploads/sites/3/2026/08/legend_code_mapbiomas_brazil_collection_11.csv
# amazonia.mapbiomas.org/wp-content/uploads/sites/19/2026/12/Amazonia-C7-Leyenda_Coleccion7.pdf
# bolivia.mapbiomas.org/wp-content/uploads/sites/5/2026/09/Leyenda_Code_Bolivia_Col4.pdf
# colombia.mapbiomas.org/wp-content/uploads/sites/9/2026/09/Codigo-de-la-Leyenda-coleccion-3.pdf
# ecuador.mapbiomas.org/wp-content/uploads/sites/10/2026/09/CODIGOS.pdf
# paraguay.mapbiomas.org/wp-content/uploads/sites/11/2026/09/PY-LC-Col-3-Legend-code.pdf
# peru.mapbiomas.org/wp-content/uploads/sites/6/2026/08/LULC_C4_PERU_Leyenda-CortaENES.pdf
# venezuela.mapbiomas.org/wp-content/uploads/sites/17/2026/11/Leyenda-Codigos_LCLU_VE_C4.0_EN_vf.pdf
LULC_GROUPS = ("forest", "natural", "farming", "bare", "water")
LULC_GROUP_CODES = {
    "forest": "f",
    "natural": "n",
    "farming": "a",
    "bare": "b",
    "water": "w",
}
LULC_GROUP_COLORS = {
    "forest": "1f8d49",
    "natural": "d6bc74",
    "farming": "ffefc3",
    "bare": "d4271e",
    "water": "2532e4",
}
LULC_CODE_GROUPS = {
    "forest": (1, 3, 4, 5, 6, 7, 49),
    "natural": (10, 11, 12, 13, 29, 32, 50, 51, 63, 66, 70, 77, 81, 82, 84),
    "farming": (9, 14, 15, 18, 19, 20, 21, 35, 36, 39, 40, 41, 46, 47, 48, 62, 72, 74),
    "bare": (22, 23, 24, 25, 30, 52, 61, 68, 75, 91, 92),
    "water": (26, 31, 33, 34),
}
LULC_NODATA_CODES = (0, 27)
LULC_CODE_TO_GROUP = {
    code: group for group, codes in LULC_CODE_GROUPS.items() for code in codes
}
LULC_KNOWN_CODES = tuple(sorted(LULC_CODE_TO_GROUP))

# Deforestation / secondary-vegetation classes. These were verified in Brazil:
# class 4 in year Y means Y-1 was class 2 and Y+1 is class 1; class 6 in Y means
# Y-1 was class 3.
DEFO_CLASSES = {
    1: "anthropic",
    2: "primary_vegetation",
    3: "secondary_vegetation",
    4: "primary_suppression",
    5: "recovery_to_secondary",
    6: "secondary_suppression",
    7: "other",
}

# Classes below level 1: pixel value -> (slug, colour). Slugs are letters only
# (they become choice options). The order is the order of the option list.
LULC_CLASSES = {
    3: ("forestformation", "1f8d49"),
    4: ("openforest", "7dc975"),
    5: ("mangrove", "04381d"),
    6: ("floodedforest", "026975"),
    7: ("floodedsavanna", "228c70"),
    49: ("woodedsandbank", "02d659"),
    11: ("wetland", "519799"),
    12: ("grassland", "d6bc74"),
    13: ("othernatural", "d89f5c"),
    29: ("rockyoutcrop", "ffaa5f"),
    32: ("tidalflat", "fc8114"),
    50: ("herbaceoussandbank", "ad5100"),
    51: ("lowlandfloodedgrassland", "5faf92"),
    63: ("steppe", "c7e0ab"),
    66: ("shrubland", "a89358"),
    70: ("fogoasis", "be9e00"),
    77: ("herbaceousshrub", "86b074"),
    81: ("andeangrassland", "dfeb62"),
    82: ("andeanwetland", "6fc179"),
    84: ("saltmarsh", "81dbbf"),
    9: ("forestplantation", "7a5900"),
    15: ("pasture", "edde8e"),
    18: ("agriculture", "e974ed"),
    19: ("temporarycrop", "c27ba0"),
    39: ("soybean", "f5b3c8"),
    20: ("sugarcane", "db7093"),
    40: ("rice", "c71585"),
    62: ("cotton", "ff69b4"),
    41: ("othertemporarycrops", "f54ca9"),
    72: ("othercrops", "c1799c"),
    36: ("perennialcrop", "d082de"),
    46: ("coffee", "d68fe2"),
    47: ("citrus", "9932cc"),
    35: ("oilpalm", "9065d0"),
    48: ("otherperennialcrops", "e6ccff"),
    74: ("banana", "be83f7"),
    21: ("mosaic", "ffefc3"),
    23: ("beach", "ffa07a"),
    24: ("urban", "d4271e"),
    30: ("mining", "9c0027"),
    52: ("coastalsaltflat", "f0b4a8"),
    61: ("saltflat", "f5d5d5"),
    68: ("naturalnonvegetated", "e97a7a"),
    25: ("othernonvegetated", "db4d4f"),
    75: ("solarfarm", "757272"),
    91: ("windfarm", "403d3e"),
    92: ("rockysurface", "d98a45"),
    33: ("river", "2532e4"),
    31: ("aquaculture", "091077"),
    34: ("glacier", "93dfe6"),
}
LULC_CLASS_SLUGS = tuple(slug for slug, _colour in LULC_CLASSES.values())
LULC_SLUG_TO_CODE = {slug: code for code, (slug, _c) in LULC_CLASSES.items()}

# (slug, region) pairs whose region legend names the class differently.
LULC_LABEL_OVERRIDES = frozenset(
    {
        ("openforest", "peru"),
        ("openforest", "venezuela"),
        ("openforest", "paraguay"),
        ("othernatural", "peru"),
        ("forestformation", "peru"),
        ("wetland", "peru"),
        ("andeanwetland", "peru"),
        ("grassland", "peru"),
        ("shrubland", "peru"),
        ("mosaic", "peru"),
        ("forestplantation", "peru"),
        ("rice", "peru"),
        ("pasture", "peru"),
        ("beach", "peru"),
        ("saltflat", "peru"),
        ("herbaceoussandbank", "venezuela"),
        ("herbaceousshrub", "bolivia"),
        ("herbaceousshrub", "venezuela"),
        ("othernonvegetated", "brazil"),
        ("othernonvegetated", "colombia"),
        ("othernonvegetated", "paraguay"),
    }
)

# Each region's legend below level 1, in legend order. "a(b c)" = a is the parent
# of b and c; "|" only separates the five groups for the reader.
_LEGEND_TEXT = {
    "brazil": (
        "3 6 4 7 5 49 | "
        "12 77 11 84 50 32 29 | "
        "15 18(19(39 20 40 62 41) 36(46 47 35 48)) 9 21 | "
        "23 24 30 75 91 25 | "
        "33 31"
    ),
    "amazon": (
        "3 4 5 6 | "
        "11 12 29 13 81 82 66 | "
        "15 18(39 40) 9 35 21 | "
        "23 24 30 68 25 92 | "
        "33 31 34"
    ),
    "bolivia": (
        "3 4 6 | "
        "11 12 29 66 77 63 81 82 13 | "
        "15 18(39 40 72) 21 | "
        "23 24 30 61 92 68 25 | "
        "33 31 34"
    ),
    "colombia": (
        "3 5 6 49 | "
        "11 12 32 29 50 13 81 82 | "
        "9 35 74 21 | "
        "23 24 30 68 25 75 | "
        "33 31 34"
    ),
    "ecuador": "3 4 5 6 | 11 12 81 82 29 13 | 9 21 74 | 24 30 23 25 68 | 33 34 31",
    "paraguay": "3 4 6 | 11 12 | 15 18 9 | 25 | 33",
    "peru": (
        "3 4 5 6 | "
        "11(51 82) 12 13(66 70) | "
        "21 9 35 40 15 | "
        "24 30 23 92 52 61 68 25 | "
        "33 31 34"
    ),
    "venezuela": (
        "3 4 5 6 | "
        "12 11 32 66 50 77 81 82 | "
        "15 18 21 9 | "
        "23 68 92 24 30 25 | "
        "33 34 31"
    ),
}


def _parse_legend(text):
    """Turn the legend notation into ``(code, parent or None)`` pairs, in order."""
    pairs, parents = [], []
    for token in re.findall(r"\d+|[()]", text):
        if token == "(":
            parents.append(pairs[-1][0])
        elif token == ")":
            parents.pop()
        else:
            pairs.append((int(token), parents[-1] if parents else None))
    return tuple(pairs)


LULC_LEGENDS = {region: _parse_legend(text) for region, text in _LEGEND_TEXT.items()}


def lulc_class_codes(region, slug):
    """Pixel value of the class and of every descendant in the region's legend.

    Empty when the slug is unknown or the region's legend lacks the class.
    """
    code = LULC_SLUG_TO_CODE.get(slug)
    legend = LULC_LEGENDS[region]
    if code not in dict(legend):
        return ()
    found = {code}
    # A parent precedes its children, so one pass in legend order is enough.
    for child, parent in legend:
        if parent in found:
            found.add(child)
    return tuple(c for c, _p in legend if c in found)


def lulc_class_depth(region, code):
    """0 for a top entry of the region's legend, 1 for its child, 2 for a grandchild."""
    parents = dict(LULC_LEGENDS[region])
    depth = 0
    while parents[code] is not None:
        code, depth = parents[code], depth + 1
    return depth


# Products grouped under one catalogue entry. A family's region list is the
# union of its products' regions.
FAMILIES = {
    "fire": ("fire", "fire_monitor"),
    "water": ("water_annual", "water_monthly"),
}


def _bands(path, band, first, last, collection):
    return {
        "asset": ROOT + path,
        "layout": "bands",
        "band": band,
        "years": (first, last),
        "collection": collection,
    }


def _months(path, layout, band, first, last, month_value, collection):
    record = {
        "asset": ROOT + path,
        "layout": layout,
        "band": band,
        "months": (first, last),
        "years": (int(first[:4]), int(last[:4])),
        "month_property": "month",
        "month_value": month_value,
        "collection": collection,
    }
    if layout == "year_month_collection":
        record["year_property"] = "year"
    return record


_CLS = "classification_{year}"
_DEG = "brazil/lulc/collection10_1/mapbiomas_brazil_collection10_1_degradation_"

_ASSETS = {
    # --- land use / land cover -------------------------------------------
    ("brazil", "lulc"): _bands(
        "brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3",
        _CLS,
        1985,
        2025,
        "Collection 11",
    ),
    ("amazon", "lulc"): _bands(
        "amazon/lulc/collection7/mapbiomas_amazon_collection7_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 7",
    ),
    ("bolivia", "lulc"): _bands(
        "bolivia/lulc/collection4/mapbiomas_bolivia_collection4_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 4",
    ),
    ("colombia", "lulc"): _bands(
        "colombia/lulc/collection3/mapbiomas_colombia_collection3_coverage_v2",
        _CLS,
        1985,
        2024,
        "Collection 3",
    ),
    ("ecuador", "lulc"): _bands(
        "ecuador/lulc/collection4/mapbiomas_ecuador_collection4_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 4",
    ),
    ("paraguay", "lulc"): _bands(
        "paraguay/lulc/collection3/mapbiomas_paraguay_collection3_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 3",
    ),
    ("peru", "lulc"): _bands(
        "peru/collection4/mapbiomas_peru_collection4_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 4",
    ),
    ("venezuela", "lulc"): _bands(
        "venezuela/lulc/collection4/mapbiomas_venezuela_collection4_coverage_v1",
        _CLS,
        1985,
        2025,
        "Collection 4",
    ),
    # --- deforestation / secondary vegetation --------------------------------
    ("brazil", "deforestation"): _bands(
        "brazil/lulc/collection11/mapbiomas_brazil_collection11_deforestation_secondary_vegetation_v5",
        _CLS,
        1987,
        2025,
        "Collection 11",
    ),
    ("bolivia", "deforestation"): _bands(
        "bolivia/lulc/collection4/mapbiomas_bolivia_collection4_deforestation_secondary_vegetation_v1",
        _CLS,
        1985,
        2025,
        "Collection 4",
    ),
    ("paraguay", "deforestation"): _bands(
        "paraguay/lulc/collection3/mapbiomas_paraguay_collection3_deforestation_secondary_vegetation_v1",
        _CLS,
        1985,
        2025,
        "Collection 3",
    ),
    ("peru", "deforestation"): _bands(
        "peru/collection4/mapbiomas_peru_collection4_deforestation_secondary_vegetation_v2",
        _CLS,
        1990,
        2025,
        "Collection 4",
    ),
    # --- fire ----------------------------------------------------------------
    ("brazil", "fire"): _bands(
        "brazil/fire/collection5_1/mapbiomas_fire_collection51_monthly_burned_v1",
        "burned_monthly_{year}",
        1985,
        2025,
        "Fire Collection 5.1",
    ),
    ("colombia", "fire"): _bands(
        "colombia/fire/collection1/mapbiomas_colombia_fire_collection1_monthly_burned_v1",
        "burned_monthly_{year}",
        2000,
        2025,
        "Fire Collection 1",
    ),
    ("paraguay", "fire"): _bands(
        "paraguay/fire/collection2/mapbiomas_paraguay_fire_collection2_monthly_burned_v1",
        "burned_monthly_{year}",
        1985,
        2025,
        "Fire Collection 2",
    ),
    ("peru", "fire"): _bands(
        "peru/fire/collection2/mapbiomas_peru_fire_collection2_monthly_burned_v1",
        "burned_monthly_{year}",
        1990,
        2025,
        "Fire Collection 2",
    ),
    ("brazil", "fire_monitor"): _months(
        "brazil/fire/monitor/mapbiomas_fire_monthly_burned_v1",
        "year_month_collection",
        "FireMonth",
        "2019-01",
        "2026-11",
        "int",
        "Fire Monitor",
    ),
    # --- selective logging (Brazil only; Collection 10.1 degradation) ---------
    ("brazil", "logging"): _bands(
        _DEG + "logging_v2", "logging_{year}", 1988, 2024, "Collection 10.1"
    ),
    # --- surface water ---------------------------------------------------------
    ("brazil", "water_annual"): _bands(
        "brazil/water/collection5/mapbiomas_brazil_collection5_water_annual_v4",
        _CLS,
        1985,
        2025,
        "Water Collection 5",
    ),
    ("bolivia", "water_annual"): _bands(
        "bolivia/water/collection4/mapbiomas_bolivia_collection4_water_v1",
        _CLS,
        1985,
        2025,
        "Water Collection 4",
    ),
    ("peru", "water_annual"): _bands(
        "peru/water/collection3/mapbiomas_peru_collection3_water_v1",
        _CLS,
        1985,
        2024,
        "Water Collection 3",
    ),
    ("brazil", "water_monthly"): _months(
        "brazil/water/collection5/mapbiomas_brazil_collection5_water_monthly_v4",
        "year_month_collection",
        "water_monthly",
        "1985-01",
        "2025-12",
        "zero_padded",
        "Water Collection 5",
    ),
    ("bolivia", "water_monthly"): _months(
        "bolivia/water/collection4/mapbiomas_bolivia_collection4_water_monthly_v1",
        "year_month_collection",
        "water_monthly",
        "1985-01",
        "2025-12",
        "zero_padded",
        "Water Collection 4",
    ),
}


def has_product(region, product):
    """True when MapBiomas publishes ``product`` for ``region``."""
    return (region, product) in _ASSETS


def regions_for(name):
    """Regions offering a product, or any product of a family, in declared order."""
    products = FAMILIES.get(name, (name,))
    return tuple(
        r for r in MAPBIOMAS_REGIONS if any((r, p) in _ASSETS for p in products)
    )


def year_list(region, product):
    """Every year with data for ``(region, product)``, ascending (KeyError if none)."""
    first, last = _ASSETS[(region, product)]["years"]
    return list(range(first, last + 1))


def month_available(region, product, year, month):
    """True when the monthly record covers ``year``-``month`` (False when absent)."""
    record = _ASSETS.get((region, product))
    if record is None or "months" not in record:
        return False
    first, last = record["months"]
    return first <= f"{year}-{month:02d}" <= last


def mapbiomas_asset(region, product):
    """Deep copy of the record for ``(region, product)``.

    Adds ``region``, ``product`` and ``attribution``. LULC records also get
    ``class_table`` (code -> group), ``nodata_codes`` and ``legend_codes``;
    deforestation records get ``class_table`` (code -> class).
    Raises KeyError when MapBiomas has no such layer.
    """
    try:
        record = copy.deepcopy(_ASSETS[(region, product)])
    except KeyError:
        raise KeyError(f"MapBiomas has no {product!r} layer for {region!r}") from None
    record["region"] = region
    record["product"] = product
    record[
        "attribution"
    ] = f"MapBiomas {_REGION_NAMES[region]}, {record['collection']} ({LICENSE})"
    if product == "lulc":
        record["class_table"] = dict(LULC_CODE_TO_GROUP)
        record["nodata_codes"] = LULC_NODATA_CODES
        record["legend_codes"] = tuple(c for c, _p in LULC_LEGENDS[region])
    elif product == "deforestation":
        record["class_table"] = dict(DEFO_CLASSES)
    return record


# --- AOI -> region pre-selection (static; no Earth Engine) ---------------------

ISO3_REGIONS = {
    "BRA": "brazil",
    "BOL": "bolivia",
    "COL": "colombia",
    "ECU": "ecuador",
    "PRY": "paraguay",
    "PER": "peru",
    "VEN": "venezuela",
}
# Countries mapped by the Pan-Amazon (RAISG) collection.
PAN_AMAZON_ISO3 = ("BOL", "BRA", "COL", "ECU", "GUF", "GUY", "PER", "SUR", "VEN")
# pysepal admin AOIs name themselves "<ISO3>_<admin1>[_<admin2>]" (see
# pysepal.solara.components.aoi.admin.process_admin). Other methods carry no
# reliable country.
ADMIN_METHODS = ("ADMIN0", "ADMIN1", "ADMIN2")


def aoi_iso3(aoi_result):
    """ISO3 prefix of an admin AOI's name, or None (drawn/asset AOIs, no AOI).

    "UNK" is returned as-is; it simply maps to no region.
    """
    if aoi_result is None:
        return None
    if str(getattr(aoi_result, "method", "")).upper() not in ADMIN_METHODS:
        return None
    match = re.match(r"([A-Z]{3})(?:_|$)", getattr(aoi_result, "name", None) or "")
    return match.group(1) if match else None


def region_for_aoi(name, aoi_result):
    """Region of ``name`` (product or family) that should contain the AOI, or None.

    The country's own collection wins. A Pan-Amazon country falls back to
    ``amazon`` when that is an option. Anything else returns None, so the
    modal keeps the spec default rather than guessing a wrong country.
    """
    iso3 = aoi_iso3(aoi_result)
    if iso3 is None:
        return None
    options = regions_for(name)
    region = ISO3_REGIONS.get(iso3)
    if region in options:
        return region
    if iso3 in PAN_AMAZON_ISO3 and "amazon" in options:
        return "amazon"
    return None


def region_param(name):
    """The ``region`` choice spec for a product or family (A/D param schema).

    It is always written into the name, so the collection is visible. It is
    seeded from the AOI through ``aoi_default`` (see
    ``params.aoi_param_defaults``).
    """
    options = list(regions_for(name))
    return {
        "key": "region",
        "label_key": "vars.modal.param_mapbiomas_region",
        "hint_key": "vars.modal.param_mapbiomas_region_hint",
        "type": "choice",
        "options": options,
        "default": options[0],
        "option_label_key_prefix": "vars.mapbiomas.region_",
        "suffix_prefix": "",
        "advanced": False,
        "omit_default": False,
        "aoi_default": lambda aoi_result: region_for_aoi(name, aoi_result),
    }
