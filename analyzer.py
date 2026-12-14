import json
import os

# Permissions considered dangerous on their own
HIGH_RISK_PERMISSIONS = {
    "webRequest", "webRequestBlocking", "proxy", "debugger",
    "management", "privacy", "nativeMessaging",
}

MEDIUM_RISK_PERMISSIONS = {
    "cookies", "scripting", "tabs", "history", "bookmarks",
    "downloads", "clipboardRead", "clipboardWrite", "geolocation",
}

PERMISSION_EXPLANATIONS = {
    "webRequest": "Can see and modify your web traffic before pages load",
    "webRequestBlocking": "Can block or change network requests in real time",
    "proxy": "Can route your internet traffic through a different server",
    "debugger": "Can inspect and control other open tabs at a deep level",
    "management": "Can see and control your other installed extensions",
    "privacy": "Can change your browser's privacy and security settings",
    "nativeMessaging": "Can communicate with programs outside the browser",
    "cookies": "Can read your cookies (often used to track logins/sessions)",
    "scripting": "Can inject and run its own code on web pages you visit",
    "tabs": "Can see the titles and URLs of all your open tabs",
    "history": "Can read your entire browsing history",
    "bookmarks": "Can read and modify your saved bookmarks",
    "downloads": "Can see and control files you download",
    "clipboardRead": "Can read whatever you've copied to your clipboard",
    "clipboardWrite": "Can write to your clipboard without asking",
    "geolocation": "Can access your physical location",
}


def get_readable_name(manifest, ext_folder):
    """Resolve the extension's real name, even if it uses __MSG_...__ placeholders."""
    name = manifest.get("name", "Unknown")
    if name.startswith("__MSG_") and name.endswith("__"):
        key = name[6:-2]  # strip __MSG_ and __
        default_locale = manifest.get("default_locale", "en")
        locale_path = os.path.join(ext_folder, "_locales", default_locale, "messages.json")
        if os.path.exists(locale_path):
            try:
                with open(locale_path, "r", encoding="utf-8") as f:
                    messages = json.load(f)
                if key in messages:
                    return messages[key]["message"]
            except Exception:
                pass
        return "(name unavailable)"
    return name


def analyze_manifest(ext_id, manifest_path):
    ext_folder = os.path.dirname(manifest_path)
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except Exception as e:
        return {"id": ext_id, "error": str(e)}

    name = get_readable_name(manifest, ext_folder)
    permissions = set(manifest.get("permissions", []))
    host_permissions = manifest.get("host_permissions", [])
    has_all_urls = "<all_urls>" in host_permissions or any(
        "*" in h for h in host_permissions
    )

    high = sorted(permissions & HIGH_RISK_PERMISSIONS)
    medium = sorted(permissions & MEDIUM_RISK_PERMISSIONS)

    # Risk scoring
    risk_score = len(high) * 2 + len(medium)
    if has_all_urls:
        risk_score += 3

    if risk_score >= 6:
        risk = "HIGH"
    elif risk_score >= 3:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    explanations = {
        perm: PERMISSION_EXPLANATIONS.get(perm, "No description available")
        for perm in (high + medium)
    }

    return {
        "id": ext_id,
        "name": name,
        "version": manifest.get("version", "?"),
        "permissions": sorted(permissions),
        "has_all_urls": has_all_urls,
        "high_risk_found": high,
        "medium_risk_found": medium,
        "explanations": explanations,
        "risk": risk,
        "risk_score": risk_score,
        "store_url": f"https://chromewebstore.google.com/detail/{ext_id}",
    }

KNOWN_REPUTABLE_EXTENSIONS = {
    # Ad/content blockers
    "cjpalhdlnbpafiamejdnhcphjbkeiagm": "uBlock Origin (open-source ad blocker, broad access needed to block content)",
    "cfhdojbkjhnklbpkdaibdccddilifddb": "Adblock Plus (ad blocker, broad access needed to block content)",
    "gighmmpiobklfepjocnamgkkbiglidom": "AdBlock (ad blocker, broad access needed to block content)",
    "bgnkhhnnamicmpeenaelnjfhikgbkllg": "AdGuard AdBlocker (ad blocker, broad access needed to block content)",

    # Appearance / productivity
    "eimadpbcbfnmbkopoojfekhnkhdbieeh": "Dark Reader (open-source, widely used, broad access needed for dark mode)",
    "kbfnbcaeplbcioakkpcpgfkobkghlhen": "Grammarly (writing assistant, needs access to read/edit text on pages)",
    "gpaiobkfhnonedkhhfjpmhdalgeoebfa": "LanguageTool (grammar checker, needs access to read/edit text on pages)",

    # Password managers (legitimately need broad access to autofill)
    "nngceckbapebfimnlniiiahkandclblb": "Bitwarden (open-source password manager)",
    "aeblfdkhhhdcdjpifhhbdiojplfjncoa": "1Password (password manager)",
    "fdjamakpfbbddfjaooikfcpapjohcfmg": "Dashlane (password manager)",
    "hdokiejnpimakedhajhdlcegeplioahd": "LastPass (password manager)",

    # Shopping / coupon tools
    "bmnlcjabgnpnenekpadlanbbkooimhnj": "Honey (coupon finder, needs broad access to detect checkout pages)",

    # Developer tools
    "fmkadmapgofadopljbjfkapdkoienihi": "React Developer Tools (needs page access to inspect React apps)",
    "lmhkpmbekcpmknklioeibfkpmmfibljd": "Redux DevTools (needs page access to inspect app state)",

    # VPN / privacy tools (broad access is the entire point)
    "nhdogjmejiglipccpnnnanhbledajbpd": "uBlock Origin Lite (lightweight version)",
    "ablmdbbenpfjnhggiefjiekfbfcdjhhm": "Privacy Badger (EFF's tracker blocker, broad access needed to block trackers)",
    "jflhchccmppkfebkiaminageehmchikm": "HTTPS Everywhere (forces secure connections, needs broad access)",
}
