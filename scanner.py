import os
import json
import glob

EXTENSIONS_PATH = os.path.expanduser("~/.config/chromium/Default/Extensions")


def find_extensions(base_path=EXTENSIONS_PATH):
    """Find all installed extensions and return their manifest paths."""
    results = []
    if not os.path.isdir(base_path):
        print(f"Extensions folder not found: {base_path}")
        return results

    for ext_id in os.listdir(base_path):
        ext_folder = os.path.join(base_path, ext_id)
        if ext_id == "Temp" or not os.path.isdir(ext_folder):
            continue

        # find manifest.json inside any version subfolder
        manifest_matches = glob.glob(os.path.join(ext_folder, "*", "manifest.json"))
        if manifest_matches:
            results.append((ext_id, manifest_matches[0]))

    return results


if __name__ == "__main__":
    extensions = find_extensions()
    print(f"Found {len(extensions)} extension(s):\n")
    for ext_id, manifest_path in extensions:
        print(f"ID: {ext_id}")
        print(f"Manifest: {manifest_path}\n")
