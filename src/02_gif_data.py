"""Extract and export subsampled ERA5 data over Europe for animation."""

import os
import pandas as pd
import xarray as xr

# Configuration
BASE_PATH = "/net/exo/landclim/data/dataset/ERA5_deterministic/recent/0.25deg_lat-lon_1h/original"
OUT_DIR = "../data/era5_extracts"
os.makedirs(OUT_DIR, exist_ok=True)

timestamps = pd.date_range("2017-01-15T00:00:00", "2017-01-31T00:00:00", freq="6h")
variables = ["t2m", "msl", "u10", "v10"]


def extract_eu_subsampled(var_name: str, step: int = 2) -> xr.DataArray:
    """Extract and subsample 6-hourly ERA5 data over Europe for animation.

    Slices the spatial domain to Europe (34°N–72°N, -25°E–45°E), subsamples
    to 0.5° resolution (step=2), standardizes dimension names, and casts to float32.
    """
    fpath = f"{BASE_PATH}/era5_deterministic_recent.{var_name}.025deg.1h.2017.nc"
    with xr.open_dataset(fpath, cache=False) as ds:
        t_dim = "time" if "time" in ds.dims else "valid_time"
        lat_dim = "latitude" if "latitude" in ds.dims else "lat"
        lon_dim = "longitude" if "longitude" in ds.dims else "lon"

        da = ds[var_name].sel({t_dim: timestamps})
        lat_slice = slice(72, 34) if da[lat_dim][0] > da[lat_dim][-1] else slice(34, 72)

        if da[lon_dim].max() > 180:
            west = (
                da.sel({lat_dim: lat_slice, lon_dim: slice(335, 360)})
                .isel(
                    {lat_dim: slice(None, None, step), lon_dim: slice(None, None, step)}
                )
                .load()
            )
            east = (
                da.sel({lat_dim: lat_slice, lon_dim: slice(0, 45)})
                .isel(
                    {lat_dim: slice(None, None, step), lon_dim: slice(None, None, step)}
                )
                .load()
            )
            west = west.assign_coords({lon_dim: west[lon_dim] - 360})
            da_eu = xr.concat([west, east], dim=lon_dim)
        else:
            da_eu = (
                da.sel({lat_dim: lat_slice, lon_dim: slice(-25, 45)})
                .isel(
                    {lat_dim: slice(None, None, step), lon_dim: slice(None, None, step)}
                )
                .load()
            )

        # Standardize dimension names
        rename_map = {}
        if t_dim != "time":
            rename_map[t_dim] = "time"
        if lat_dim != "latitude":
            rename_map[lat_dim] = "latitude"
        if lon_dim != "longitude":
            rename_map[lon_dim] = "longitude"

        return da_eu.rename(rename_map).astype("float32")


def export_animation_dataset(
    output_filename: str = "era5_eu_2017_jan15_31_6h_05deg.nc",
) -> None:
    """Combine subsampled variables into a compressed NetCDF file."""
    ds_anim = xr.Dataset({var: extract_eu_subsampled(var, step=2) for var in variables})

    out_file = os.path.join(OUT_DIR, output_filename)
    encoding = {var: {"zlib": True, "complevel": 4} for var in ds_anim.data_vars}
    ds_anim.to_netcdf(out_file, encoding=encoding)

    size_mb = os.path.getsize(out_file) / (1024 * 1024)
    print(f"Saved {out_file} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    export_animation_dataset()
