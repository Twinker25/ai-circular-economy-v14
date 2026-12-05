import ee


def run_gee_green_monitoring(
    aoi_coords=(26.95, 49.40, 27.05, 49.45),
    date_start="2026-05-01",
    date_end="2026-09-30",
    cloud_max=20,
    export_name="reconstruction_green_zones_s2_2026"
):
    ee.Initialize()
    aoi = ee.Geometry.Rectangle(list(aoi_coords))

    s2 = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(aoi)
        .filterDate(date_start, date_end)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", cloud_max))
    )

    composite = s2.median().clip(aoi)
    ndvi = composite.normalizedDifference(["B8", "B4"]).rename("NDVI")
    green_zones = ndvi.gt(0.35).rename("green_zone").toByte()
    bare_soil = ndvi.lt(0.20).rename("bare_soil").toByte()

    export_img = (
        composite.select(["B4", "B3", "B2", "B8"])
        .toFloat()
        .addBands(ndvi.toFloat())
        .addBands(green_zones.toFloat())
        .addBands(bare_soil.toFloat())
    )

    task = ee.batch.Export.image.toDrive(
        image=export_img,
        description=export_name,
        scale=10,
        region=aoi,
        fileFormat="GeoTIFF"
    )
    task.start()
    return task


if __name__ == "__main__":
    print("Модуль gee_pipeline.py готовий до запуску після авторизації ee.Authenticate().")
