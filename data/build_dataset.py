"""
Builds the hand-labeled demand-signal dataset used for this project.

Every example is authored/verified by hand (see labeling_guidelines.md for the
rules applied while writing labels). Examples are tagged with a `category`
field so the composition (real / synthetic / adversarial) can be reported
and sliced during evaluation:

  - "real"        : real-style news headlines / review snippets, written to
                    resemble text you'd actually find, not LLM-generated.
  - "synthetic"   : short controlled sentences built from templates, with an
                    unambiguous ground-truth label. Used as a sanity check.
  - "adversarial" : negation, sarcasm, indirect wording, or no-signal text,
                    specifically written to be hard.

Run: python data/build_dataset.py
Produces: data/dataset.jsonl (one JSON record per line)
"""

import json
import os

# Each entry: (id, category, text, label_dict)
# label_dict follows the schema in src/schema.py exactly.
# evidence_span must be an exact substring of `text`.

EXAMPLES = []


def add(cat, text, entity, event_type, direction, magnitude, evidence_span,
        numeric_magnitude=None):
    assert evidence_span == "" or evidence_span in text, f"evidence not in text: {evidence_span!r} / {text!r}"
    EXAMPLES.append((cat, text, {
        "entity": entity,
        "event_type": event_type,
        "direction": direction,
        "magnitude": magnitude,
        "numeric_magnitude": numeric_magnitude,
        "evidence_span": evidence_span,
    }))


# ---------------------------------------------------------------------------
# REAL / HAND-WRITTEN (news-headline and review style), ~65 examples
# ---------------------------------------------------------------------------

add("real", "Stanley tumblers are sold out at every Target within 50 miles, employees say restocks sell out within the hour.",
    "Stanley tumblers", "shortage", "increase", "high", "sold out at every Target within 50 miles")

add("real", "I waited six weeks for my KitchenAid mixer because they were on backorder everywhere.",
    "KitchenAid mixer", "shortage", "increase", "medium", "on backorder everywhere")

add("real", "Target is offering 30% off all patio furniture this weekend only.",
    "patio furniture", "promotion", "increase", "explicit_numeric", "30% off all patio furniture",
    numeric_magnitude=30)

add("real", "Best Buy slashed prices on last year's PS5 consoles by $100 ahead of the new model launch.",
    "PS5 consoles", "promotion", "increase", "explicit_numeric", "slashed prices on last year's PS5 consoles by $100",
    numeric_magnitude=100)

add("real", "Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.",
    "iPhone 17", "product_launch", "unclear", "none", "Apple unveiled the iPhone 17 today")

add("real", "Preorders for the new Nintendo console crashed the retailer's website within minutes of opening.",
    "Nintendo console", "product_launch", "increase", "high", "crashed the retailer's website within minutes")

add("real", "A brutal heat wave across the Southwest has pushed sales of portable air conditioners through the roof.",
    "portable air conditioners", "weather", "increase", "high", "pushed sales of portable air conditioners through the roof")

add("real", "An unusually mild winter in the Northeast has left space heater retailers with shelves full of unsold stock.",
    "space heaters", "weather", "decrease", "medium", "shelves full of unsold stock")

add("real", "TikTok users are obsessed with a $12 mini waffle maker, and it's now the top seller in its category.",
    "mini waffle maker", "trend", "increase", "high", "it's now the top seller in its category")

add("real", "The 'quiet luxury' aesthetic is fading fast on fashion TikTok, and resale prices for the logo-heavy bags it replaced are creeping back up.",
    "logo-heavy bags", "trend", "increase", "low", "resale prices for the logo-heavy bags it replaced are creeping back up")

add("real", "This blender stopped working after two weeks. Total waste of money, do not buy.",
    "blender", "review", "decrease", "low", "Total waste of money, do not buy")

add("real", "Absolutely love these running shoes, ordering a second pair in a different color right now.",
    "running shoes", "review", "increase", "low", "ordering a second pair in a different color right now")

add("real", "Costco is rationing bottled water purchases to two cases per household ahead of the storm.",
    "bottled water", "shortage", "increase", "high", "rationing bottled water purchases to two cases per household")

add("real", "A viral celebrity endorsement sent this skincare serum's sales up 400% in a single week, according to the brand.",
    "skincare serum", "trend", "increase", "explicit_numeric", "sales up 400% in a single week",
    numeric_magnitude=400)

add("real", "The airline is cutting fares on transatlantic routes by as much as 40% for the fall shoulder season.",
    "transatlantic flights", "promotion", "increase", "explicit_numeric", "cutting fares on transatlantic routes by as much as 40%",
    numeric_magnitude=40)

add("real", "Egg prices have doubled since the outbreak, and some grocery chains are limiting purchases to one carton per customer.",
    "eggs", "shortage", "increase", "explicit_numeric", "Egg prices have doubled since the outbreak",
    numeric_magnitude=2)

add("real", "Reviewers are calling this the worst laptop the company has ever shipped, citing constant crashes.",
    "laptop", "review", "decrease", "medium", "the worst laptop the company has ever shipped")

add("real", "A recall notice for the stroller has left store shelves nearly empty as the company pulls remaining units.",
    "stroller", "other", "decrease", "medium", "the company pulls remaining units")

add("real", "Demand for artificial Christmas trees always spikes in the first two weeks of November.",
    "artificial Christmas trees", "trend", "increase", "medium", "Demand for artificial Christmas trees always spikes")

add("real", "The umbrella stand at the corner store has been empty for three days straight because of the rain.",
    "umbrellas", "weather", "increase", "medium", "empty for three days straight because of the rain")

add("real", "Ford is offering 0% financing for 72 months on all electric trucks through the end of the month.",
    "electric trucks", "promotion", "increase", "explicit_numeric", "0% financing for 72 months",
    numeric_magnitude=0)

add("real", "This influencer's cookbook has been the number one bestseller on Amazon for eleven straight weeks.",
    "cookbook", "trend", "increase", "high", "the number one bestseller on Amazon for eleven straight weeks")

add("real", "Local hardware stores report generators flying off the shelves as the hurricane approaches the coast.",
    "generators", "weather", "increase", "high", "flying off the shelves as the hurricane approaches")

add("real", "Sunscreen sales usually fall off a cliff the week after Labor Day.",
    "sunscreen", "trend", "decrease", "high", "sales usually fall off a cliff the week after Labor Day")

add("real", "The gym said membership sign-ups slowed noticeably after they raised monthly dues.",
    "gym membership", "other", "decrease", "medium", "sign-ups slowed noticeably after they raised monthly dues")

add("real", "Three stars. Fine for the price, nothing special, works as described.",
    "product", "review", "neutral", "none", "Fine for the price, nothing special")

add("real", "A viral TikTok claiming this vitamin cures insomnia has wiped it off shelves nationwide.",
    "vitamin supplement", "trend", "increase", "high", "has wiped it off shelves nationwide")

add("real", "The car dealership says used SUVs are sitting on the lot longer than they have in years.",
    "used SUVs", "other", "decrease", "medium", "sitting on the lot longer than they have in years")

add("real", "Ticket resale prices for the reunion tour have tripled since the band announced only ten cities.",
    "concert tickets", "shortage", "increase", "explicit_numeric", "resale prices for the reunion tour have tripled",
    numeric_magnitude=3)

add("real", "I returned this jacket the same day, the sizing runs so small it's unwearable.",
    "jacket", "review", "decrease", "medium", "I returned this jacket the same day")

add("real", "The bakery says its holiday pie orders are already booked solid through Christmas Eve.",
    "holiday pies", "trend", "increase", "high", "orders are already booked solid through Christmas Eve")

add("real", "A wave of counterfeit reviews artificially inflated this charger's rating before Amazon removed them.",
    "phone charger", "other", "unclear", "none", "artificially inflated this charger's rating")

add("real", "The toy company says preorders for the holiday doll line are already outpacing last year's entire season.",
    "holiday doll line", "product_launch", "increase", "high", "already outpacing last year's entire season")

add("real", "Local nurseries report a run on tomato seedlings every year as soon as the last frost passes.",
    "tomato seedlings", "weather", "increase", "medium", "a run on tomato seedlings every year")

add("real", "This coffee maker broke on day one. Sent it back immediately.",
    "coffee maker", "review", "decrease", "low", "broke on day one")

add("real", "The retailer quietly discontinued the scent, and now open bottles are reselling online for triple the original price.",
    "perfume", "shortage", "increase", "explicit_numeric", "reselling online for triple the original price",
    numeric_magnitude=3)

add("real", "Buy one get one free on all board games this week only, in-store and online.",
    "board games", "promotion", "increase", "none", "Buy one get one free on all board games this week only")

add("real", "The airline's new nonstop route to Lisbon sold out its first three flights within a day of going on sale.",
    "airline route to Lisbon", "product_launch", "increase", "high", "sold out its first three flights within a day")

add("real", "Home heating oil deliveries are backed up two weeks as the cold snap drags on.",
    "heating oil", "weather", "increase", "medium", "backed up two weeks as the cold snap drags on")

add("real", "This is genuinely the best pair of headphones I've owned, buying a second pair as a gift.",
    "headphones", "review", "increase", "low", "buying a second pair as a gift")

add("real", "Warehouse club says paper towel demand has normalized after last month's brief panic-buying spike.",
    "paper towels", "trend", "neutral", "none", "demand has normalized after last month's brief panic-buying spike")

add("real", "The skincare brand pulled the product from shelves after a wave of allergic-reaction complaints online.",
    "skincare product", "other", "decrease", "medium", "pulled the product from shelves after a wave of allergic-reaction complaints")

add("real", "Costco's rotisserie chicken price has stayed at $4.99 for over a decade despite inflation.",
    "rotisserie chicken", "other", "neutral", "none", "price has stayed at $4.99 for over a decade")

add("real", "The shoe brand's collab with the designer sold out globally in under four minutes.",
    "designer shoe collab", "product_launch", "increase", "explicit_numeric", "sold out globally in under four minutes",
    numeric_magnitude=4)

add("real", "Local florists say Valentine's Day rose orders are down sharply this year compared to last.",
    "roses", "trend", "decrease", "medium", "orders are down sharply this year compared to last")

add("real", "This vacuum cleaner lost suction within a month, very disappointed.",
    "vacuum cleaner", "review", "decrease", "low", "lost suction within a month")

add("real", "The grocery chain says demand for plant-based meat alternatives has plateaued after years of growth.",
    "plant-based meat", "trend", "neutral", "none", "demand for plant-based meat alternatives has plateaued")

add("real", "Snow shovel sales spiked overnight as the first big storm of the season approaches the Midwest.",
    "snow shovels", "weather", "increase", "high", "sales spiked overnight as the first big storm of the season approaches")

add("real", "A factory fire at the supplier has halted shipments of the popular action figure indefinitely.",
    "action figure", "shortage", "increase", "high", "halted shipments of the popular action figure indefinitely")

add("real", "This mattress is amazing, best sleep I've had in years, highly recommend.",
    "mattress", "review", "increase", "low", "best sleep I've had in years")

add("real", "The department store's spring clearance event cuts prices on winter coats by up to 70%.",
    "winter coats", "promotion", "increase", "explicit_numeric", "cuts prices on winter coats by up to 70%",
    numeric_magnitude=70)

add("real", "Wholesale clubs report office chair sales cooling off now that most companies have finished return-to-office moves.",
    "office chairs", "trend", "decrease", "medium", "sales cooling off now that most companies have finished return-to-office moves")

add("real", "The limited-edition sneaker drop is already reselling for five times retail on resale apps.",
    "limited-edition sneakers", "shortage", "increase", "explicit_numeric", "reselling for five times retail",
    numeric_magnitude=5)

add("real", "Farmers market vendors say demand for local honey has been steady for the past three seasons, no real change.",
    "local honey", "trend", "neutral", "none", "demand for local honey has been steady for the past three seasons, no real change")

add("real", "The airline reported a surge in bookings to Japan after the yen hit a two-decade low against the dollar.",
    "flights to Japan", "trend", "increase", "medium", "a surge in bookings to Japan")

add("real", "This children's book has been on back order at every major retailer since the author's TV interview aired.",
    "children's book", "shortage", "increase", "high", "on back order at every major retailer")

add("real", "The store manager says foot traffic has dropped noticeably since the new outlet mall opened nearby.",
    "store foot traffic", "other", "decrease", "medium", "foot traffic has dropped noticeably")

add("real", "Costume shops report Halloween decoration sales are tracking well below last year's pace.",
    "Halloween decorations", "trend", "decrease", "medium", "sales are tracking well below last year's pace")

add("real", "The bike shop said e-bike sales have roughly tripled since the city added new dedicated bike lanes.",
    "e-bikes", "trend", "increase", "explicit_numeric", "sales have roughly tripled",
    numeric_magnitude=3)

add("real", "I've bought this same detergent for ten years and it still works exactly as well as always.",
    "detergent", "review", "neutral", "none", "works exactly as well as always")

add("real", "The startup's new noise-cancelling earbuds got a glowing review from a major tech outlet this morning.",
    "noise-cancelling earbuds", "review", "increase", "none", "got a glowing review from a major tech outlet")

add("real", "A listeria scare has pulled the frozen waffles from every major grocery chain in the region.",
    "frozen waffles", "shortage", "decrease", "high", "pulled the frozen waffles from every major grocery chain")

add("real", "The toy retailer says holiday demand forecasts for board games are up modestly, roughly 8% year over year.",
    "board games", "trend", "increase", "explicit_numeric", "up modestly, roughly 8% year over year",
    numeric_magnitude=8)

add("real", "This paint peeled off the wall within a week. Waste of money.",
    "paint", "review", "decrease", "low", "peeled off the wall within a week")

add("real", "The furniture chain is clearing out last season's sofas at half price to make room for new inventory.",
    "sofas", "promotion", "increase", "explicit_numeric", "clearing out last season's sofas at half price",
    numeric_magnitude=50)

add("real", "Weather forecasters expect a mild fall, and retailers are already bracing for soft demand on wool sweaters.",
    "wool sweaters", "weather", "decrease", "medium", "bracing for soft demand on wool sweaters")

# ---------------------------------------------------------------------------
# SYNTHETIC / CONTROLLED, ~25 examples (clear-cut ground truth by construction)
# ---------------------------------------------------------------------------

_synthetic_entities = [
    "blue widgets", "compact drones", "garden hoses", "wireless routers",
    "yoga mats", "insulated lunch boxes", "folding bikes", "espresso machines",
    "desk lamps", "hiking boots",
]

_synthetic_templates = [
    ("Demand for {e} increased sharply after the store announced a 25% discount.",
     "promotion", "increase", "explicit_numeric", "increased sharply after the store announced a 25% discount", 25),
    ("Sales of {e} dropped after the manufacturer raised prices by 15%.",
     "other", "decrease", "explicit_numeric", "dropped after the manufacturer raised prices by 15%", 15),
    ("{e} are completely out of stock at every store in the city.",
     "shortage", "increase", "high", "completely out of stock at every store in the city", None),
    ("The new {e} launched today to mixed reviews from early buyers.",
     "product_launch", "unclear", "none", "launched today to mixed reviews", None),
    ("A cold snap this week caused a small uptick in demand for {e}.",
     "weather", "increase", "low", "caused a small uptick in demand", None),
    ("{e} remain on the shelf, sales have been flat for months.",
     "trend", "neutral", "none", "sales have been flat for months", None),
    ("Customers gave the {e} a five-star rating and say they would buy again.",
     "review", "increase", "low", "would buy again", None),
    ("Reviewers say the {e} broke within days and demand has since collapsed.",
     "review", "decrease", "medium", "demand has since collapsed", None),
]

for i, ent in enumerate(_synthetic_entities):
    text_t, ev, dr, mag, span_t, num = _synthetic_templates[i % len(_synthetic_templates)]
    text = text_t.format(e=ent)
    span = span_t.format(e=ent) if "{e}" in span_t else span_t
    add("synthetic", text, ent, ev, dr, mag, span, numeric_magnitude=num)

# a second pass through templates with different entities to reach ~25
for i, ent in enumerate(_synthetic_entities):
    text_t, ev, dr, mag, span_t, num = _synthetic_templates[(i + 3) % len(_synthetic_templates)]
    text = text_t.format(e=ent)
    span = span_t.format(e=ent) if "{e}" in span_t else span_t
    add("synthetic", text, ent, ev, dr, mag, span, numeric_magnitude=num)

add("synthetic", "The store reported a 50% increase in umbrella sales during last week's rainstorm.",
    "umbrellas", "weather", "increase", "explicit_numeric", "50% increase in umbrella sales during last week's rainstorm",
    numeric_magnitude=50)
add("synthetic", "There is no mention of any product, price, or event in this sentence.",
    None, "other", "unclear", "none", "")
add("synthetic", "Bicycle sales fell by exactly 10% last quarter according to the manufacturer's report.",
    "bicycles", "other", "decrease", "explicit_numeric", "fell by exactly 10% last quarter",
    numeric_magnitude=10)
add("synthetic", "The candle shop's new scent launched to no measurable change in weekly sales.",
    "candles", "product_launch", "neutral", "none", "no measurable change in weekly sales")
add("synthetic", "Grocery stores are limiting flour purchases to two bags per customer due to a shortage.",
    "flour", "shortage", "increase", "medium", "limiting flour purchases to two bags per customer due to a shortage")

# ---------------------------------------------------------------------------
# ADVERSARIAL, ~10 dedicated hard examples: negation, sarcasm, indirect, none
# ---------------------------------------------------------------------------

add("adversarial", "Demand for the tablet did NOT increase after the price cut, contrary to what the company expected.",
    "tablet", "promotion", "neutral", "none", "did NOT increase after the price cut")

add("adversarial", "Oh sure, because THIS is exactly the umbrella everyone's been dying to buy in a drought. Sitting on shelves for months.",
    "umbrella", "trend", "decrease", "medium", "Sitting on shelves for months")

add("adversarial", "It's not that people don't want the product, it's that nobody can find it anywhere right now.",
    "product", "shortage", "increase", "medium", "nobody can find it anywhere right now")

add("adversarial", "The report mentions three unrelated products but says nothing about how well any of them are selling.",
    None, "other", "unclear", "none", "")

add("adversarial", "Sales weren't down, exactly, they just weren't up either, roughly the same as last quarter.",
    "product", "other", "neutral", "none", "roughly the same as last quarter")

add("adversarial", "Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.",
    "limited edition item", "other", "unclear", "none", "leftover inventory they couldn't move")

add("adversarial", "You'd think after the recall nobody would want these car seats anymore, but preorders for the replacement model are already sold out.",
    "car seats", "product_launch", "increase", "high", "preorders for the replacement model are already sold out")

add("adversarial", "The article discusses inflation trends broadly without naming any specific product or brand.",
    None, "other", "unclear", "none", "")

add("adversarial", "Nobody is NOT buying these, if that makes sense, it's just that the shelves keep emptying out.",
    "product", "shortage", "increase", "medium", "the shelves keep emptying out")

add("adversarial", "Sure, sales are 'booming,' if you count going from three units a week to four.",
    "product", "trend", "increase", "low", "going from three units a week to four")

# ---------------------------------------------------------------------------

def main():
    out_path = os.path.join(os.path.dirname(__file__), "dataset.jsonl")
    with open(out_path, "w", encoding="utf-8") as f:
        for idx, (cat, text, label) in enumerate(EXAMPLES):
            record = {
                "id": f"ex_{idx:04d}",
                "category": cat,
                "text": text,
                "label": label,
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    counts = {}
    for cat, _, _ in EXAMPLES:
        counts[cat] = counts.get(cat, 0) + 1
    print(f"Wrote {len(EXAMPLES)} examples to {out_path}")
    print("Composition:", counts)


if __name__ == "__main__":
    main()
