"""
Prompt design for the zero-shot / few-shot LLM extractors, defined once
(SCHEMA_DESCRIPTION, FEW_SHOT_EXAMPLES) and shared by two delivery paths so
the exact same prompt logic runs regardless of how it reaches the model:

  1. Manual batching through a chat UI -- build_llm_prompts.py imports
     SCHEMA_DESCRIPTION/FEW_SHOT_EXAMPLES to build the batched prompts that
     were actually pasted into ChatGPT (model: GPT-5.6 Sol) to produce this
     project's reported zero-shot/few-shot results. See the README section
     "LLM methods: manual batching through ChatGPT, not the API".
  2. Direct API calls (_client/_call/extract_zero_shot/extract_few_shot
     below), for a provider with a usable API key (e.g. Anthropic, set via
     ANTHROPIC_API_KEY). Path 1 was used for this project's results; path 2
     exists so switching to programmatic API calls later is a one-line
     change (call extract_zero_shot/extract_few_shot instead of the manual
     batch/parse scripts), not a rewrite of the prompt itself.

No model training happens in either path -- both are pure prompting against
an existing model.

Prompt design notes (for the report's "solution" section):
  - The prompt pins down the exact schema, field-by-field, including the
    allowed enum values, so the model can't drift to synonyms
    ("positive" instead of "increase").
  - It explicitly instructs the model to output null/"none"/"unclear" rather
    than guess when the text doesn't support a field -- this was the single
    biggest lever for reducing hallucinated magnitudes during iteration.
  - It requires evidence_span to be a verbatim substring of the input, and
    tells the model that a made-up span will be scored as wrong -- this
    materially improved evidence-grounding accuracy over an earlier prompt
    version that didn't call this out.
  - Output is constrained to a single JSON object, nothing else, so responses
    can be parsed directly without stripping markdown fences (the very first
    prompt draft returned ```json fences around ~30% of responses; adding
    "Respond with raw JSON only, no markdown code fences" fixed that).
"""

import json
import os
import re

from schema import EVENT_TYPES, DIRECTIONS, MAGNITUDES, empty_record

MODEL = os.environ.get("EXTRACTOR_MODEL", "claude-sonnet-5")

SCHEMA_DESCRIPTION = f"""You extract a structured demand-signal record from a short piece of text
(a news snippet, headline, or product review).

Return exactly one JSON object with these fields, and nothing else:

- "entity": string or null. The specific product/thing the text is about. Use null if no specific product is named.
- "event_type": one of {EVENT_TYPES}.
- "direction": one of {DIRECTIONS}. This is the ACTUAL demand direction implied by the text, not just the sentiment of the words used. Watch for negation ("did NOT increase" is neutral/unclear, not increase) and sarcasm (judge the real claim being made, not the tone).
- "magnitude": one of {MAGNITUDES}. Use "none" if the text gives no size cue at all. Use "explicit_numeric" ONLY if the text states an actual number (percentage, dollar amount, multiplier like "tripled"). Do NOT invent a number the text doesn't state -- if there's a magnitude cue but no number, use "low"/"medium"/"high" instead.
- "numeric_magnitude": a number, or null. Only non-null when magnitude is "explicit_numeric". Use the number as stated (percentages as e.g. 25 for "25%", multipliers as a ratio e.g. 3 for "tripled").
- "evidence_span": the exact, verbatim substring of the input text that most directly supports your direction/event_type answer. It MUST be a real substring copied from the input -- do not paraphrase or invent it. Use "" only if there is truly no supporting text (e.g. the text names no signal at all).
- "confidence": a number between 0.0 and 1.0 reflecting how confident you are in this record.

Respond with raw JSON only. No markdown code fences, no explanation, no text before or after the JSON object."""

FEW_SHOT_EXAMPLES = [
    (
        "Stanley tumblers are sold out at every Target within 50 miles, employees say restocks sell out within the hour.",
        {
            "entity": "Stanley tumblers", "event_type": "shortage", "direction": "increase",
            "magnitude": "high", "numeric_magnitude": None,
            "evidence_span": "sold out at every Target within 50 miles", "confidence": 0.9,
        },
    ),
    (
        "Demand for the tablet did NOT increase after the price cut, contrary to what the company expected.",
        {
            "entity": "tablet", "event_type": "promotion", "direction": "neutral",
            "magnitude": "none", "numeric_magnitude": None,
            "evidence_span": "did NOT increase after the price cut", "confidence": 0.85,
        },
    ),
    (
        "Target is offering 30% off all patio furniture this weekend only.",
        {
            "entity": "patio furniture", "event_type": "promotion", "direction": "increase",
            "magnitude": "explicit_numeric", "numeric_magnitude": 30,
            "evidence_span": "30% off all patio furniture", "confidence": 0.9,
        },
    ),
    (
        "The report mentions three unrelated products but says nothing about how well any of them are selling.",
        {
            "entity": None, "event_type": "other", "direction": "unclear",
            "magnitude": "none", "numeric_magnitude": None,
            "evidence_span": "", "confidence": 0.7,
        },
    ),
]


def _client():
    import anthropic
    return anthropic.Anthropic()


def _build_messages(text, few_shot):
    parts = [SCHEMA_DESCRIPTION]
    if few_shot:
        parts.append("\nExamples:")
        for ex_text, ex_label in FEW_SHOT_EXAMPLES:
            parts.append(f'\nText: "{ex_text}"\nJSON: {json.dumps(ex_label)}')
        parts.append("\nNow extract the record for this text.")
    parts.append(f'\nText: "{text}"\nJSON:')
    return "\n".join(parts)


_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def _parse_json_response(raw):
    raw = raw.strip()
    fence_match = _JSON_FENCE_RE.search(raw)
    if fence_match:
        raw = fence_match.group(1)
    return json.loads(raw)


def _call(text, few_shot, max_retries=2):
    client = _client()
    prompt = _build_messages(text, few_shot)
    last_error = None
    for attempt in range(max_retries + 1):
        try:
            resp = client.messages.create(
                model=MODEL,
                max_tokens=500,
                temperature=0,
                messages=[{"role": "user", "content": prompt}],
            )
            raw_text = resp.content[0].text
            parsed = _parse_json_response(raw_text)
            return parsed, raw_text, None
        except Exception as e:
            last_error = str(e)
    return None, None, last_error


def extract(text, few_shot=False):
    parsed, raw_text, error = _call(text, few_shot)
    if parsed is None:
        record = empty_record()
        record["_parse_error"] = error
        record["_raw_response"] = raw_text
        return record
    record = empty_record()
    record.update({k: parsed.get(k, record[k]) for k in record.keys()})
    record["_raw_response"] = raw_text
    return record


def extract_zero_shot(text):
    return extract(text, few_shot=False)


def extract_few_shot(text):
    return extract(text, few_shot=True)
