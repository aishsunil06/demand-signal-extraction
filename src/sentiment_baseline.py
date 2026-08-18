"""
Sentiment-based baseline.

Uses VADER (a lexicon/rule-based sentiment tool) to score polarity and maps
positive/negative -> increase/decrease as a weak proxy for demand direction.

This is explicitly framed as a WEAK baseline for the `direction` field only.
It makes no attempt at event_type, magnitude, or evidence grounding beyond
surfacing the sentiment-bearing words VADER weighted most. A negative review
does not always mean falling demand (and vice versa) -- this baseline exists
to show that gap empirically.
"""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

POS_THRESHOLD = 0.3
NEG_THRESHOLD = -0.3


def _strongest_word_span(text):
    """Return the single word contributing most to sentiment, as a crude
    'evidence span' -- this baseline has no real grounding mechanism."""
    words = text.split()
    best_word, best_abs = "", 0.0
    for w in words:
        score = _analyzer.polarity_scores(w)["compound"]
        if abs(score) > best_abs:
            best_abs = abs(score)
            best_word = w.strip(".,!?'\"")
    return best_word


def extract(text):
    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= POS_THRESHOLD:
        direction = "increase"
    elif compound <= NEG_THRESHOLD:
        direction = "decrease"
    elif -0.05 < compound < 0.05:
        direction = "neutral"
    else:
        direction = "unclear"

    evidence_word = _strongest_word_span(text)
    evidence_span = evidence_word if evidence_word in text else ""

    return {
        "entity": None,
        "event_type": "other",  # sentiment tools don't attempt event typing
        "direction": direction,
        "magnitude": "none",  # not attempted by this baseline
        "numeric_magnitude": None,
        "evidence_span": evidence_span,
        "confidence": min(abs(compound), 1.0),
    }
