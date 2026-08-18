"""
Stretch goal: paraphrase robustness testing.

Selects 20 base examples from dataset.jsonl (14 real, 3 synthetic,
3 adversarial) and provides 2 hand-written paraphrases each (same meaning,
different wording, SAME ground-truth label as the base example). Tests
whether each extraction method gives consistent answers across paraphrases,
i.e. whether it understands the content or is pattern-matching surface
wording.

Run: python data/build_paraphrases.py
Produces: data/paraphrase_dataset.jsonl
  Each row: {id, base_id, variant ("original"|"paraphrase_1"|"paraphrase_2"),
             category, text, label}
  "original" rows duplicate the base dataset text/label so all three
  variants of each group can be scored the same way.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

BASE_IDS = [
    "ex_0000", "ex_0002", "ex_0004", "ex_0007", "ex_0009", "ex_0010",
    "ex_0011", "ex_0017", "ex_0025", "ex_0028", "ex_0040", "ex_0042",
    "ex_0054", "ex_0061",
    "ex_0066", "ex_0069", "ex_0087",
    "ex_0091", "ex_0092", "ex_0097",
]

# base_id -> [paraphrase_1, paraphrase_2]
PARAPHRASES = {
    "ex_0000": [
        "Every Target within 50 miles has run out of Stanley tumblers, and workers say new shipments disappear within an hour.",
        "You can't find a Stanley tumbler at any nearby Target right now, restocks are gone in under an hour according to staff.",
    ],
    "ex_0002": [
        "This weekend only, Target is knocking 30% off the price of all patio furniture.",
        "Patio furniture is 30% cheaper at Target for a limited time this weekend.",
    ],
    "ex_0004": [
        "Apple revealed the iPhone 17 today, featuring a new titanium finish and a redesigned camera system.",
        "Today Apple pulled the wraps off the iPhone 17, which comes with a titanium body and an updated camera setup.",
    ],
    "ex_0007": [
        "Because the Northeast had such a mild winter, space heater retailers are sitting on shelves full of unsold inventory.",
        "Space heaters are piling up unsold at retailers after an unusually warm winter hit the Northeast.",
    ],
    "ex_0009": [
        "Fashion TikTok is moving away from 'quiet luxury' fast, and resale prices of the logo-heavy bags it once replaced are climbing again.",
        "As the 'quiet luxury' trend loses steam on TikTok, the logo-covered bags it pushed aside are seeing resale prices tick back up.",
    ],
    "ex_0010": [
        "My blender quit working after just two weeks, complete waste of money, don't buy it.",
        "This blender died two weeks in. Total waste of money, would not recommend.",
    ],
    "ex_0011": [
        "I love these running shoes so much I'm ordering another pair in a new color right now.",
        "These running shoes are amazing, buying a second pair in another color as we speak.",
    ],
    "ex_0017": [
        "Store shelves are nearly bare of the stroller after a recall notice, as the company pulls the remaining units.",
        "The stroller has almost vanished from shelves following a recall, with the company withdrawing whatever's left.",
    ],
    "ex_0025": [
        "Three stars, it's fine for what you pay, nothing special but it works as advertised.",
        "Gave it three stars, it's okay for the price, nothing exciting but does what it says.",
    ],
    "ex_0028": [
        "Since the band said the reunion tour would only hit ten cities, resale ticket prices have tripled.",
        "Resale prices for reunion tour tickets have tripled after only ten tour stops were announced.",
    ],
    "ex_0040": [
        "The warehouse club says paper towel demand is back to normal following last month's short-lived panic-buying spike.",
        "Paper towel demand has returned to its usual level after last month's brief wave of panic buying, per the warehouse club.",
    ],
    "ex_0042": [
        "For more than ten years, Costco has kept its rotisserie chicken at $4.99 despite inflation.",
        "Despite inflation, Costco's rotisserie chicken has held steady at $4.99 for over a decade.",
    ],
    "ex_0054": [
        "Bookings to Japan jumped at the airline after the yen fell to a two-decade low against the dollar.",
        "The airline saw a surge in Japan bookings once the yen hit its lowest point against the dollar in twenty years.",
    ],
    "ex_0061": [
        "Every major grocery chain in the region has pulled frozen waffles off shelves because of a listeria scare.",
        "A listeria scare led every major regional grocery chain to remove frozen waffles from their shelves.",
    ],
    "ex_0066": [
        "After the store announced a 25% discount, demand for blue widgets shot up.",
        "Blue widget demand climbed sharply once the store rolled out a 25% discount.",
    ],
    "ex_0069": [
        "Early buyers gave the newly launched wireless routers a mixed reception today.",
        "The wireless routers hit the market today and early reviews from buyers are mixed.",
    ],
    "ex_0087": [
        "This sentence doesn't reference any product, price, or event whatsoever.",
        "Nothing in this sentence talks about a specific item, cost, or happening.",
    ],
    "ex_0091": [
        "Contrary to what the company expected, the price cut did not lead to any increase in tablet demand.",
        "The company expected demand for the tablet to rise after the price cut, but it did not increase.",
    ],
    "ex_0092": [
        "As if anyone actually wants an umbrella during a drought -- this one's been sitting on shelves for months.",
        "Right, because an umbrella is just what people are dying to buy in a drought. It's been gathering dust on shelves for months.",
    ],
    "ex_0097": [
        "You might expect the recall to kill demand for these car seats, but preorders for the replacement model already sold out.",
        "Despite the recall, nobody would guess preorders for the replacement car seat model would already be sold out -- but they are.",
    ],
}


def main():
    dataset_path = os.path.join(os.path.dirname(__file__), "dataset.jsonl")
    base_by_id = {}
    with open(dataset_path, "r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            base_by_id[row["id"]] = row

    out_rows = []
    for base_id in BASE_IDS:
        base = base_by_id[base_id]
        assert base_id in PARAPHRASES, f"missing paraphrases for {base_id}"
        out_rows.append({
            "id": f"{base_id}_orig",
            "base_id": base_id,
            "variant": "original",
            "category": base["category"],
            "text": base["text"],
            "label": base["label"],
        })
        for i, para_text in enumerate(PARAPHRASES[base_id], start=1):
            out_rows.append({
                "id": f"{base_id}_p{i}",
                "base_id": base_id,
                "variant": f"paraphrase_{i}",
                "category": base["category"],
                "text": para_text,
                "label": base["label"],
            })

    out_path = os.path.join(os.path.dirname(__file__), "paraphrase_dataset.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for row in out_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(out_rows)} rows ({len(BASE_IDS)} base examples x 3 variants) to {out_path}")


if __name__ == "__main__":
    main()
