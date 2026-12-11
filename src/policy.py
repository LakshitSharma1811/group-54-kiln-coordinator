"""Evaluate imported observations against a versioned synthetic profile."""
UNITS = {"peak": "C", "hold": "min", "ramp": "C/h"}


def deviations(batch, profile):
    issues = []
    if not batch["glazes"]:
        issues.append("missing glaze list")
    for glaze in batch["glazes"]:
        if glaze not in profile["allowed_glazes"]:
            issues.append(f"{glaze} incompatible with {batch['profile']}")
    for field, unit in UNITS.items():
        value = batch[field]
        low, high = profile[field]
        if value is None:
            issues.append(f"missing {field} ({unit})")
        elif not low <= value <= high:
            issues.append(f"{field} {value:g} {unit} outside {low}-{high} {unit}")
    return issues
