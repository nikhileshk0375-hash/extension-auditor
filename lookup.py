import webbrowser
import sys


def lookup_extension(ext_id):
    """Open the Chrome Web Store page for a given extension ID so you can verify what it is."""
    url = f"https://chromewebstore.google.com/detail/{ext_id}"
    print(f"Opening: {url}")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"Could not open browser automatically: {e}")
        print(f"Visit this link manually: {url}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 lookup.py <extension_id>")
        sys.exit(1)
    lookup_extension(sys.argv[1])
