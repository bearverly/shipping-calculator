import zipcodes


def lookup_zip(zip_code: str) -> dict | None:
    """Return {"zip": str, "city": str, "state": str} or None if invalid."""
    results = zipcodes.matching(zip_code)
    if not results:
        return None
    entry = results[0]
    if not entry.get("active", False):
        return None
    return {
        "zip": entry["zip_code"],
        "city": entry.get("city", ""),
        "state": entry.get("state", ""),
    }


def format_location(info: dict) -> str:
    """Format as 'City, ST ZIP'."""
    return f"{info['city']}, {info['state']} {info['zip']}"
