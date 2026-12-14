from analyzer import HIGH_RISK_PERMISSIONS, MEDIUM_RISK_PERMISSIONS, PERMISSION_EXPLANATIONS, KNOWN_REPUTABLE_EXTENSIONS


def analyze_firefox_extension(ext_id, addon_data):
    name = addon_data.get("defaultLocale", {}).get("name", ext_id)
    version = addon_data.get("version", "?")

    granted = addon_data.get("userPermissions") or {}
    permissions = set(granted.get("permissions", []))
    origins = granted.get("origins", [])

    has_all_urls = "<all_urls>" in origins or any(
        o in ("http://*/*", "https://*/*", "*://*/*") for o in origins
    )

    high = sorted(permissions & HIGH_RISK_PERMISSIONS)
    medium = sorted(permissions & MEDIUM_RISK_PERMISSIONS)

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

    is_known_reputable = ext_id in KNOWN_REPUTABLE_EXTENSIONS
    trust_note = KNOWN_REPUTABLE_EXTENSIONS.get(ext_id)

    return {
        "id": ext_id,
        "name": name,
        "version": version,
        "permissions": sorted(permissions),
        "has_all_urls": has_all_urls,
        "high_risk_found": high,
        "medium_risk_found": medium,
        "explanations": explanations,
        "risk": risk,
        "risk_score": risk_score,
        "store_url": f"https://addons.mozilla.org/en-US/firefox/addon/{ext_id}/",
        "is_known_reputable": is_known_reputable,
        "trust_note": trust_note,
        "scoped_origins": origins if not has_all_urls else None,
    }
