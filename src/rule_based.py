"""
Rule-based demand-signal extractor.

Deliberately simple: keyword lists + regex, no ML. Meant to be a floor that
the LLM-based methods should clearly beat, not a strong method in its own
right.
"""

import re

NEGATION_WORDS = ["not", "n't", "no ", "never", "isn't", "wasn't", "didn't",
                   "doesn't", "won't", "hadn't", "wouldn't"]

SHORTAGE_KEYWORDS = [
    "sold out", "out of stock", "backorder", "back order", "back-order",
    "rationing", "limiting purchases", "flying off the shelves",
    "nobody can find it", "shelves keep emptying", "wiped it off shelves",
    "halted shipments", "recall", "empty", "can't find", "no longer available",
]
PROMOTION_KEYWORDS = [
    "% off", "percent off", "discount", "sale", "clearance", "coupon",
    "financing", "buy one get one", "bogo", "slashed prices", "half price",
    "cuts prices", "cutting fares",
]
LAUNCH_KEYWORDS = [
    "unveiled", "launched", "launch", "new model", "preorder", "pre-order",
    "new console", "new route", "debut", "introduces",
]
WEATHER_KEYWORDS = [
    "heat wave", "storm", "hurricane", "cold snap", "mild winter",
    "rain", "snow", "frost", "drought", "weather",
]
TREND_KEYWORDS = [
    "viral", "tiktok", "trend", "trending", "celebrity endorsement",
    "bestseller", "top seller", "influencer",
]
REVIEW_KEYWORDS = [
    "star", "stars", "review", "recommend", "disappointed", "waste of money",
    "would buy again", "returned this",
]

INCREASE_KEYWORDS = [
    "increase", "increased", "surge", "spike", "spiked", "spikes", "soar",
    "up ", "rose", "jumped", "boom", "booming", "tripled", "doubled",
    "flying off the shelves", "sold out", "outpacing", "growing", "grew",
]
DECREASE_KEYWORDS = [
    "decrease", "decreased", "drop", "dropped", "fell", "falling", "down",
    "declin", "cooling off", "slowed", "plummet", "unsold", "collapsed",
    "below last year", "softer", "soft demand",
]
NEUTRAL_KEYWORDS = [
    "flat", "steady", "stayed the same", "no measurable change",
    "normalized", "roughly the same", "plateaued", "no real change",
]

PERCENT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*%|(\d+(?:\.\d+)?)\s*percent")
DOLLAR_RE = re.compile(r"\$(\d+(?:\.\d+)?)")
MULTIPLIER_WORDS = {"doubled": 2, "tripled": 3, "quadrupled": 4}


def _contains_any(text_lower, keywords):
    for kw in keywords:
        if kw in text_lower:
            return kw
    return None


def _has_negation_near(text_lower, keyword_idx):
    window = text_lower[max(0, keyword_idx - 25):keyword_idx]
    return any(neg in window for neg in NEGATION_WORDS)


def extract_entity(text):
    """Very naive entity guess: capitalized-phrase or first noun-ish chunk.
    Not meant to be accurate, just a floor."""
    m = re.search(r"\b([A-Z][a-zA-Z0-9]*(?:\s[A-Z][a-zA-Z0-9]*){0,2})\b", text)
    if m and m.group(1).lower() not in ("the", "a", "i"):
        return m.group(1)
    return None


def extract(text):
    text_lower = text.lower()

    event_type = "other"
    evidence_span = ""
    for cat, keywords in [
        ("shortage", SHORTAGE_KEYWORDS),
        ("promotion", PROMOTION_KEYWORDS),
        ("product_launch", LAUNCH_KEYWORDS),
        ("weather", WEATHER_KEYWORDS),
        ("trend", TREND_KEYWORDS),
        ("review", REVIEW_KEYWORDS),
    ]:
        hit = _contains_any(text_lower, keywords)
        if hit:
            event_type = cat
            idx = text_lower.find(hit)
            evidence_span = text[idx:idx + len(hit)]
            break

    direction = "unclear"
    inc_hit = _contains_any(text_lower, INCREASE_KEYWORDS)
    dec_hit = _contains_any(text_lower, DECREASE_KEYWORDS)
    neu_hit = _contains_any(text_lower, NEUTRAL_KEYWORDS)

    if neu_hit:
        direction = "neutral"
        idx = text_lower.find(neu_hit)
        evidence_span = text[idx:idx + len(neu_hit)]
    elif inc_hit and not dec_hit:
        idx = text_lower.find(inc_hit)
        if _has_negation_near(text_lower, idx):
            direction = "neutral"
        else:
            direction = "increase"
            evidence_span = text[idx:idx + len(inc_hit)]
    elif dec_hit and not inc_hit:
        idx = text_lower.find(dec_hit)
        direction = "decrease"
        evidence_span = text[idx:idx + len(dec_hit)]
    elif inc_hit and dec_hit:
        direction = "unclear"

    numeric_magnitude = None
    magnitude = "none"
    pct_match = PERCENT_RE.search(text)
    dollar_match = DOLLAR_RE.search(text)
    mult_hit = None
    for word, val in MULTIPLIER_WORDS.items():
        if word in text_lower:
            mult_hit = val
            break

    if pct_match:
        magnitude = "explicit_numeric"
        numeric_magnitude = float(pct_match.group(1) or pct_match.group(2))
    elif dollar_match:
        magnitude = "explicit_numeric"
        numeric_magnitude = float(dollar_match.group(1))
    elif mult_hit:
        magnitude = "explicit_numeric"
        numeric_magnitude = mult_hit
    elif event_type == "shortage" or (inc_hit and inc_hit in (
            "flying off the shelves", "sold out")):
        magnitude = "high"
    elif direction in ("increase", "decrease") and event_type != "other":
        magnitude = "medium"
    elif direction in ("increase", "decrease"):
        magnitude = "low"

    entity = extract_entity(text)

    return {
        "entity": entity,
        "event_type": event_type,
        "direction": direction,
        "magnitude": magnitude,
        "numeric_magnitude": numeric_magnitude,
        "evidence_span": evidence_span,
        "confidence": 0.5 if (event_type != "other" or direction != "unclear") else 0.2,
    }
