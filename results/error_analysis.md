# Error Analysis


## rule_based


### implicit_signal_missed (47 cases)

- **Text**: I waited six weeks for my KitchenAid mixer because they were on backorder everywhere.
  - gold: direction=increase, event_type=shortage, magnitude=medium, entity=KitchenAid mixer
  - pred: direction=unclear, event_type=shortage, magnitude=high, entity=None, evidence_span='backorder'
- **Text**: Target is offering 30% off all patio furniture this weekend only.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=patio furniture
  - pred: direction=unclear, event_type=promotion, magnitude=explicit_numeric, entity=Target, evidence_span='% off'
- **Text**: Best Buy slashed prices on last year's PS5 consoles by $100 ahead of the new model launch.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=PS5 consoles
  - pred: direction=unclear, event_type=promotion, magnitude=explicit_numeric, entity=Best Buy, evidence_span='slashed prices'
- **Text**: Preorders for the new Nintendo console crashed the retailer's website within minutes of opening.
  - gold: direction=increase, event_type=product_launch, magnitude=high, entity=Nintendo console
  - pred: direction=unclear, event_type=product_launch, magnitude=none, entity=Preorders, evidence_span='Preorder'
- **Text**: A brutal heat wave across the Southwest has pushed sales of portable air conditioners through the roof.
  - gold: direction=increase, event_type=weather, magnitude=high, entity=portable air conditioners
  - pred: direction=unclear, event_type=promotion, magnitude=none, entity=None, evidence_span='sale'

### entity_confusion (42 cases)

- **Text**: Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.
  - gold: direction=unclear, event_type=product_launch, magnitude=none, entity=iPhone 17
  - pred: direction=unclear, event_type=product_launch, magnitude=none, entity=Apple, evidence_span='unveiled'
- **Text**: An unusually mild winter in the Northeast has left space heater retailers with shelves full of unsold stock.
  - gold: direction=decrease, event_type=weather, magnitude=medium, entity=space heaters
  - pred: direction=decrease, event_type=weather, magnitude=medium, entity=An, evidence_span='unsold'
- **Text**: A viral celebrity endorsement sent this skincare serum's sales up 400% in a single week, according to the brand.
  - gold: direction=increase, event_type=trend, magnitude=explicit_numeric, entity=skincare serum
  - pred: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=None, evidence_span='up '
- **Text**: Demand for artificial Christmas trees always spikes in the first two weeks of November.
  - gold: direction=increase, event_type=trend, magnitude=medium, entity=artificial Christmas trees
  - pred: direction=increase, event_type=other, magnitude=low, entity=Demand, evidence_span='spike'
- **Text**: Local hardware stores report generators flying off the shelves as the hurricane approaches the coast.
  - gold: direction=increase, event_type=weather, magnitude=high, entity=generators
  - pred: direction=increase, event_type=shortage, magnitude=high, entity=Local, evidence_span='flying off the shelves'

### adversarial_case_missed (5 cases)

- **Text**: Oh sure, because THIS is exactly the umbrella everyone's been dying to buy in a drought. Sitting on shelves for months.
  - gold: direction=decrease, event_type=trend, magnitude=medium, entity=umbrella
  - pred: direction=unclear, event_type=weather, magnitude=none, entity=Oh, evidence_span='drought'
- **Text**: It's not that people don't want the product, it's that nobody can find it anywhere right now.
  - gold: direction=increase, event_type=shortage, magnitude=medium, entity=product
  - pred: direction=unclear, event_type=shortage, magnitude=high, entity=It, evidence_span='nobody can find it'
- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=other, magnitude=low, entity=Wow, evidence_span='drop'
- **Text**: The article discusses inflation trends broadly without naming any specific product or brand.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=None
  - pred: direction=neutral, event_type=trend, magnitude=none, entity=None, evidence_span='flat'
- **Text**: Nobody is NOT buying these, if that makes sense, it's just that the shelves keep emptying out.
  - gold: direction=increase, event_type=shortage, magnitude=medium, entity=product
  - pred: direction=unclear, event_type=shortage, magnitude=high, entity=Nobody, evidence_span='shelves keep emptying'

### other_direction_error (4 cases)

- **Text**: Three stars. Fine for the price, nothing special, works as described.
  - gold: direction=neutral, event_type=review, magnitude=none, entity=product
  - pred: direction=unclear, event_type=review, magnitude=none, entity=Three, evidence_span='star'
- **Text**: A wave of counterfeit reviews artificially inflated this charger's rating before Amazon removed them.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=phone charger
  - pred: direction=neutral, event_type=review, magnitude=none, entity=None, evidence_span='flat'
- **Text**: The limited-edition sneaker drop is already reselling for five times retail on resale apps.
  - gold: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=limited-edition sneakers
  - pred: direction=decrease, event_type=promotion, magnitude=medium, entity=None, evidence_span='drop'
- **Text**: I've bought this same detergent for ten years and it still works exactly as well as always.
  - gold: direction=neutral, event_type=review, magnitude=none, entity=detergent
  - pred: direction=unclear, event_type=other, magnitude=none, entity=None, evidence_span=''

### hallucinated_magnitude (2 cases)

- **Text**: TikTok users are obsessed with a $12 mini waffle maker, and it's now the top seller in its category.
  - gold: direction=increase, event_type=trend, magnitude=high, entity=mini waffle maker
  - pred: direction=unclear, event_type=trend, magnitude=explicit_numeric, entity=TikTok, evidence_span='TikTok'
- **Text**: Costco's rotisserie chicken price has stayed at $4.99 for over a decade despite inflation.
  - gold: direction=neutral, event_type=other, magnitude=none, entity=rotisserie chicken
  - pred: direction=neutral, event_type=other, magnitude=explicit_numeric, entity=Costco, evidence_span='flat'

### negation_or_ambiguity_missed (1 cases)

- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=other, magnitude=low, entity=Wow, evidence_span='drop'

## sentiment


### implicit_signal_missed (56 cases)

- **Text**: Stanley tumblers are sold out at every Target within 50 miles, employees say restocks sell out within the hour.
  - gold: direction=increase, event_type=shortage, magnitude=high, entity=Stanley tumblers
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''
- **Text**: I waited six weeks for my KitchenAid mixer because they were on backorder everywhere.
  - gold: direction=increase, event_type=shortage, magnitude=medium, entity=KitchenAid mixer
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''
- **Text**: Target is offering 30% off all patio furniture this weekend only.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=patio furniture
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''
- **Text**: Preorders for the new Nintendo console crashed the retailer's website within minutes of opening.
  - gold: direction=increase, event_type=product_launch, magnitude=high, entity=Nintendo console
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''
- **Text**: An unusually mild winter in the Northeast has left space heater retailers with shelves full of unsold stock.
  - gold: direction=decrease, event_type=weather, magnitude=medium, entity=space heaters
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''

### entity_confusion (31 cases)

- **Text**: Best Buy slashed prices on last year's PS5 consoles by $100 ahead of the new model launch.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=PS5 consoles
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='Best'
- **Text**: This blender stopped working after two weeks. Total waste of money, do not buy.
  - gold: direction=decrease, event_type=review, magnitude=low, entity=blender
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='waste'
- **Text**: Absolutely love these running shoes, ordering a second pair in a different color right now.
  - gold: direction=increase, event_type=review, magnitude=low, entity=running shoes
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='love'
- **Text**: A viral celebrity endorsement sent this skincare serum's sales up 400% in a single week, according to the brand.
  - gold: direction=increase, event_type=trend, magnitude=explicit_numeric, entity=skincare serum
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='endorsement'
- **Text**: Reviewers are calling this the worst laptop the company has ever shipped, citing constant crashes.
  - gold: direction=decrease, event_type=review, magnitude=medium, entity=laptop
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='worst'

### adversarial_case_missed (8 cases)

- **Text**: Demand for the tablet did NOT increase after the price cut, contrary to what the company expected.
  - gold: direction=neutral, event_type=promotion, magnitude=none, entity=tablet
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='increase'
- **Text**: Oh sure, because THIS is exactly the umbrella everyone's been dying to buy in a drought. Sitting on shelves for months.
  - gold: direction=decrease, event_type=trend, magnitude=medium, entity=umbrella
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='sure'
- **Text**: It's not that people don't want the product, it's that nobody can find it anywhere right now.
  - gold: direction=increase, event_type=shortage, magnitude=medium, entity=product
  - pred: direction=unclear, event_type=other, magnitude=none, entity=None, evidence_span='want'
- **Text**: The report mentions three unrelated products but says nothing about how well any of them are selling.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=None
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='well'
- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='Wow'

### other_direction_error (7 cases)

- **Text**: Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.
  - gold: direction=unclear, event_type=product_launch, magnitude=none, entity=iPhone 17
  - pred: direction=neutral, event_type=other, magnitude=none, entity=None, evidence_span=''
- **Text**: A brutal heat wave across the Southwest has pushed sales of portable air conditioners through the roof.
  - gold: direction=increase, event_type=weather, magnitude=high, entity=portable air conditioners
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='brutal'
- **Text**: Three stars. Fine for the price, nothing special, works as described.
  - gold: direction=neutral, event_type=review, magnitude=none, entity=product
  - pred: direction=unclear, event_type=other, magnitude=none, entity=None, evidence_span='special'
- **Text**: Warehouse club says paper towel demand has normalized after last month's brief panic-buying spike.
  - gold: direction=neutral, event_type=trend, magnitude=none, entity=paper towels
  - pred: direction=unclear, event_type=other, magnitude=none, entity=None, evidence_span='demand'
- **Text**: The grocery chain says demand for plant-based meat alternatives has plateaued after years of growth.
  - gold: direction=neutral, event_type=trend, magnitude=none, entity=plant-based meat
  - pred: direction=unclear, event_type=other, magnitude=none, entity=None, evidence_span='growth'

### negation_or_ambiguity_missed (4 cases)

- **Text**: Farmers market vendors say demand for local honey has been steady for the past three seasons, no real change.
  - gold: direction=neutral, event_type=trend, magnitude=none, entity=local honey
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='no'
- **Text**: Demand for the tablet did NOT increase after the price cut, contrary to what the company expected.
  - gold: direction=neutral, event_type=promotion, magnitude=none, entity=tablet
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='increase'
- **Text**: The report mentions three unrelated products but says nothing about how well any of them are selling.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=None
  - pred: direction=decrease, event_type=other, magnitude=none, entity=None, evidence_span='well'
- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=increase, event_type=other, magnitude=none, entity=None, evidence_span='Wow'

## zero_shot


### entity_confusion (12 cases)

- **Text**: The airline is cutting fares on transatlantic routes by as much as 40% for the fall shoulder season.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=transatlantic flights
  - pred: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=transatlantic airline fares, evidence_span='The airline is cutting fares on transatlantic routes by as much as 40% for the fall shoulder season.'
- **Text**: Three stars. Fine for the price, nothing special, works as described.
  - gold: direction=neutral, event_type=review, magnitude=none, entity=product
  - pred: direction=neutral, event_type=review, magnitude=none, entity=None, evidence_span='Fine for the price, nothing special, works as described.'
- **Text**: Ticket resale prices for the reunion tour have tripled since the band announced only ten cities.
  - gold: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=concert tickets
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=reunion tour tickets, evidence_span='Ticket resale prices for the reunion tour have tripled since the band announced only ten cities.'
- **Text**: The retailer quietly discontinued the scent, and now open bottles are reselling online for triple the original price.
  - gold: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=perfume
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=scent, evidence_span='discontinued the scent, and now open bottles are reselling online for triple the original price'
- **Text**: The airline's new nonstop route to Lisbon sold out its first three flights within a day of going on sale.
  - gold: direction=increase, event_type=product_launch, magnitude=high, entity=airline route to Lisbon
  - pred: direction=increase, event_type=product_launch, magnitude=high, entity=airline's new nonstop route to Lisbon, evidence_span='sold out its first three flights within a day of going on sale'

### hallucinated_magnitude (3 cases)

- **Text**: Costco is rationing bottled water purchases to two cases per household ahead of the storm.
  - gold: direction=increase, event_type=shortage, magnitude=high, entity=bottled water
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=bottled water, evidence_span='Costco is rationing bottled water purchases to two cases per household ahead of the storm.'
- **Text**: Costco's rotisserie chicken price has stayed at $4.99 for over a decade despite inflation.
  - gold: direction=neutral, event_type=other, magnitude=none, entity=rotisserie chicken
  - pred: direction=neutral, event_type=other, magnitude=explicit_numeric, entity=Costco's rotisserie chicken, evidence_span='price has stayed at $4.99 for over a decade despite inflation'
- **Text**: Sure, sales are 'booming,' if you count going from three units a week to four.
  - gold: direction=increase, event_type=trend, magnitude=low, entity=product
  - pred: direction=increase, event_type=other, magnitude=explicit_numeric, entity=None, evidence_span='going from three units a week to four'

### negation_or_ambiguity_missed (2 cases)

- **Text**: Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.
  - gold: direction=unclear, event_type=product_launch, magnitude=none, entity=iPhone 17
  - pred: direction=increase, event_type=product_launch, magnitude=none, entity=iPhone 17, evidence_span='Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.'
- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=product_launch, magnitude=none, entity=limited edition, evidence_span="leftover inventory they couldn't move"

### implicit_signal_missed (2 cases)

- **Text**: A factory fire at the supplier has halted shipments of the popular action figure indefinitely.
  - gold: direction=increase, event_type=shortage, magnitude=high, entity=action figure
  - pred: direction=unclear, event_type=shortage, magnitude=high, entity=popular action figure, evidence_span='factory fire at the supplier has halted shipments of the popular action figure indefinitely'
- **Text**: The startup's new noise-cancelling earbuds got a glowing review from a major tech outlet this morning.
  - gold: direction=increase, event_type=review, magnitude=none, entity=noise-cancelling earbuds
  - pred: direction=unclear, event_type=review, magnitude=none, entity=noise-cancelling earbuds, evidence_span='got a glowing review from a major tech outlet this morning'

### other_direction_error (1 cases)

- **Text**: A wave of counterfeit reviews artificially inflated this charger's rating before Amazon removed them.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=phone charger
  - pred: direction=neutral, event_type=review, magnitude=none, entity=charger, evidence_span="A wave of counterfeit reviews artificially inflated this charger's rating before Amazon removed them."

### adversarial_case_missed (1 cases)

- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=product_launch, magnitude=none, entity=limited edition, evidence_span="leftover inventory they couldn't move"

## few_shot


### entity_confusion (13 cases)

- **Text**: The airline is cutting fares on transatlantic routes by as much as 40% for the fall shoulder season.
  - gold: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=transatlantic flights
  - pred: direction=increase, event_type=promotion, magnitude=explicit_numeric, entity=transatlantic routes, evidence_span='cutting fares on transatlantic routes by as much as 40%'
- **Text**: Three stars. Fine for the price, nothing special, works as described.
  - gold: direction=neutral, event_type=review, magnitude=none, entity=product
  - pred: direction=neutral, event_type=review, magnitude=none, entity=None, evidence_span='Fine for the price, nothing special, works as described.'
- **Text**: Ticket resale prices for the reunion tour have tripled since the band announced only ten cities.
  - gold: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=concert tickets
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=reunion tour tickets, evidence_span='Ticket resale prices for the reunion tour have tripled'
- **Text**: The retailer quietly discontinued the scent, and now open bottles are reselling online for triple the original price.
  - gold: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=perfume
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=scent, evidence_span='open bottles are reselling online for triple the original price'
- **Text**: The airline's new nonstop route to Lisbon sold out its first three flights within a day of going on sale.
  - gold: direction=increase, event_type=product_launch, magnitude=high, entity=airline route to Lisbon
  - pred: direction=increase, event_type=product_launch, magnitude=high, entity=airline's new nonstop route to Lisbon, evidence_span='sold out its first three flights within a day of going on sale'

### hallucinated_magnitude (6 cases)

- **Text**: TikTok users are obsessed with a $12 mini waffle maker, and it's now the top seller in its category.
  - gold: direction=increase, event_type=trend, magnitude=high, entity=mini waffle maker
  - pred: direction=increase, event_type=trend, magnitude=explicit_numeric, entity=$12 mini waffle maker, evidence_span="a $12 mini waffle maker, and it's now the top seller in its category"
- **Text**: Costco is rationing bottled water purchases to two cases per household ahead of the storm.
  - gold: direction=increase, event_type=shortage, magnitude=high, entity=bottled water
  - pred: direction=increase, event_type=shortage, magnitude=explicit_numeric, entity=bottled water, evidence_span='rationing bottled water purchases to two cases per household ahead of the storm'
- **Text**: Costco's rotisserie chicken price has stayed at $4.99 for over a decade despite inflation.
  - gold: direction=neutral, event_type=other, magnitude=none, entity=rotisserie chicken
  - pred: direction=unclear, event_type=other, magnitude=explicit_numeric, entity=Costco's rotisserie chicken, evidence_span='price has stayed at $4.99 for over a decade despite inflation'
- **Text**: Customers gave the folding bikes a five-star rating and say they would buy again.
  - gold: direction=increase, event_type=review, magnitude=low, entity=folding bikes
  - pred: direction=increase, event_type=review, magnitude=explicit_numeric, entity=folding bikes, evidence_span='five-star rating and say they would buy again'
- **Text**: Customers gave the wireless routers a five-star rating and say they would buy again.
  - gold: direction=increase, event_type=review, magnitude=low, entity=wireless routers
  - pred: direction=increase, event_type=review, magnitude=explicit_numeric, entity=wireless routers, evidence_span='five-star rating and say they would buy again'

### negation_or_ambiguity_missed (2 cases)

- **Text**: Apple unveiled the iPhone 17 today with a redesigned camera system and a new titanium finish.
  - gold: direction=unclear, event_type=product_launch, magnitude=none, entity=iPhone 17
  - pred: direction=increase, event_type=product_launch, magnitude=none, entity=iPhone 17, evidence_span='Apple unveiled the iPhone 17 today'
- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=product_launch, magnitude=high, entity=limited edition drop, evidence_span="leftover inventory they couldn't move"

### implicit_signal_missed (1 cases)

- **Text**: The startup's new noise-cancelling earbuds got a glowing review from a major tech outlet this morning.
  - gold: direction=increase, event_type=review, magnitude=none, entity=noise-cancelling earbuds
  - pred: direction=unclear, event_type=review, magnitude=none, entity=noise-cancelling earbuds, evidence_span='got a glowing review from a major tech outlet this morning'

### adversarial_case_missed (1 cases)

- **Text**: Wow, another 'limited edition' drop that definitely isn't just leftover inventory they couldn't move.
  - gold: direction=unclear, event_type=other, magnitude=none, entity=limited edition item
  - pred: direction=decrease, event_type=product_launch, magnitude=high, entity=limited edition drop, evidence_span="leftover inventory they couldn't move"
