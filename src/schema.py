"""Shared schema + helpers for the demand-signal extraction record.

Every extraction method (rule-based, sentiment, zero-shot LLM, few-shot LLM)
produces a dict matching this schema so all four can be scored the same way.
"""

EVENT_TYPES = ["promotion", "shortage", "product_launch", "weather", "trend", "review", "other"]
DIRECTIONS = ["increase", "decrease", "neutral", "unclear"]
MAGNITUDES = ["none", "low", "medium", "high", "explicit_numeric"]

FIELD_ORDER = [
    "entity",
    "event_type",
    "direction",
    "magnitude",
    "numeric_magnitude",
    "evidence_span",
    "confidence",
]

CATEGORICAL_FIELDS = ["event_type", "direction", "magnitude"]


def empty_record():
    return {
        "entity": None,
        "event_type": "other",
        "direction": "unclear",
        "magnitude": "none",
        "numeric_magnitude": None,
        "evidence_span": "",
        "confidence": 0.0,
    }


def validate_record(record):
    """Return (is_valid, list_of_problems). Does not raise."""
    problems = []
    if not isinstance(record, dict):
        return False, ["record is not a dict"]
    for field in FIELD_ORDER:
        if field not in record:
            problems.append(f"missing field: {field}")
    if record.get("event_type") not in EVENT_TYPES:
        problems.append(f"invalid event_type: {record.get('event_type')!r}")
    if record.get("direction") not in DIRECTIONS:
        problems.append(f"invalid direction: {record.get('direction')!r}")
    if record.get("magnitude") not in MAGNITUDES:
        problems.append(f"invalid magnitude: {record.get('magnitude')!r}")
    conf = record.get("confidence")
    if not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
        problems.append(f"invalid confidence: {conf!r}")
    if record.get("magnitude") == "explicit_numeric" and record.get("numeric_magnitude") is None:
        problems.append("magnitude=explicit_numeric but numeric_magnitude is null")
    return (len(problems) == 0), problems
