# import os
# import csv
import re
from pathlib import Path
import argparse
import pandas as pd


class UnityAssetCrawler:
    def __init__(self, project_path):
        self.project_path = Path(project_path)
        self.assets_path = self.project_path / "Assets"
        self.guid_to_path = {}
        self._build_guid_map()

    def _build_guid_map(self):
        """Build a mapping of GUID to asset file paths from .meta files"""
        print("Building GUID to asset path mapping...")

        for meta_file in self.assets_path.rglob("*.meta"):
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    content = f.read()
                    guid_match = re.search(r"guid:\s*([a-f0-9]+)", content)
                    if guid_match:
                        guid = guid_match.group(1)
                        asset_path = meta_file.with_suffix("")
                        relative_path = asset_path.relative_to(self.assets_path)
                        self.guid_to_path[guid] = str(relative_path)
            except Exception as e:
                print(f"Error reading {meta_file}: {e}")

        print(f"Found {len(self.guid_to_path)} assets with GUIDs")

    def extract_file_assets(self, file_path):
        """Extract all asset references from a Unity file (scene or prefab)"""
        assets = set()

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                guid_pattern = r"guid:\s*([a-f0-9]{32})"
                guids = re.findall(guid_pattern, content)

                for guid in guids:
                    if guid in self.guid_to_path:
                        assets.add(self.guid_to_path[guid])

        except Exception as e:
            print(f"Error reading file {file_path}: {e}")

        return assets

    def get_asset_category(self, asset_path):
        """Get the file extension as category"""
        return Path(asset_path).suffix.lower().lstrip(".")

    def get_file_type(self, file_path):
        """Determine if file is a scene or prefab"""
        suffix = file_path.suffix.lower()
        if suffix == ".unity":
            return "scene"
        elif suffix == ".prefab":
            return "prefab"
        return "unknown"

    def scan_all_files(self, include_prefabs=True):
        """Scan all Unity scenes and optionally prefabs in the project"""
        results = []

        # Find all .unity files (scenes)
        scene_files = list(self.assets_path.rglob("*.unity"))
        print(f"Found {len(scene_files)} scene files")

        files_to_scan = scene_files

        # Add prefabs if requested
        if include_prefabs:
            prefab_files = list(self.assets_path.rglob("*.prefab"))
            print(f"Found {len(prefab_files)} prefab files")
            files_to_scan.extend(prefab_files)

        # Process all files
        for file_path in files_to_scan:
            file_type = self.get_file_type(file_path)
            print(f"Processing {file_type}: {file_path.name}")

            file_relative = file_path.relative_to(self.project_path)
            assets = self.extract_file_assets(file_path)

            for asset in assets:
                results.append(
                    {
                        "source_type": file_type,
                        "source_path": str(file_relative),
                        "asset_path": asset,
                        "category": self.get_asset_category(asset),
                    }
                )

        return results

    def generate_report(self, output_path="asset_usage_report.csv", include_prefabs=True):
        """Generate the asset usage report"""
        results = self.scan_all_files(include_prefabs=include_prefabs)

        if not results:
            print("No assets found!")
            return None

        df = pd.DataFrame(results)
        df = df.sort_values(["source_type", "source_path", "asset_path"])
        df.to_csv(output_path, index=False)

        print(f"\nReport saved to: {output_path}")
        print(f"Total entries: {len(df)}")
        print(f"\nSource type distribution:")
        print(df["source_type"].value_counts())
        print(f"\nAsset category distribution:")
        print(df["category"].value_counts())

        return df


def main():
    parser = argparse.ArgumentParser(
        description="Extract asset usage from Unity project scenes and prefabs"
    )
    parser.add_argument("project_path", help="Path to Unity project root directory")
    parser.add_argument(
        "-o",
        "--output",
        default="asset_usage_report.csv",
        help="Output CSV file path (default: asset_usage_report.csv)",
    )
    parser.add_argument(
        "--no-prefabs",
        action="store_true",
        help="Exclude prefabs from scanning (scan scenes only)",
    )

    args = parser.parse_args()

    extractor = UnityAssetCrawler(args.project_path)
    extractor.generate_report(args.output, include_prefabs=not args.no_prefabs)


if __name__ == "__main__":
    main()