from pathlib import Path
import subprocess

project_dir = Path(__file__).resolve().parent.parent
web_data_dir = project_dir / "web" / "data"

input_layers = {
    "exposure_grid": web_data_dir / "exposure_grid.geojson",
    "rockfall": web_data_dir / "rockfall.geojson",
    "study_area": web_data_dir / "study_area.geojson",
    "buildings": web_data_dir / "buildings.geojson",
    "routes": web_data_dir / "routes.geojson",
    "exposed_routes": web_data_dir / "exposed_routes.geojson",
}
output_path = project_dir / "web" / "rockfall_exposure.pmtiles"

for layer_name, input_path in input_layers.items():
    if not input_path.is_file():
        raise FileNotFoundError(f"Missing {layer_name}: {input_path}")

print("Found", len(input_layers), "GeoJSON layers")

command = [
    "tippecanoe",
    "--force",
    "-o", str(output_path),
    "-Z", "12",
    "-z", "15",
    "--no-feature-limit",
    "--no-tile-size-limit",
    "--no-tiny-polygon-reduction",
]

for layer_name, input_path in input_layers.items():
    command.extend(["-L", f"{layer_name}:{input_path}"])

subprocess.run(command, check=True)
print("Saved:", output_path)