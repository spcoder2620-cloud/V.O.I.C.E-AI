"""
V.O.I.C.E. WORLDVIEW / OPINION LAYER

An explicit reasoning rubric, not hidden model training. It scores how
strongly a position leans on each of a few structural dimensions, using
evidence supplied by the caller rather than a baked-in verdict.

Earlier versions of this rubric only ever produced labels like
"far right" or "extreme right-wing" - authoritarianism, nationalism,
hierarchy and exclusion are not exclusive to one side of the political
spectrum, so forcing every score onto a left/right axis misrepresents
what the rubric actually measures. This version reports each dimension
on its own terms (low/moderate/high/severe) and leaves any left/right
framing to the caller, who has the context this module doesn't.
"""

DIMENSIONS = {
    "authoritarianism": [
        "support for concentrated political power",
        "support for weakening democratic checks",
        "support for political violence or intimidation",
        "support for suppressing opposition",
    ],
    "nationalism": [
        "strong ethnonational identity claims",
        "nativist political framing",
        "politics centered heavily on national identity",
    ],
    "hierarchy": [
        "support for rigid social hierarchy",
        "claims that some groups deserve greater political rights",
        "explicit anti-egalitarian arguments",
    ],
    "exclusion": [
        "advocacy for excluding groups from political membership",
        "support for discriminatory legal treatment",
        "collective blame of an ethnic or religious group",
    ],
}

# Kept for backward compatibility with anything importing the old name.
RUBRIC = DIMENSIONS

_BANDS = (
    (4.0, "severe"),
    (2.0, "high"),
    (0.5, "moderate"),
    (float("-inf"), "low"),
)


def score_position(evidence):
    """evidence: a list of {"dimension", "strength", "direction"} items,
    where direction is "supports" or "contradicts". Returns a raw score
    per dimension; unknown dimensions are ignored rather than crashing."""
    scores = {dimension: 0.0 for dimension in DIMENSIONS}

    for item in evidence:
        dimension = item.get("dimension")
        if dimension not in scores:
            continue

        strength = float(item.get("strength", 0))
        direction = item.get("direction", "supports")
        sign = 1.0 if direction == "supports" else -1.0
        scores[dimension] += sign * strength

    return scores


def _band(value):
    for threshold, label in _BANDS:
        if value >= threshold:
            return label
    return "low"


def classify_position(evidence):
    """Returns per-dimension scores and bands, plus a plain description
    built from whichever dimensions actually scored above "low" - no
    single political label is assigned, since that would require
    assumptions this module has no basis for."""
    scores = score_position(evidence)
    bands = {dimension: _band(value) for dimension, value in scores.items()}

    active = [
        f"{band} {dimension}" for dimension, band in bands.items() if band != "low"
    ]

    summary = ", ".join(active) if active else "no strong signal on any dimension"

    return {"scores": scores, "bands": bands, "summary": summary}
