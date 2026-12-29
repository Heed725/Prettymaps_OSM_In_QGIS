# Prettymaps OSM in QGIS

<p align="center">
  <img src="https://qgis.org/styleguide/visual/qgis-logo.svg" alt="QGIS Logo" width="200"/>
</p>

Create beautiful, artistic maps in QGIS using OpenStreetMap data with prettymaps-inspired styling. Transform any location worldwide into stunning cartographic visualizations.

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License"/>
  <img src="https://img.shields.io/badge/QGIS-3.x-green.svg" alt="QGIS"/>
  <img src="https://img.shields.io/badge/python-3.x-blue.svg" alt="Python"/>
  <img src="https://img.shields.io/badge/OSM-OpenStreetMap-7ebc6f.svg" alt="OSM"/>
</p>

## 🎨 Overview

This QGIS plugin applies the aesthetic styling from the popular [prettymaps](https://github.com/marceloprates/prettymaps) Python library directly within QGIS. Style OpenStreetMap data from any location with a beautiful color palette featuring:

- 🏢 **Buildings**: Three-color rotating palette (yellow, orange, red)
- 🌳 **Green Spaces**: Parks, gardens, forests in natural greens
- 💧 **Water Bodies**: Rivers, lakes, bays in soft blue
- 🛣️ **Streets**: Hierarchical road styling with varying widths
- 🅿️ **Plazas & Pedestrian Areas**: Public spaces in cream tones

## 🖼️ Examples

| Central Park, Prettymaps style | Central Park, Green-Grey style |
|:---:|:---:|
| ![Central Park in the Prettymaps style](images/central_park_prettymaps.jpg) | ![Central Park in the Green-Grey style](images/central_park_green_grey.jpg) |

| Central Paris | Place Saint-Sulpice, Paris |
|:---:|:---:|
| ![Central Paris in the Prettymaps style](images/paris_prettymaps.jpg) | ![Place Saint-Sulpice in the Prettymaps style](images/paris_saint_sulpice.jpg) |

Map data © OpenStreetMap contributors. The Central Park and central Paris maps were cropped to a circle separately; the plugin does not crop. Central Park uses [2015 data](https://github.com/fogleman/Manhattan). The central Paris map uses a [simplified extract](https://github.com/KiK0S/paris-map-template) that leaves out buildings with no recorded height, so some blocks look empty.

## ✨ Features

- **Universal Compatibility**: Works with OSM data from any location worldwide
- **Comprehensive Coverage**: Styles 40+ different OSM feature types
- **Three Styles**: Prettymaps, Prettymaps 2 (adds beaches and farmland) and Green-Grey (adds railways)
- **Built-in Download**: Fetch OSM data around a point and style it in one step
- **Easy to Use**: Works from the Plugins menu or the Processing Toolbox, including batch mode and models
- **Customizable**: Built on QGIS rule-based rendering for easy tweaking
- **Professional Output**: Publication-ready cartographic styling

## 📋 Requirements

- QGIS 3.22 or higher (tested on 3.34; QGIS 4 is not tested yet)
- An internet connection, if you use the download tool

## 🚀 Installation

1. Download [`prettymaps_osm.zip`](prettymaps_osm.zip). Do not unzip it.
2. In QGIS, open `Plugins → Manage and Install Plugins → Install from ZIP`.
3. Choose the file and click **Install Plugin**.

## 📖 Usage

### Download OSM data and style it

1. Centre the QGIS map on your area.
2. Open `Plugins → Prettymaps OSM → Download OSM data and style it…`.
3. Check the centre point, then set the radius and style.
4. Click **Run**. The layers are added already styled.

For example, for Central Park use centre `-73.968285,40.785091 [EPSG:4326]` and radius `2800`. If the server is busy or times out, use a smaller radius or set another Overpass server under **Advanced Parameters**.

### Style layers you already have

1. Load OSM polygon and line layers, for example from [QuickOSM](https://plugins.qgis.org/plugins/QuickOSM/), [Overpass Turbo](https://overpass-turbo.eu/), or an `.osm` or `.pbf` file.
2. Open `Plugins → Prettymaps OSM → Style OSM layers…`.
3. Choose a style and a polygon layer, a line layer, or both.
4. Click **Run**. This replaces each layer's current style.

Layers need OSM tag columns such as `building`, `landuse`, `natural`, `leisure` and `highway`.

### Good to know

- The sea shows as the background colour, because OSM stores coastlines as lines rather than water areas.
- Cemeteries, sports pitches, wetlands and swimming pools have no colour yet.

## 🗺️ Example Overpass Query

You only need this if you download the data yourself. The plugin builds its own query.

```xml
[out:xml][timeout:25];
(
  // Green spaces
  node["landuse"="grass"](around:1100,40.758,-73.9855);
  way["landuse"="grass"](around:1100,40.758,-73.9855);
  relation["landuse"="grass"](around:1100,40.758,-73.9855);
  
  node["leisure"="park"](around:1100,40.758,-73.9855);
  way["leisure"="park"](around:1100,40.758,-73.9855);
  relation["leisure"="park"](around:1100,40.758,-73.9855);
  
  // Water
  node["natural"="water"](around:1100,40.758,-73.9855);
  way["natural"="water"](around:1100,40.758,-73.9855);
  relation["natural"="water"](around:1100,40.758,-73.9855);
  
  // Streets
  way["highway"](around:1100,40.758,-73.9855);
  
  // Buildings
  node["building"](around:1100,40.758,-73.9855);
  way["building"](around:1100,40.758,-73.9855);
  relation["building"](around:1100,40.758,-73.9855);
);
(._;>;);
out body;
```

Replace `40.758,-73.9855` with your coordinates and `1100` with your desired radius in meters.

## 🎨 Styled Features

These are the colours of the Prettymaps style.

### Polygon Features
| Feature Type | OSM Tags | Color |
|-------------|----------|-------|
| Green Spaces | `landuse=grass`, `leisure=park`, `leisure=garden` | Light Green (#D0F1BF) |
| Forests | `landuse=forest`, `natural=wood` | Dark Green (#64B96A) |
| Water | `natural=water`, `waterway=river`, `natural=bay` | Light Blue (#a1e3ff) |
| Parking/Plazas | `amenity=parking`, `highway=pedestrian` | Cream (#F2F4CB) |
| Buildings | `building=*` | Yellow/Orange/Red Palette |

### Line Features (Streets)
| Road Type | Width | Color |
|-----------|-------|-------|
| Motorway | 1.2mm | Dark Gray (#2F3737) |
| Primary | 1.0mm | Dark Gray (#2F3737) |
| Secondary | 0.9mm | Dark Gray (#2F3737) |
| Residential | 0.6mm | Dark Gray (#2F3737) |
| Footway | 0.3mm | Dark Gray (#2F3737) |

## 🛠️ Customization

Colours, line widths and tags are all in [`prettymaps_osm/styles.py`](prettymaps_osm/styles.py). Edit that file in your installed plugin folder, then restart QGIS.

To change a colour, edit its value:

```python
_area('Water', WATER, '#a1e3ff'),
```

To style another tag, add it to a group. The download tool requests it automatically:

```python
GREEN = {'landuse': ['grass', 'meadow', 'recreation_ground', 'cemetery'],
         'leisure': ['park', 'garden'],
         'natural': ['island', 'wood', 'grassland']}
```

## 📁 Repository Contents

| Path | What it is |
|------|------------|
| `prettymaps_osm.zip` | The plugin, ready to install |
| `prettymaps_osm/` | Plugin source code |
| `Prettymaps_processing.py`, `Prettymaps_processing_2.py`, `Green-Grey.py` | The original Processing scripts, which the plugin replaces |
| `*.txt` | Example Overpass queries and tag notes |
| `images/` | Example maps |

After changing the source, rebuild the ZIP with `zip -r prettymaps_osm.zip prettymaps_osm`.

## 📚 Resources

- [Prettymaps Original Project](https://github.com/marceloprates/prettymaps)
- [OpenStreetMap Wiki](https://wiki.openstreetmap.org/)
- [Overpass API Documentation](https://wiki.openstreetmap.org/wiki/Overpass_API)
- [QGIS Processing Framework](https://docs.qgis.org/latest/en/docs/user_manual/processing/index.html)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. Some ideas:

- Additional color schemes
- More OSM feature types
- Export templates for different scales
- Colours for cemeteries, pitches, wetlands and pools
- An option to crop the map to a circle
- Integration with other mapping styles

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by [prettymaps](https://github.com/marceloprates/prettymaps) by Marcelo Prates
- Built with [QGIS](https://qgis.org/)
- Data from [OpenStreetMap](https://www.openstreetmap.org/) contributors

## 📧 Contact

For questions, suggestions, or issues, please open an issue on GitHub.

---

**Made with ❤️ for the QGIS and OpenStreetMap communities**
