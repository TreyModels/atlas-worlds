"""Aggregate WorldClim grid cells to HydroBASINS level-six catchments."""
import argparse
import csv
from pathlib import Path

from matplotlib.path import Path as Polygon
import numpy as np
from PIL import Image
import shapefile

HERE = Path(__file__).resolve().parent
FIELDS = ["id", "downstream", "main_basin", "lon", "lat", "area_km2",
          "upstream_km2", "climate_pixels", "temp_c", "rain_mm", "elevation_m",
          "relief_m", "farm_index", "coastal"]


def read_raster(path):
    with Image.open(path) as raster:
        if raster.size != (2160, 1080):
            raise ValueError(f"Expected the global WorldClim 10 arc-minute grid: {path}")
        return np.asarray(raster).copy()


REGIONS = {
    "europe": ("eu", -25, 42, 34, 72),
    "china": ("as", 98, 123, 21, 42),
}


def prepare(source, region):
    code, min_lon, max_lon, min_lat, max_lat = REGIONS[region]
    elevation = read_raster(source / "wc2.1_10m_elev.tif")
    temperature = read_raster(source / "wc2.1_10m_bio_1.tif")
    rainfall = read_raster(source / "wc2.1_10m_bio_12.tif")
    longitude = -180 + (np.arange(2160) + .5) / 6
    latitude = 90 - (np.arange(1080) + .5) / 6
    reader = shapefile.Reader(str(source / f"hybas_{code}_lev06_v1c.shp"))
    records = []
    for item in reader.iterShapeRecords():
        west, south, east, north = item.shape.bbox
        if east < min_lon or west > max_lon or north < min_lat or south > max_lat:
            continue
        columns = np.flatnonzero((longitude >= west) & (longitude <= east))
        rows = np.flatnonzero((latitude >= south) & (latitude <= north))
        xx, yy = np.meshgrid(longitude[columns], latitude[rows])
        points = np.column_stack((xx.ravel(), yy.ravel()))
        contained = np.zeros(len(points), dtype=bool)
        breaks = [*item.shape.parts, len(item.shape.points)]
        for start, end in zip(breaks, breaks[1:]):
            ring = item.shape.points[start:end]
            contained ^= Polygon(ring).contains_points(points)
        t = temperature[np.ix_(rows, columns)].ravel()
        r = rainfall[np.ix_(rows, columns)].ravel()
        z = elevation[np.ix_(rows, columns)].ravel()
        mask = contained & (t > -100) & (r >= 0) & (z > -500)
        if not mask.any():
            continue
        lon, lat = points[mask].mean(axis=0)
        if not (min_lon <= lon <= max_lon and min_lat <= lat <= max_lat):
            continue
        z, t, r = z[mask], t[mask], r[mask]
        relief = float(np.quantile(z, .9) - np.quantile(z, .1))
        # Environmental index, not a crop or historical yield estimate.
        thermal = np.clip((t + 1) / 11, .08, 1)
        moisture = np.clip((r - 210) / 480, .08, 1)
        elevation_factor = np.exp(-np.maximum(z - 300, 0) / 1800)
        farm = float(np.mean(thermal * moisture * elevation_factor) * np.exp(-relief / 3600))
        attr = item.record.as_dict()
        records.append([attr["HYBAS_ID"], attr["NEXT_DOWN"], attr["MAIN_BAS"],
                        lon, lat, attr["SUB_AREA"], attr["UP_AREA"], int(mask.sum()),
                        float(t.mean()), float(r.mean()), float(z.mean()), relief,
                        farm, attr["COAST"]])
    records.sort()
    output = HERE / f"{region}-catchments.csv"
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows(records)
    print(f"Wrote {len(records)} catchments to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Directory containing unpacked WorldClim and HydroBASINS files")
    parser.add_argument("--region", choices=REGIONS, default="europe")
    args = parser.parse_args()
    prepare(args.inputs, args.region)
