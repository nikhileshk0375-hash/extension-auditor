import json
import glob
import os

FIREFOX_PROFILE_PATTERN = os.path.expanduser("~/.mozilla/firefox/*.default-esr/extensions.json")


def find_firefox_extensions_file():
    matches = glob.glob(FIREFOX_PROFILE_PATTERN)
    if not matches:
        # also try the more common .default-release suffix, just in case
        matches = glob.glob(os.path.expanduser("~/.mozilla/firefox/*.default-release/extensions.json"))
    return matches[0] if matches else None


def find_extensions():
    """Return a list of (id, data) for real, user-visible Firefox extensions."""
    path = find_firefox_extensions_file()
    if not path:
        print("Firefox extensions.json not found.")
        return []

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    results = []
    for addon in data.get("addons", []):
        if addon.get("type") != "extension":
            continue
        if addon.get("hidden"):
            continue
        if addon.get("location") == "app-builtin-addons":
            continue
        results.append((addon.get("id"), addon))

    return results


if __name__ == "__main__":
    extensions = find_extensions()
    print(f"Found {len(extensions)} real extension(s):\n")
    for ext_id, data in extensions:
        name = data.get("defaultLocale", {}).get("name", ext_id)
        print(f"ID: {ext_id}")
        print(f"Name: {name}\n")
