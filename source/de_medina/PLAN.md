# de_medina: plan, waiting for approval

**Story.** Market day in an old hill town. Everybody left in a hurry: the bread is still in the oven, laundry hangs over the lanes, a tap runs.
The town climbs 290 units from the taxi stand at the bottom to the old fort at the top. Mode: bomb only.

**Two sites that play differently**
- **A, the tannery** (lowest point of the town). Open court full of round dye pits in red, yellow and blue, with terraces around it. Wading through a pit is slow and loud. Mark: one slipper, "LEFT SHOES ONLY".
- **B, the funduq** (the heart of the town). Old merchants' inn: tight court, a gallery all around it upstairs, carpet bales for cover. Mark: a sleeping cat, "DO NOT WAKE".

**Tricks**
1. **Pigeons.** Whoever crosses the pigeon roof sends the flock up: visible from the lanes nearby, and loud. Crouch and they stay.
2. **Cloth awnings** cross the lanes. They carry you, but a few bullets drop whoever stands on one.
3. **Bread oven smoke** at the bakers' corner drifts across the lane and thins every few seconds.
4. **The big family's house** cuts from the seven turns to the souk: fast, dark, creaking stairs, and a way up to the roofs.
5. **The well.** The drains come up inside it: into the square, or through a cellar into B.
6. **Rope** from the pigeon roof down to the gallery of B: one way, quick, everybody hears the pulley.

**Atmosphere, place by place**: taxi stand (dust, old cars), seven turns (blue walls, narrow), covered souk (stripes of light, spices, lamps), dyers' street (wet wool in colours overhead), weavers' passage (looms, half dark), rampart (wind, wide view over the roofs, but the fort walls keep the far town out of sight), drains (green light through grates).

**Rule for every way:** each 3 to 4 seconds something changes: a turn, steps, a door, a view, a risk or a choice.

**Times** (estimates from `plan.py`, straight ways with a factor for bends): T to A 19 s, T to B 17 s, CT to A 15 s, CT to B 11 s, A to B 12 s.

**100 fps by layout.** Budget per view, worst direction: 800 world polygons and 9,000 model triangles, about 115 fps by the formula in `lab/cost.py`. Lanes turn every 400 to 700 units, house blocks stand higher than the roof ways next to them so that no roof overlooks the whole town, no plants in masses. Checked at the rough version, and at every step after it.

**Steps:** plan, rough playable version, full version, test in the real game.

Bare materials in the rough version are meant for testing the ways only.
