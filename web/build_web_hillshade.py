"""Prepare the QGIS hillshade PNG tiles for the web map."""

from pathlib import Path

from PIL import Image, ImageChops


tile_dir = Path(__file__).resolve().parent / "hillshade_tiles"
tile_paths = sorted(tile_dir.glob("*/*/*.png"))

if not tile_paths:
    raise FileNotFoundError(f"No QGIS PNG tiles found in {tile_dir}")

for tile_path in tile_paths:
    with Image.open(tile_path) as source:
        if source.size != (256, 256):
            raise ValueError(f"Unexpected tile size: {tile_path}")

        red, green, blue, alpha = source.convert("RGBA").split()
        if (ImageChops.difference(red, green).getbbox() is not None or
                ImageChops.difference(red, blue).getbbox() is not None):
            raise ValueError(f"Expected a grayscale hillshade: {tile_path}")

        web_tile = Image.merge("LA", (red, alpha))
        web_tile.save(tile_path, format="PNG")

print(f"Prepared {len(tile_paths)} hillshade tiles in {tile_dir}")
