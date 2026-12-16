# blomster/__init__.py

# Expose submodules so users can do `import blomster.analysis`
from . import analysis, climatology, grid, plots, timeseries, utils

# Expose analysis functions from the main package level
from .analysis import (
    deep_ocean_mask,
    mean_at_depth,
    shared_quantile_levels,
    surface,
    symmetric_quantile_levels,
)

# Expose the BLOM grid loader
from .grid import load, read_strait_indices

# Expose plotting functions
from .plots import plot_map2d, set_circular_boundary

# Expose utils functions
from .utils import get_nested_dict

# Define what gets imported when someone runs `from blomster import *`
__all__ = [
    "analysis",
    "climatology",
    "deep_ocean_mask",
    "get_nested_dict",
    "grid",
    "load",
    "read_strait_indices",
    "mean_at_depth",
    "plot_map2d",
    "plots",
    "set_circular_boundary",
    "shared_quantile_levels",
    "surface",
    "symmetric_quantile_levels",
    "timeseries",
]
