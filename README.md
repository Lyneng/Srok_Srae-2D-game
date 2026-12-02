# Srok Srae (ស្រុកស្រែ) — v0.14.1

A Stardew-style Khmer farming game for **Defold 1.14.1**. The text is in English, and the seasons and festivals are Khmer.

## Run
In Defold, choose **Open From Disk…**, pick `game.project`, then **Project > Build** (Ctrl/Cmd+B).

## v0.14.1: fixes
- **World map (M)** showed blank or misplaced zones since the HD change. It is rebuilt, so every zone picture is back.
- **Crop timers and the "E ..." labels** are placed correctly when the window is resized or maximized. Before, they drifted away from what they belonged to.
- **Terrain tiles** no longer show square seams: the 32px grass, dirt and water noise now repeats exactly every tile.

## New in v0.14: art redrawn natively at 32px
Drawn directly at 32px (`tools/art_v13.py`), not upscaled:
- **Player** (32x48): every modular part (legs, pants, boots, torso, arms, sleeves, head, eyes, hair, accessories, hats) with a lit top-left edge, a shaded bottom-right edge and an outline.
- **Villagers and NPCs** (32x48), composed from the same parts, with their own details (glasses, cane, sashes, aprons, robes).
- **Tool icons** (32x32): hoe, watering can, axe, pickaxe, knife, sickle, fishing rods and the copper versions.
- **Accessory and hat icons** (32x32).
- **Terrain tiles** (32x32): grass, field, forest floor, dirt path, sand, stone, water with banks, and dock planks, with smoother noise, edges and tufts.

Still upscaled 2x from the 16px art (see v0.13): buildings, trees, rocks, crops, fruit trees, animals, and the other item and food icons.

## New in v0.13: HD graphics
- All world art (terrain tiles, buildings, trees, crops, animals, villagers and the player parts) and the item icons are now rendered at **2x resolution**: tiles are 32x32 and the player is 32x48 pixels.
- The 2x versions come from an edge-smoothing upscale (Scale2x, in `tools/art_hd.py`) of the existing pixel art, not from new hand-drawn detail. Corners are rounder and the pixels are finer.
- The game world is unchanged: sprites and tilemaps are scaled by 0.5, so a tile is still 16 world units. Saves, collision, speeds and the camera all behave as before.
- Texture filtering is now **linear** (`game.project`), so the HD art stays smooth at the 3x camera zoom (1.5 screen pixels per art pixel). To go back to crisp pixels, set both filters back to `nearest` and the camera zoom (`main/camera.go` and `CAMERA_ZOOM` in `game.script`) to 4.
- Panels, buttons and the title screen art are unchanged.

## New in v0.12: a modular character
- The player is now built from **separate body parts**, each its own sprite: legs, pants, boots, torso, arms, sleeves, head, eyes, hair, accessory and hat. Arms, sleeves, legs and boots swing on their own while you walk.
- The character creator has three new rows: **Head** (Round, Oval, Square), **Eyes** (Dots, Wide, Happy) and **Shoes** (Boots, Sandals, Barefoot). It now has 11 rows.
- Skin tints the legs, arms and head together. Shirt colour tints the torso and sleeves.
- Old saves load as before: the new options default to Round head, Dots eyes and Boots.
- Code: `tools/art_v10f.py` draws the parts (`PARTS`, `PART_STYLES`) and `main/character.lua` maps a look onto them. To add a part, add it to both lists, draw it in `part_layer()` and re-run `tools/build_world.py`. Villagers and NPCs are unchanged.

## New in v0.11
- **Gold shows as "G"** everywhere: the HUD plaque, shops, quest rewards and dialogue.
- **Cosy tool icons.** The hoe, watering can, axe, pickaxe, knife, sickle and both fishing rods (plus their copper versions) are redrawn with shading, krama-wrapped handles and warm outlines.
- **Accessories shop** in Phsar (the pink shophouse), run by Sreypov. Buy sunglasses, a gold necklace (2 G), a krama scarf, a jasmine garland or a bamboo backpack, and they show on your character. The shop also sells hats (straw hat, krama wrap, flower). Anything you buy can be worn again for free, and there are "take off" rows. Accessories use a new `acc` sprite layer.
- **Angkor Wat** (renamed from the Angkor ruins), rebuilt as a walled temple in a moat: corner towers, a gopura gate, a five-tower temple with palms and a stone courtyard, and a naga causeway with lions leading south to a dirt road. The entrance from the forest is now on the south-west edge. Old saves get a fresh Angkor Wat when loaded.

## New in v0.10: a bigger Srok Srae
**A cosy new look**
- New pixel font, "Srok Pixel", built from Bitter Bold (OFL). It lives in `assets/fonts/`.
- Wooden plank menu buttons, and two waving Cambodian flags on the title screen.
- A gold plaque under your riel, and four bars at the bottom right: health, hunger, thirst and energy.

**Health, hunger, thirst and running**
- Hunger and thirst go down through the day. Food fills hunger, drinks fill thirst.
- At 0 hunger or 0 thirst you lose health. If both stay above half, health comes back slowly.
- If your health hits 0 you collapse and wake up at home with a small fine.
- **F** eats the food in your hand. If you aren't holding food, F picks whatever helps most right now.
- **E facing a river, pond or the sea** gives you a free drink.
- Hold **SHIFT** to run, 1.65x faster. Running uses a little energy, and you get hungry and thirsty twice as fast.

**New shops** (all use one shop menu: keys 1-0 or click)

| Shop | Where | Sells |
|---|---|---|
| Bong Srey's Kitchen | Village | Bai sach chrouk, kuy teav, num banh chok, lok lak, nom pang, ak ambok, water |
| Kafe Srok Srae | Village and Kep | Iced coffee, sugarcane juice, iced tea, fruit shake, num krok |
| Phsar Silk & Clothes | Town | 8 outfits, some paid in gold. Outfits you own can be worn again for free |
| Meas Goldsmith | Town | Buy gold for 30,000 riel a chi, sell it for 25,000, or smelt 5 Gold Nuggets into 1 G |
| Pou Chea's Livestock Pen | Town | Chickens, ducks, cows, goats, pigs, Chicken Feed, Hay and Fish Fry. You can also sell your animals here |
| Kep Crab Market | Kep | Kep crab with Kampot pepper, grilled squid, coconuts |
| Fruit saplings | Yeay Sok (ask her) | Banana, papaya, mango, coconut, jackfruit, durian |

- Every shopkeeper is an NPC you can talk to. Pressing E on their counter also opens the shop.
- Yeay Sok's stall now lists up to 9 items, to fit the new seeds.

**Gold currency (Meas)**
- Gold is counted in G (1 G = 1 chi of gold).
- Get it from the Village Chief and Achar Sok's quests, or from the goldsmith.
- Some clothes cost gold.

**Farm animals and their products**
- There is a **chicken coop** and a **cow house** east of the farm pond, with pens in front.
  - Chickens and ducks live in the coop (8 at most).
  - Cows, goats and pigs live in the cow house (5 at most).
- To feed them, press E at the coop with Chicken Feed in your bag, or at the cow house with Hay. Each animal eats one portion a night.
- A fed animal makes something every night: eggs, duck eggs, milk or goat milk. Collect it with E at the building.
- Pigs make nothing, but they're worth more for every day you feed them. Sell them at Pou Chea's.
- **Fish fry** go in your farm pond. Feed them with E facing the pond. After 7 fed days, net them with E.
- Your animals walk around their pens, and you can pet them.

**10 new crops**

| Season | New crops |
|---|---|
| Hot | Eggplant, Cucumber, Peanut |
| Rainy | Ginger, Kampot Pepper, Taro, Bitter Melon |
| Cool | Sweet Potato, Tomato, Mustard Greens |

- **Crop timers**: crops near you show how many days are left ("3d"), and "dry" if they haven't been watered today. Ripe crops say "Ready!".

**Fruit trees**
- Plant saplings on the grass of your farm (not in the field).
- A sapling grows through 3 stages, then fruits every few days, all year round.
- Press E or SPACE to pick the fruit. Hitting a tree with an axe 8 times chops it down.
- Fruit is food. Coconuts are good for thirst.

| Tree | First fruit | Then every | Fruit per harvest |
|---|---|---|---|
| Banana | 6 days | 2 days | 4 |
| Papaya | 7 days | 2 days | 2 |
| Mango | 10 days | 3 days | 3 |
| Coconut | 10 days | 3 days | 2 |
| Jackfruit | 12 days | 4 days | 1 |
| Durian | 14 days | 5 days | 1 |

**Bigger maps and 3 new zones**
- Every map is bigger:

  | Zone | v0.9 size | v0.10 size |
  |---|---|---|
  | Farm | 40x30 | 52x40 |
  | Village | 40x28 | 60x40 |
  | Wat | 32x24 | 40x32 |
  | Tonle Sap | 40x18 | 52x22 |
  | Forest | 40x30 | 52x40 |

- Old saves still work. The maps grew at the top and the right, and the new land is filled in when you load.
- The farm also has a second field north of the road.
- **Phsar (Town)**, north-east of the village: the clothes shop, goldsmith, shophouses, market stalls and the livestock pen.
- **Kep (Beach)**, east of the Tonle Sap: the sea (you can fish there), coconut palms, fishing boats, the crab market and a cafe.
- **Angkor Wat**, east of the forest: see v0.11. There are lots of gold, copper and stone rocks around the moat.
- New buildings:
  - in the village: big and small stilt houses, huts, the Village Chief's house, a Cambodian flag pole, the food shop and the cafe;
  - the redesigned market stall (tin roof) and the redesigned sugar palm (derm thnot).

**People**
- **Villagers walk around** the village, town, wat and Kep: men, women, a grandma and children. Talk to them (E) for local chat and tips.
- **Village Chief, Mekhum Sarin** (village, in front of his big house) gives a chain of 6 quests that pay in gold: paths, rice store, school eggs, mangoes, Kampot pepper and gold from the ruins.
- **Achar Sok** (at the wat) asks for help with the wat kitchen first. After that he has a quest for every festival: New Year, Visak Bochea, Royal Ploughing, Pchum Ben, Kathen and the Water Festival.
  - Festival quests only appear on the festival days, and can be done once a year.

**Code**
- New modules:
  - `main/needs.lua`: health, hunger and thirst.
  - `main/vendors.lua`: all the new shops.
  - `main/livestock.lua`: farm animals.
- New art modules:
  - `tools/art_v10a.py`: crops, fruit trees, cow, pig, goat, products.
  - `tools/art_v10b.py`: buildings, ruins, beach, flag, palm.
  - `tools/art_v10c.py`: food icons, villagers, shopkeepers.
- New tool: `tools/font.py` (the pixel font).
- Save files keep version 3, so v0.9 saves load. The new fields start at their defaults.

## v0.9: Stardew-style characters, choppable farm, delete saves
**Characters**
- The player and every NPC are redrawn in a Stardew style:
  - bigger round heads, 2-pixel eyes and rosy cheeks;
  - shaded hair with a shine;
  - 3-tone clothes, boots and a little bob when walking.
- The straw hat is now a Khmer conical hat (doun).
- Frames are still 16x24 with the same layers, so the character creator, colours and saves all still work.
- New dialogue portraits for Grandpa, Yeay Sok, the monk, Pou Rith and Lina:
  - shaded faces with eye whites and shine;
  - hair highlights and shaded clothes.

**Breakable trees and more objects**
- The farm field now starts overgrown, like a new Stardew farm:
  - mango and teak trees, saplings, stumps, logs and a boulder;
  - twigs, pebbles, weeds and rocks.
  - Clear it to make room for crops. Nothing grows back inside the field.
- **Chopping a tree leaves a stump.** Chop the stump too for extra wood (the toast says "Timber!").
- New objects:

  | Object | Tool | Hits | Drops |
  |---|---|---|---|
  | Teak tree | axe | 6 | 6-9 wood (leaves a stump) |
  | Sapling | axe | 1 | 1-2 wood, fiber |
  | Stump | axe | 3 | 2-4 wood |
  | Log | axe | 5 | 6-10 wood |
  | Bush | axe | 2 | 2-3 fiber, maybe wood |
  | Boulder | pickaxe | 8 | 6-10 stone, maybe copper |
  | Twig | anything | 1 | 1-2 wood |
  | Pebble | pickaxe | 1 | 1-2 stone |

- Every zone has more of them: the forest is a real woodland, and the river and wat have boulders, twigs and pebbles.
- Most bushes, stumps and logs on the farm are now real objects you can break, not decoration.
- Trees, saplings, bushes, twigs and pebbles slowly grow back overnight outside your field (4% a night; the forest is faster).
- Old saves get the new objects added on load, but never inside your field.

**Delete a saved game**
- Every saved slot has a red **Delete farm** button under its card, on both the Load and the New Game screens.
- Click it once and it asks "Sure? Click again". Click again and the farm is deleted.
- If you delete your last save, Continue disappears from the title screen.

## v0.8: a fuller world
Every zone now has many more props.

**Things you can collect**
- More trees, rocks and copper rocks on the farm, in the village, at the wat and on the lake shore.
- **Rumduol flower bushes**, which you pick by hand: walk up and press E or SPACE. They give *Rumduol Flowers* (Cambodia's national flower), which sell for 350 riel.
- **Straw mushrooms** in the forest. Eat one for +15 energy, or sell it for 400 riel.
- **Gold-speckled rocks** in the eastern forest. They take a pickaxe and 6 hits, and drop *Gold Nuggets (Meas)* worth 4,000 riel each.

The selection arrow labels forage, e.g. "E  Pick Rumduol Flower".

**Regrowth**: flowers and mushrooms grow back overnight in every zone except your farm field, and the forest still regrows trees and rocks.

**Decorations** (baked into the map, not interactive):
- flower patches, tall grass, pebbles and ferns;
- round bushes (some with berries), tree stumps and fallen logs, which you can't walk through;
- lily pads and pink lotus on the ponds and the Tonle Sap, plus reeds.

Paths, exits, shop counters, NPCs and the farm field are always kept clear. To change the mix, edit `enrich()` in `tools/build_world.py`.

Older saves get the new flowers, mushrooms and gold rocks added when they load.

## v0.7: cosy farm-game art pass + fixes
All graphics were redrawn in a warmer, richer, hand-made farm-game style. **Every game system is unchanged**, and tile and sprite sizes are the same.
- **Terrain**:
  - softer grass with leafy tufts and flowers, with a duller field patch and a darker forest floor;
  - dirt paths and stone courtyards with **wavy overhanging grass edges** and a shadow under the lip;
  - deeper water with glints, an earth bank and a foam line;
  - plank docks with nails.
- **Trees and objects**: round, clumpy mango and bodhi trees with bark and roots, shaded rocks and copper rocks, clay, leafy weeds, and tilled soil with furrows (darker when watered).
- **Houses**: shingled roofs with a sunlit ridge.
- **Coloured outlines**: every sprite (people, animals, icons, buildings) now has outlines in a dark shade of its own colour instead of flat brown, plus a warm colour grade.
- **Menus**: the wooden frames have an orange-wood border with a parchment inside, the inventory slots are inset, and the selected slot is red.
- **Evening light**: a golden-hour glow from 5 PM fades into blue night.

The art pass lives at the end of `tools/art.py` ("v0.7"). `stylize()` is the outline and colour-grade filter, and `tile()`, `crown()` and `ui_panel()` hold the new looks. Re-run `tools/build_world.py` after editing.

Fixes:
- The Defold build error *"Dependency cycle detected: inventory.lua -> quests.lua"*. Crafting now notifies quests through a hook (`inventory.on_craft`).
- A crash when a pet with 5+ hearts brought a morning gift.
- Empty hotbar and bag slots showed a leftover hoe icon. They're blank now (v0.7.1).

## v0.6: selection arrow, animals and pets
### Selection arrow
A gold **arrow** bobs over whatever **E** will use, with a label such as **"E  Talk to Ta Vuthy"** or **"E  Pet the dog"**. It works for:
- NPCs
- animals
- shops, beds and stations

You no longer have to stand on the exact tile: anything just in front of you counts.

### Animals around the map
Animals wander every zone:

| Zone | Animals |
|---|---|
| Farm | chickens, a water buffalo (Krabei), ducks on the pond, sparrows |
| Village | a village dog, a ginger cat, chickens, sparrows |
| Wat | a temple dog, a grey cat, sparrows |
| Tonle Sap | ducks on the lake, sparrows |
| Forest | a wild rabbit, sparrows |

- Walk up to an animal and press **E** to **pet** it. A heart pops up and it reacts.
- The first pat for each animal each day gives **+3 energy**.
- **Sparrows** are shy and fly away when you get close.

### Lina's Pet Corner (Village)
A new stall with a blue awning stands north of the village crossroads. It's run by **Lina**, the pet keeper, who has a portrait and dialogue like the other NPCs. Press E on the stall, or pick "Show me the pets." when you talk to her.

- **Adopt tab**: puppies (brown, black or cream), kittens (ginger, grey or black) and bunnies (white or brown), for 12,000 to 22,000 riel. Press keys 1-8, or click a row.
- **My pets tab**: you can keep up to 6 pets.
  - Choose which one **walks with you**, with keys 1-6 or the button. It follows your footsteps into every zone and sits down when you stand still.
  - The others wait for you on the farm.
- **Love**: pet each of your animals once a day to raise its love (10 hearts max).
  - At **5 hearts** a pet sometimes brings a **morning gift**: dogs dig up wood, stone, clay or copper, cats bring fish, and bunnies find fiber and seeds.

New side quest: **A Scratch Behind the Ears** (Lina). Pet 5 animals for 8,000 riel. It unlocks after you meet the village.

Pets are saved. Older saves load with no pets.

To add an animal or change prices, names or gifts, edit `main/animals.lua`. The art is `animal()` in `tools/art.py`, and the stall is `pet_shop()`.

## v0.5: story, quests, dialogue and NPC portraits
**A new game starts with an empty bag** (and 5,000 riel). You arrive from Phnom Penh, and Grandpa (**Ta Vuthy**) greets you with a cutscene and hands you his old **axe**. Every other tool comes from the story.

### NPCs
Each NPC has a world sprite, a portrait (neutral and happy) and a name plate. Press **E** to talk while facing them.

| NPC | Where | Role |
|---|---|---|
| Ta Vuthy (Grandpa) | farm, beside the house | the main story |
| Yeay Sok | village, next to her market stall | market; her chat can open the shop |
| Venerable Chan | wat, in front of the vihara | blessings |
| Pou Rith | Tonle Sap shore | fishing lessons |

A **gold !** above an NPC means they have a new quest. A **blue ?** means you can hand a quest in.

### Main story: Chapter 1, "Coming Home"
| # | Quest | Goal | Reward |
|---|---|---|---|
| 1 | Welcome Home | meet Grandpa | Axe |
| 2 | Firewood for Grandpa | bring 10 wood | Hoe, Watering Can, 10 chili seeds |
| 3 | Grandpa's Chili Patch | plant 5 seeds | Pickaxe, Kombet Knife, 2 Ak Ambok |
| 4 | Meet the Village | talk to Yeay Sok | 5 lemongrass seeds |
| 5 | First Harvest | harvest 5 crops | 5,000 riel + Krama |
| 6 | Blessing at the Wat | talk to Venerable Chan | +10 max energy |
| 7 | The Fisherman | talk to Pou Rith | Bamboo Fishing Rod |
| 8 | Lessons of the Lake | catch 3 fish | 2 Fish Traps + 10 bamboo |
| 9 | Grandpa's Gift | return to Grandpa | Workbench + 10,000 riel |
| 10 | The Pride of Srok Srae | save 100,000 riel | +20 max energy + Krama (chapter ending) |

Side quests:
- **Noodle Cart Chilies** (Yeay Sok)
- **Offering of Palm Sugar** (Venerable Chan)
- **The Snakehead Challenge** (Pou Rith), which rewards the Copper-Ringed Rod
- **Grandma's Amok** (Grandpa)

When an NPC offers one, you can accept it or decline it for later.

### Dialogue box
- Text types out letter by letter. SPACE, E, ENTER or click shows the full line, then goes to the next page.
- Choices: pick with UP/DOWN or the mouse.
- The player's own lines use your character's look (from the creator) as the portrait.
- Time stops while you talk.

### Quest tracker and log
- The **tracker** (top-left) shows your current story quest and its next goal.
- **Q** opens the **quest log**: every active quest with the portrait of the person to report to and your progress.

### Writing your own content
All dialogue and quests are plain data in **`main/story.lua`**:
- A page is `{ who, mood, text }`, and `{name}` becomes the player's name.
- Goal types: `have`, `money`, `talk`, `plant`, `harvest`, `catch`, `craft`.
- `next` chains quests; `requires` unlocks side quests.

The engine is `main/quests.lua`. NPC spots are in `tools/build_world.py` (`z.npcs[(x, y)] = "id"`); their art is `npc_sprite()` and `portrait()` in `tools/art.py`.

Saves from v0.4 and earlier load with Chapter 1 marked complete, because you already have the tools.

## v0.4: tool crafting, market selling, fishing at the Tonle Sap
### Crafting tools
The crafting menu (C, or E on a workbench or kiln) has three tabs: **Tools**, **Farm** and **Goods**. Switch tabs with LEFT/RIGHT or by clicking. Recipes that need a station are still listed, greyed out with "bench" or "kiln", so you can see what to build next.

| Tool | Recipe | Where | What it does |
|---|---|---|---|
| Bamboo Fishing Rod | 3 bamboo, 5 fiber | by hand | Fish at the Tonle Sap |
| Copper-Ringed Rod | 5 bamboo, 2 copper bars, 5 fiber | workbench | Bigger catch bar, faster bites, 2x rare-fish odds |
| Copper Axe / Copper Pickaxe | 5 wood, 3 copper bars | workbench | Double power: a tree falls in 2 swings |
| Sickle (Kandiev) | 3 wood, 1 copper bar | workbench | Harvests ripe crops and cuts weeds in a 3x3 square |
| Copper Hoe / Copper Can | 3 bars + 5 wood / 4 bars + 2 clay | workbench | 3-tile digging / 40 water |
| **Clay Kiln (Lo)** | 20 stone, 10 clay | workbench | New station: smelts copper and cooks fish |

At the kiln you can make:
- **Copper Bar**: 3 copper ore + 2 wood. Copper rocks now drop *ore*, which you smelt here.
- **Grilled Fish (Trey Ang)**: any fish + 1 wood. +50 energy.
- **Fish Amok (Amok Trey)**: any fish + 2 lemongrass. +90 energy, sells for 9,000 riel.

### Selling at the market (Village)
Yeay Sok's stall now has **Buy** and **Sell** tabs.
- **Sell** lists everything in your bag she buys. Use **Sell 1** or **Sell all**, or **Sell all crops & fish**. You're paid on the spot (the shipping basket pays the next morning).
- Every morning she wants one crop or fish and pays **+50%** for it. It's shown in the shop and in the morning message.

### Fishing at the Tonle Sap
1. Equip a rod, stand on the shore facing the lake, and press SPACE to cast. The line lands up to 3 tiles out. Each cast costs 2 energy.
2. Wait for the **"!"**, then press SPACE quickly. If you're too slow, the fish steals the bait. Walking away or pressing SPACE early reels in.
3. **Reeling**: hold SPACE (or the mouse button) to raise the green bar, and let go to sink it. Keep the fish inside the bar to fill the meter on the right. Time stops while you reel, and ESC lets the line go.

| Fish | Difficulty | Season | Sells |
|---|---|---|---|
| Trey Riel | easy | all | 600 |
| River Prawn (Bangkear) | easy | mostly Rainy | 1,800 |
| Catfish (Trey Andaeng) | medium | Rainy, Cool | 2,200 |
| Snakehead (Trey Ros) | medium | all | 3,200 |
| Giant Barb (Trey Kol Raing) | hard, rare | all | 9,000 |
| Mekong Giant Catfish (Trey Reach) | legendary | Rainy, Cool; more likely during Bon Om Touk | 30,000 |

Every catch has a size in cm. Your biggest of each fish is saved (`fish_log`). Fish balance lives in `main/fishing.lua`.

v0.3 saves load fine in v0.4.

## v0.3: main menu, saves, character creator
- **Title screen**: the farm pans slowly behind the logo. The buttons are **Continue** (your last farm, shown only when one exists), **New Game**, **Load Game** and **Quit**. Use the mouse, or arrow keys + ENTER.
- **3 save slots**: each card shows your farmer, name, date, money and days played.
  - New Game asks which slot to use. Overwriting a farm needs a second click.
  - Load Game has a **Delete** button under each card, which also needs a second click.
- **Character creator**:
  - **Name**: up to 12 letters. Type it, then press ENTER.
  - **Skin**: 5 tones.
  - **Hair**: Short, Spiky, Long, Bun, Ponytail or Bald, in 6 colours.
  - **Shirt**: T-shirt, Collar shirt, Striped or Long sleeve, in 10 colours.
  - **Pants**: Long pants, Shorts or Sampot, in 10 colours.
  - **Hat**: None, Straw hat, Krama wrap or Flower.

  The preview turns on its own; use < > to turn it yourself and **Walk/Stand** to test the animation. **Random** keeps your name.
- **Pause menu (ESC or P)**: Resume, **Save Game**, Quit to Title (asks first) and Quit Game. Time stops while it's open.
- **Saving**:
  - The game saves every night when you sleep or pass out.
  - **Save Game** also stores the time of day, the zone and your exact position.
  - Files are `slot1`..`slot3` plus `meta` (the last slot played) in Defold's save folder. v0.2 saves are not loaded.
- **Layered player**: 7 sprites (shadow, skin, pants, shirt, face, hair, hat). The art is grey and gets tinted at runtime, so you can add colours in `main/character.lua` without touching the art.

## Controls
| Key | Action |
|---|---|
| WASD / arrows | Walk |
| SPACE / left click | Use the selected hotbar item (tool, seed, food, placeable). Harvests ripe crops with anything selected |
| E / right click | Talk to NPCs, pet animals; interact: sleep, ship, shop, wat, dock, spirit house, workbench, kiln |
| 1–0, mouse wheel | Select hotbar slot |
| I or TAB | Bag (click a slot, then another, to swap) |
| Q | Quest log |
| C | Crafting (by hand). E on a placed workbench or kiln gives the advanced recipes. LEFT/RIGHT switch tabs |
| M | Full map |
| F | Eat or drink (what you're holding, or whatever helps most) |
| SHIFT (hold) | Run |
| ESC / P | Close the open menu, or open the pause menu |

## World: 8 zones (v0.10 added Phsar, Kep and Angkor, see above)
| Zone | What's there | Exits |
|---|---|---|
| **Srae (Farm)** | stilt house (sleep), shipping basket, Neak Ta spirit house, field full of weeds/rocks, pond | east → Village, south → Forest |
| **Phum (Village)** | Yeay Sok's market (seeds, Ak Ambok, krama), well, noodle cart | west → Farm, north → River, east → Wat |
| **Wat (Pagoda)** | the vihara (festival merit), two stupas, bodhi tree, lotus pond | west → Village |
| **Tonle Sap (Great Lake)** | fishing from the shore, dock (Bon Om Touk boat race), long boats, clay on the sand | south → Village |
| **Prey (Forest)** | trees, bamboo, rocks, copper rocks, clay, weeds. These grow back over time | north → Farm |

## Systems
- **Hotbar + bag**: 30 slots, and the first 10 are the hotbar. Every tool, seed, crop, material, food and placeable is an item (`main/items.lua`).
- **Objects**: trees, bamboo and rocks drop materials. Tap **sugar palms** with the Kombet knife and collect palm juice each morning.
- **Crafting** (`main/recipes.lua`)
  - By hand: Workbench, Fence, Palm Sugar, Ak Ambok.
  - At the workbench: Scarecrow (stops crows), Bamboo Sprinkler (waters the 4 tiles around it), Water Jar (refills your can), Fish Trap (place on water), Copper Hoe (digs 3 tiles), Copper Can (holds 40 water).
- **Shipping**: press E at the basket. If the selected item can be sold, that stack is shipped. Otherwise all crops are shipped. You get paid the next morning.
- **Seasons and festivals**: there are three Khmer seasons of 28 days, with Choul Chnam Thmey, Visak Bochea, the Royal Ploughing Ceremony, Pchum Ben, Bon Kathen and Bon Om Touk (`main/data.lua`).
- **Full map (M)**: shows where you are, the next festival, and zone details on hover. Zones you haven't visited stay covered.

## Editing the world in Defold
Each zone is `main/zones/<zone>.go` with two tilemaps:
- `<zone>_ground.tilemap` has these layers:
  - **ground**: the art.
  - **collision** (red X): you can't walk there.
  - **water** (blue W): water. It blocks walking and refills the can.
  - **farm** (yellow F): the hoe works here.
  - **objects** (pink): starting trees, rocks and so on, one marker tile per type.

  The helper layers are hidden when the game runs.
- `<zone>_overhead.tilemap` holds roofs and tree crowns that draw over the player.

Paint them with the Defold tilemap editor using `assets/tiles/terrain.tilesource`. **Exits, spawn points and interaction spots** (bed, shop, wat door…) live in `main/zones.lua`.

`tools/build_world.py` (python3 + Pillow) regenerates all the art, tilemaps, the world map and `zones.lua` from the layouts written in code. **Running it overwrites your painted tilemaps**, so once you start painting in the editor, edit the tilemaps directly instead.

### Adding character styles
1. Draw the new style in `tools/art.py` → `player_layer()` (and `_hair()`), and raise its count in `LAYER_STYLES`.
2. Add its name to the matching list in `main/character.lua`.
3. Re-run `tools/build_world.py`. This also rebuilds the tilemaps, so commit any painted maps first.

Colours are just entries in `character.lua` and need no art.

## Files
```
main/game.script      player, zones, farming, objects, items, time, festivals, new/load/save flow
main/hud.gui_script   title, save slots, character creator, pause, clock, money, energy, hotbar, toasts, bag, crafting, shop, full map
main/character.lua    creator options (skins, hair, clothes, hats, colours) and look -> sprite layers
main/state.lua        game state + 3 save slots
main/story.lua        NPCs, quests and all dialogue text
main/quests.lua       quest + conversation engine
main/animals.lua      wild animals, pet shop, pet love and gifts
main/objects.lua      world objects: trees, rocks, ores, forage, placeables
main/fishing.lua      fish list, bite odds and the reeling mini-game (pure Lua)
main/shop.lua         market buy/sell + daily demand
main/items.lua  recipes.lua  objects.lua  inventory.lua  shop.lua  data.lua  zones.lua
main/zones/           5 zone game objects + tilemaps
assets/images/        sprites (game.atlas)   assets/ui/  icons, UI, worldmap (ui.atlas, worldmap.atlas)
tools/                art.py (pixel art), build_world.py (world + Defold files)
```
