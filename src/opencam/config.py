"""Default settings of the aiming pipeline. Every value can be changed; see docs/TUNING.md."""
import copy

DEFAULT_CONFIG = {
    # the white border drawn on the screen: thickness and distance from the screen edge, in screen pixels
    "border": {"thickness": 30, "margin": 0},
    # border detector (detectors in border.py)
    "detector": {"use_otsu": True, "min_threshold": 140, "fixed_threshold": 200, "min_area_frac": 0.02, "blur": 3,
                 "tophat": True, "tophat_frac": 0.05},
    # optional coloured "L" corners: resolve any camera rotation (0-360 degrees), see corners.py
    "corners": {"enabled": False, "blocks": 5, "colors": [[255, 0, 0], [0, 255, 0], [255, 0, 255], [0, 0, 255]],
                "min_sat": 45, "min_val": 35},
    # optional Wii-style sensor bar above the monitor, see sensor_bar.py
    "sensor_bar": {"enabled": False, "threshold": "auto", "calib": None},
    # One Euro smoothing of the aim point (off: lowest latency)
    "filter": {"enabled": False, "min_cutoff": 1.0, "beta": 0.02},
}


def default_config(**sections):
    """A fresh copy of DEFAULT_CONFIG; keyword arguments update whole sections, e.g.
    default_config(border={"thickness": 40}) keeps the other border keys."""
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    for name, values in sections.items():
        cfg.setdefault(name, {}).update(values)
    return cfg
