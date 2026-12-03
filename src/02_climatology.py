"""Compute and save an hourly ERA5 climatology for Europe around 18–25 January."""

from concurrent.futures import ThreadPoolExecutor
import os
import numpy as np
import xarray as xr

BASE_PATH = "/net/exo/landclim/data/dataset/ERA5_deterministic/recent/0.25deg_lat-lon_1h/original"
OUT_DIR = "../data"
os.makedirs(OUT_DIR, exist_ok=True)
clim_file = os.path.join(OUT_DIR, "era5_eu_clim_hourly_jan18_25.nc")

TARGET_YEAR = 2017
ref_years = [y for y in range(2007, 2027) if y != TARGET_YEAR]


def _read_eu_window(args):
    """Liest 16.01. 23:00 bis 27.01. 22:00 UTC (Stunden-Index 383..647) für Europa."""
    var_name, yr = args
    fpath = f"{BASE_PATH}/era5_deterministic_recent.{var_name}.025deg.1h.{yr}.nc"
    if not os.path.exists(fpath):
        return None

    with xr.open_dataset(fpath, cache=False) as ds:
        time_dim = "time" if "time" in ds.dims else "valid_time"
        lat_dim = "latitude" if "latitude" in ds.dims else "lat"
        lon_dim = "longitude" if "longitude" in ds.dims else "lon"

        # 16. Jan 23:00 UTC = Index 15*24 + 23 = 383; 264 Stunden lang (11 Tage)
        da = ds[var_name].isel({time_dim: slice(383, 383 + 264)})
        lat_slice = slice(72, 34) if da[lat_dim][0] > da[lat_dim][-1] else slice(34, 72)

        if da[lon_dim].max() > 180:
            west = da.sel({lat_dim: lat_slice, lon_dim: slice(335, 360)}).load()
            east = da.sel({lat_dim: lat_slice, lon_dim: slice(0, 45)}).load()
            west = west.assign_coords({lon_dim: west[lon_dim] - 360})
            da_eu = xr.concat([west, east], dim=lon_dim)
        else:
            da_eu = da.sel({lat_dim: lat_slice, lon_dim: slice(-25, 45)}).load()

        da_eu = da_eu.assign_coords({time_dim: np.arange(len(da_eu[time_dim]))})
        return da_eu.expand_dims(year=[yr])


def load_var_all_years(var_name, years):
    """Load a variable over Europe for all available reference years.

    Parameters
    ----------
    var_name : str
        ERA5 variable name to read.
    years : iterable of int
        Reference years to load.

    Returns
    -------
    xarray.DataArray
        Variable concatenated along a ``year`` dimension.
    """
    tasks = [(var_name, yr) for yr in years]
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = [r for r in ex.map(_read_eu_window, tasks) if r is not None]
    return xr.concat(res, dim="year")


# ==============================================================================
# SCHRITT 1: Stündliche Klimatologie berechnen & in dat/ speichern (einmalig)
# ==============================================================================
if not os.path.exists(clim_file):
    print("Berechne stündliche Klimatologie (2007–2026 ohne 2017, ±2 Tage)...")

    da_t2m = load_var_all_years("t2m", ref_years)
    print("  ✓ t2m geladen")
    da_msl = load_var_all_years("msl", ref_years)
    print("  ✓ msl geladen")
    da_u10 = load_var_all_years("u10", ref_years)
    da_v10 = load_var_all_years("v10", ref_years)
    da_ws10 = np.hypot(da_u10, da_v10)
    print("  ✓ ws10 (aus u10, v10) berechnet")

    time_dim = "time" if "time" in da_t2m.dims else "valid_time"

    # Referenz-Zeitachse von 2017 für die 168 Zielstunden übernehmen
    with xr.open_dataset(
        f"{BASE_PATH}/era5_deterministic_recent.t2m.025deg.1h.{TARGET_YEAR}.nc",
    ) as ds17:
        target_times = (
            ds17[time_dim].isel({time_dim: slice(383 + 48, 383 + 48 + 168)}).values
        )

    clim_vars = {}
    for name, da in [("t2m", da_t2m), ("msl", da_msl), ("ws10", da_ws10)]:
        # Für jede der 168 Stunden die 5 um +-2 Tage verschobenen Stundenwerte stapeln (19J * 5d = 95 Samples)
        shifted_blocks = []
        for day_offset in range(5):  # -2d, -1d, 0d, +1d, +2d
            sl = da.isel({time_dim: slice(day_offset * 24, day_offset * 24 + 168)})
            sl = sl.assign_coords({time_dim: target_times})
            shifted_blocks.append(sl)

        stacked = xr.concat(shifted_blocks, dim="offset")
        clim_vars[f"{name}_mean"] = stacked.mean(dim=["year", "offset"])
        clim_vars[f"{name}_std"] = stacked.std(dim=["year", "offset"], ddof=1)

    ds_clim = xr.Dataset(
        clim_vars,
        attrs={
            "description": "Hourly climatology (18 Jan 23:00 - 25 Jan 22:00 UTC) with +-2d window",
            "reference_years": f"{min(ref_years)}-{max(ref_years)} excl. {TARGET_YEAR}",
            "n_samples_per_hour": len(da_t2m.year) * 5,
        },
    )
    ds_clim.to_netcdf(clim_file)
    print(f"Klimatologie erfolgreich gespeichert unter: {clim_file}")
else:
    print(f"Klimatologie existiert bereits: {clim_file}")
