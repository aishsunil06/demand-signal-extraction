"""
Restricted-scope variant of the rule-based extractor, built in response to
instructor feedback that a general-purpose rule-based entity extractor is
hard to get right when the entity vocabulary is this diverse (82 unique
entities across 101 examples in this dataset).

Instead of the generic capitalized-phrase heuristic in rule_based.py, this
version only recognizes entities from a fixed, hand-curated lexicon
(KNOWN_ENTITIES) via direct substring lookup. event_type/direction/magnitude
logic is unchanged (reused from rule_based.py) -- only entity extraction
differs. This isolates the effect of scoping the entity vocabulary.

By construction this method CANNOT recognize any entity outside the lexicon,
so it is only evaluated fairly on examples whose gold entity is in-lexicon;
see src/entity_restriction_analysis.py for the in-scope vs out-of-scope
comparison against the unrestricted method and the LLM methods.
"""

import rule_based

KNOWN_ENTITIES = [
    "blue widgets", "compact drones", "garden hoses", "wireless routers",
    "yoga mats", "insulated lunch boxes", "folding bikes",
    "espresso machines", "desk lamps", "hiking boots",
    "umbrellas", "board games",
]


def extract_entity_restricted(text):
    text_lower = text.lower()
    for entity in KNOWN_ENTITIES:
        if entity in text_lower:
            return entity
    return None


def extract(text):
    record = rule_based.extract(text)
    record["entity"] = extract_entity_restricted(text)
    return record
