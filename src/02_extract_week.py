"""Extract a week of ERA5 data over Europe and save it as NetCDF."""

import os
import xarray as xr

# Configuration
BASE_PATH = "/net/exo/landclim/data/dataset/ERA5_deterministic/recent/0.25deg_lat-lon_1h/original"
OUT_DIR = "../data/era5_extracts"
print(os.path.abspath("../data/era5_extracts"))
os.makedirs(OUT_DIR, exist_ok=True)

START_TIME = "2017-01-18T23:00"
END_TIME = "2017-01-25T22:00"
variables = ["t2m", "msl", "u10", "v10"]


def extract_europe_week(var_name: str) -> xr.DataArray:
    """Extract hourly ERA5 data over Europe for the target week.

    Slices the spatial domain to Europe (34°N–72°N, -25°E–45°E), converts
    0–360° longitudes to -180–180° if needed, standardizes dimension names,
    and casts values to float32.
    """
    fpath = f"{BASE_PATH}/era5_deterministic_recent.{var_name}.025deg.1h.2017.nc"
    with xr.open_dataset(fpath, cache=False) as ds:
        # Resolve coordinate and dimension names
        t_dim = "time" if "time" in ds.dims else "valid_time"
        lat_dim = "latitude" if "latitude" in ds.dims else "lat"
        lon_dim = "longitude" if "longitude" in ds.dims else "lon"

        # Slice target time window and latitude bounds
        da = ds[var_name].sel({t_dim: slice(START_TIME, END_TIME)})
        lat_slice = slice(72, 34) if da[lat_dim][0] > da[lat_dim][-1] else slice(34, 72)

        # Slice longitude bounds and wrap 0..360° coordinates if necessary
        if da[lon_dim].max() > 180:
            west = da.sel({lat_dim: lat_slice, lon_dim: slice(335, 360)}).load()
            east = da.sel({lat_dim: lat_slice, lon_dim: slice(0, 45)}).load()
            west = west.assign_coords({lon_dim: west[lon_dim] - 360})
            da_eu = xr.concat([west, east], dim=lon_dim)
        else:
            da_eu = da.sel({lat_dim: lat_slice, lon_dim: slice(-25, 45)}).load()

        # Standardize dimension names
        rename_map = {}
        if t_dim != "time":
            rename_map[t_dim] = "time"
        if lat_dim != "latitude":
            rename_map[lat_dim] = "latitude"
        if lon_dim != "longitude":
            rename_map[lon_dim] = "longitude"

        return da_eu.rename(rename_map).astype("float32")


def export_week_dataset(output_filename: str = "era5_eu_2017_jan18_25.nc") -> None:
    """Combine extracted variables into a compressed NetCDF file."""
    ds_week = xr.Dataset({var: extract_europe_week(var) for var in variables})

    out_file = os.path.join(OUT_DIR, output_filename)
    encoding = {var: {"zlib": True, "complevel": 4} for var in ds_week.data_vars}
    ds_week.to_netcdf(out_file, encoding=encoding)

    size_mb = os.path.getsize(out_file) / (1024 * 1024)
    print(f"Saved {out_file} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    export_week_dataset()
