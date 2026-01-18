# Unity Asset Crawler

Extract asset usage from Unity scene files and prefabs, generating detailed CSV reports showing which assets are used in which scenes and prefabs.

## Features

- 🔍 Scans all Unity scenes (*.unity files) and prefabs (*.prefab files) in a project
- 📊 Generates comprehensive CSV reports with asset usage data
- 🏷️ Categorizes assets by file type (png, fbx, prefab, etc.)
- 🗂️ Maps Unity GUIDs to actual asset file paths
- 📈 Provides statistical summary of asset categories and source types
- 🎯 Optional filtering to scan scenes only or include prefabs

## Installation

### Using Poetry (Recommended)
```bash
# Clone or navigate to the project directory
cd unity-asset-crawler

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Using pip
```bash
pip install pandas pyyaml
```

## Usage

### Command Line
```bash
# Scan both scenes and prefabs (default)
poetry run unity-asset-crawl /path/to/unity/project

# Scan only scenes (exclude prefabs)
poetry run unity-asset-crawl /path/to/unity/project --no-prefabs

# Specify custom output file
poetry run unity-asset-crawl /path/to/unity/project -o my_report.csv

# Or if using poetry shell
unity-asset-crawl /path/to/unity/project
```

### Python Module
```python
from unity_asset_crawler.main import UnityAssetExtractor

# Initialize extractor
extractor = UnityAssetExtractor("/path/to/unity/project")

# Generate report with scenes and prefabs
df = extractor.generate_report("output.csv", include_prefabs=True)

# Generate report with scenes only
df = extractor.generate_report("scenes_only.csv", include_prefabs=False)

# Access the data
print(df.head())
print(df['source_type'].value_counts())
```

## Output Format

The generated CSV file contains four columns:

| Column | Description | Example |
|--------|-------------|---------|
| `source_type` | Type of source file (scene or prefab) | `scene`, `prefab` |
| `source_path` | Path to the Unity source file | `Assets/Scenes/MainMenu.unity` |
| `asset_path` | Path to the referenced asset | `UI/Sprites/button_bg.png` |
| `category` | File extension/type | `png` |

### Example Output
```csv
source_type,source_path,asset_path,category
scene,Assets/Scenes/MainMenu.unity,UI/Sprites/logo.png,png
scene,Assets/Scenes/MainMenu.unity,Prefabs/Button.prefab,prefab
scene,Assets/Scenes/Level1.unity,Models/Character.fbx,fbx
prefab,Assets/Prefabs/Button.prefab,UI/Sprites/button_bg.png,png
prefab,Assets/Prefabs/Enemy.prefab,Models/Enemy.fbx,fbx
prefab,Assets/Prefabs/Enemy.prefab,Materials/EnemySkin.mat,mat
```

## How It Works

1. **GUID Mapping**: Scans all `.meta` files in the `Assets` folder to build a GUID-to-filepath mapping
2. **File Scanning**: Reads Unity scene files and prefab files (both YAML format) and extracts GUID references
3. **Asset Resolution**: Matches GUIDs found in scenes/prefabs to actual asset file paths
4. **Report Generation**: Compiles data into a sorted CSV with source types and asset categories

## Requirements

- Python 3.8 or higher
- Unity project with `.meta` files intact
- Dependencies:
  - pandas >= 2.0.0
  - pyyaml >= 6.0

## Project Structure
```
unity-asset-crawler/
├── pyproject.toml          # Poetry configuration
├── README.md               # This file
├── src/
│   └── unity_asset_crawler/
│       ├── __init__.py
│       └── main.py         # Main extractor code
└── tests/                  # Test files (optional)
```

## Use Cases

- 📋 **Asset Auditing**: Identify which assets are actually used in scenes and prefabs
- 🧹 **Cleanup**: Find unused assets by comparing with project asset list
- 🔗 **Dependency Tracking**: Understand prefab-to-asset relationships
- 📊 **Reporting**: Generate documentation for legacy projects without docs
- 🔄 **Migration**: Track asset dependencies when moving between Unity versions
- 👥 **Team Collaboration**: Share asset usage reports with team members
- 🎮 **Prefab Analysis**: See which assets are referenced by each prefab

## Command Line Options
```bash
unity-asset-crawl [OPTIONS] PROJECT_PATH

Arguments:
  PROJECT_PATH              Path to Unity project root directory

Options:
  -o, --output PATH         Output CSV file path (default: asset_usage_report.csv)
  --no-prefabs              Exclude prefabs from scanning (scan scenes only)
  -h, --help                Show help message
```

## Examples

### Analyze entire project
```bash
poetry run unity-asset-crawl ~/MyUnityGame
```

### Generate scenes-only report
```bash
poetry run unity-asset-crawl ~/MyUnityGame --no-prefabs -o scenes_report.csv
```

### Analyze prefab dependencies
```bash
poetry run unity-asset-crawl ~/MyUnityGame -o full_report.csv
# Then filter the CSV for source_type == "prefab"
```

## Limitations

- Only scans `.unity` (scenes) and `.prefab` (prefabs) files
- Requires `.meta` files to be present
- Does not detect runtime-loaded assets (Resources, AssetBundles)
- Does not analyze script references or code-based asset loading
- Does not scan ScriptableObjects or other custom asset types

## Troubleshooting

### "No assets found!"
- Ensure you're pointing to the Unity project root (folder containing `Assets/`)
- Check that `.meta` files exist alongside your assets
- Verify scenes and prefabs are in text format (not binary)

### Encoding errors
- The script uses UTF-8 encoding; ensure your Unity project text files are UTF-8 compatible
- Check Unity project settings: Edit → Project Settings → Editor → Asset Serialization → Mode: Force Text

### Missing GUIDs
- Some assets may not appear if their `.meta` files are missing or corrupted
- Unity-generated GUIDs should be 32 hexadecimal characters
- Re-import assets in Unity to regenerate `.meta` files if needed

### Prefabs not appearing
- Ensure prefabs are serialized as text (not binary)
- Check Unity version compatibility (older versions may use different formats)

## Performance Tips

- For large projects (1000+ scenes/prefabs), expect 1-5 minutes processing time
- The GUID mapping phase scans all `.meta` files once
- Consider using `--no-prefabs` for faster scans if you only need scene data

## Development

### Running Tests
```bash
poetry run pytest
```

### Code Formatting
```bash
poetry run black src/
```

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - Feel free to use this tool for your Unity projects.

## Author

Mika - Machine Learning Engineer & Game Developer

---

**Note**: This tool is designed for legacy Unity projects without documentation. Always backup your project before running analysis tools.