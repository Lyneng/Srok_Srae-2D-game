-- Story content: NPCs, quests and their dialogue. Edit text here; the engine is main/quests.lua.
--
-- A dialogue page is { who, mood, text }:
--   who  = an NPC id or "player"     mood = "neutral" | "happy" (portrait)     {name} = the player's name
--
-- Quest fields:
--   title, desc        shown in the quest log (Q) and the tracker
--   giver              NPC who offers it / talks about it while it's active
--   turnin             NPC you report to
--   main = true        part of the story chain (the next one starts automatically)
--   requires           quest id that must be done first (side quests)
--   goals              list of { type, n, item, npc, text }
--                        have    = have n of item in the bag (taken when you turn in, if consume = true)
--                        money   = have n riel
--                        talk    = talk to npc
--                        plant / harvest / catch / craft = do it n times (item = only that crop/fish/item)
--   reward             { items = { {id, n} }, money = n, max_energy = n }
--   next               quest that starts when this one is finished
--   start / progress / done   dialogue pages
local M = {}

M.npcs = {
	grandpa  = { name = "Ta Vuthy", title = "Grandpa" },
	yeay_sok = { name = "Yeay Sok", title = "Market seller" },
	monk     = { name = "Venerable Chan", title = "Monk of the wat" },
	pou_rith = { name = "Pou Rith", title = "Fisherman" },
	lina     = { name = "Lina", title = "Pet keeper" },
	-- v0.10
	chief    = { name = "Mekhum Sarin", title = "Village Chief" },
	achar    = { name = "Achar Sok", title = "Lay leader of the wat" },
	srey     = { name = "Bong Srey", title = "Food shop cook" },
	vuth     = { name = "Bong Vuth", title = "Cafe owner" },
	chantrea = { name = "Chantrea", title = "Tailor" },
	meas     = { name = "Ta Meas", title = "Goldsmith" },
	sreypov  = { name = "Sreypov", title = "Accessories" },
	chea     = { name = "Pou Chea", title = "Livestock trader" },
	nimol    = { name = "Ming Nimol", title = "Crab seller" },
}

local function p(who, mood, text) return { who, mood, text } end

M.order = { "intro", "wood", "plant", "village", "harvest", "wat", "fisher", "catch", "home", "proud",
	"side_chili", "side_sugar", "side_snakehead", "side_amok", "side_pets",
	"chief_paths", "chief_rice", "chief_eggs", "chief_fruit", "chief_pepper", "chief_ruins",
	"achar_merit", "achar_new_year", "achar_visak", "achar_plough", "achar_pchum_ben", "achar_kathen", "achar_water" }

M.quests = {
	-- ============================================================ chapter 1: coming home
	intro = {
		main = true, title = "Welcome Home", giver = "grandpa", turnin = "grandpa",
		desc = "You've come from Phnom Penh to help Grandpa with his farm.",
		goals = {},
		reward = { items = { { "axe", 1 } } },
		next = "wood",
		done = {
			p("grandpa", "happy", "{name}! You made it all the way from Phnom Penh! Look at you, all grown up."),
			p("player", nil, "Chumreap suor, Grandpa! How is your back?"),
			p("grandpa", "neutral", "Ahh, old bones. That's why I asked you to come. The farm has gone wild since your grandmother passed."),
			p("grandpa", "neutral", "Weeds, rocks, fallen palms... and I can't swing an axe like I used to."),
			p("grandpa", "happy", "So here. My old axe. Your great-grandfather forged this blade himself. Treat her well."),
		},
	},
	wood = {
		main = true, title = "Firewood for Grandpa", giver = "grandpa", turnin = "grandpa",
		desc = "Grandpa's kitchen fire has gone cold. Chop trees for wood.",
		goals = { { type = "have", item = "wood", n = 10, text = "Bring 10 Wood" } }, consume = true,
		reward = { items = { { "hoe", 1 }, { "watering_can", 1 }, { "seed_chili", 10 } } },
		next = "plant",
		start = {
			p("grandpa", "neutral", "First things first. The kitchen fire is cold and I'm hungry for real rice soup."),
			p("grandpa", "neutral", "Chop some trees and bring me 10 Wood. There are trees around the farm, and plenty more in the forest to the south."),
		},
		progress = {
			p("grandpa", "neutral", "Still need that firewood, {name}. Face a tree and swing the axe with SPACE. 10 pieces should do it."),
		},
		done = {
			p("grandpa", "happy", "Now that's a proper pile! Tonight we eat bobor, just like when you were small."),
			p("grandpa", "neutral", "You've earned these: my hoe, the watering can, and a pouch of chili seeds from last season."),
		},
	},
	plant = {
		main = true, title = "Grandpa's Chili Patch", giver = "grandpa", turnin = "grandpa",
		desc = "Dig the soil in the field east of the house and plant seeds.",
		goals = { { type = "plant", n = 5, text = "Plant 5 seeds" } },
		reward = { items = { { "pickaxe", 1 }, { "knife", 1 }, { "ak_ambok", 2 } } },
		next = "village",
		start = {
			p("grandpa", "neutral", "Now, the field east of the house. Dig the soil with the hoe, plant the seeds, then water them every morning."),
			p("grandpa", "happy", "Plant 5 seeds and come tell me. Remember: a seed without water is just a pebble!"),
		},
		progress = {
			p("grandpa", "neutral", "Hoe the soil inside the field, select the seeds and press SPACE on the dug tile. Five seeds, {name}."),
		},
		done = {
			p("grandpa", "happy", "Look at those neat rows! You have your grandmother's hands."),
			p("grandpa", "neutral", "Take my pickaxe for the rocks, and my kombet knife. With it you can tap the sugar palms for juice, like we used to."),
		},
	},
	village = {
		main = true, title = "Meet the Village", giver = "grandpa", turnin = "yeay_sok",
		desc = "Say hello to Yeay Sok at the village market, east of the farm.",
		goals = { { type = "talk", npc = "yeay_sok", text = "Talk to Yeay Sok in the village" } },
		reward = { items = { { "seed_lemongrass", 5 } } },
		next = "harvest",
		start = {
			p("grandpa", "neutral", "One more thing. Walk east to the village and say hello to Yeay Sok at the market. She's known you since you were this tall!"),
			p("grandpa", "happy", "And tell her old Ta Vuthy still owes her for the coconuts. Heh heh."),
		},
		progress = {
			p("grandpa", "neutral", "Yeay Sok's stall is in the village, just follow the path east."),
		},
		done = {
			p("yeay_sok", "happy", "Ay! Is that little {name}? Ta Vuthy's grandchild? Come here, let me look at you!"),
			p("player", nil, "Chumreap suor, Yeay Sok. Grandpa says hello... and something about coconuts?"),
			p("yeay_sok", "happy", "Ha! That old rascal. Thirty years and he still hasn't paid me back."),
			p("yeay_sok", "neutral", "Here, lemongrass seeds, on the house. Every Khmer kitchen needs sloek krey."),
		},
	},
	harvest = {
		main = true, title = "First Harvest", giver = "yeay_sok", turnin = "yeay_sok",
		desc = "Grow your crops and harvest them. Yeay Sok wants to see the farm's first harvest.",
		goals = { { type = "harvest", n = 5, text = "Harvest 5 crops" } },
		reward = { money = 5000, items = { { "krama", 1 } } },
		next = "wat",
		start = {
			p("yeay_sok", "neutral", "When your crops ripen, harvest them and come show me. I'll tell the whole village the old farm is alive again!"),
		},
		progress = {
			p("yeay_sok", "neutral", "Chilies take 5 days if you water them every day. Patience, child. Harvest 5 crops and come back."),
		},
		done = {
			p("yeay_sok", "happy", "Your first harvest! The farm lives again! Here, 5,000 riel for good luck, and a krama to keep the sun off your head."),
			p("yeay_sok", "neutral", "Now go to the wat, east of the village. The Venerable Chan blesses every new farmer."),
		},
	},
	wat = {
		main = true, title = "Blessing at the Wat", giver = "yeay_sok", turnin = "monk",
		desc = "Visit the Venerable Chan at the wat, east of the village.",
		goals = { { type = "talk", npc = "monk", text = "Talk to the monk at the wat" } },
		reward = { max_energy = 10 },
		next = "fisher",
		progress = {
			p("yeay_sok", "neutral", "The wat is at the east end of the village road. Go, go!"),
		},
		done = {
			p("monk", "neutral", "Welcome, child. I have heard the farm of Ta Vuthy is green again."),
			p("monk", "happy", "May you be strong like the sugar palm, and patient like the rice. Sok sabay."),
			p("monk", "neutral", "Your grandfather once fished with Pou Rith on the Tonle Sap. Visit him, north of the village. The lake teaches what the field cannot."),
		},
	},
	fisher = {
		main = true, title = "The Fisherman", giver = "monk", turnin = "pou_rith",
		desc = "Find Pou Rith on the shore of the Tonle Sap, north of the village.",
		goals = { { type = "talk", npc = "pou_rith", text = "Talk to Pou Rith at the Tonle Sap" } },
		reward = { items = { { "bamboo_rod", 1 } } },
		next = "catch",
		progress = {
			p("monk", "neutral", "Pou Rith lives by the Tonle Sap, north of the village. Go with a calm heart."),
		},
		done = {
			p("pou_rith", "happy", "Eh! A new face on my shore. You're Vuthy's grandkid? He was the worst fisherman I ever met!"),
			p("pou_rith", "neutral", "Take this bamboo rod. Face the water and press SPACE to cast. When you see the '!', strike fast!"),
			p("pou_rith", "neutral", "Then hold SPACE to raise the green bar and keep the fish inside it. Let go to drop it. Easy, eh?"),
		},
	},
	catch = {
		main = true, title = "Lessons of the Lake", giver = "pou_rith", turnin = "pou_rith",
		desc = "Catch fish in the Tonle Sap to prove yourself to Pou Rith.",
		goals = { { type = "catch", n = 3, text = "Catch 3 fish" } },
		reward = { items = { { "fish_trap", 2 }, { "bamboo", 10 } } },
		next = "home",
		start = {
			p("pou_rith", "happy", "Catch me 3 fish and we'll see if you take after your grandpa or not!"),
		},
		progress = {
			p("pou_rith", "neutral", "Patience! And here's a secret: the fish bite faster when it rains."),
		},
		done = {
			p("pou_rith", "happy", "Three fish! Ha! You're nothing like Vuthy. You're GOOD."),
			p("pou_rith", "neutral", "Here, two bamboo fish traps. Set them in water and they catch fish while you sleep."),
			p("pou_rith", "neutral", "Now go home. Your grandpa has been bragging about you to the whole village."),
		},
	},
	home = {
		main = true, title = "Grandpa's Gift", giver = "pou_rith", turnin = "grandpa",
		desc = "Return to Grandpa at the farm.",
		goals = { { type = "talk", npc = "grandpa", text = "Talk to Grandpa at the farm" } },
		reward = { items = { { "workbench", 1 } }, money = 10000 },
		next = "proud",
		progress = {
			p("pou_rith", "neutral", "Go on, your grandpa's waiting for you at the farm."),
		},
		done = {
			p("grandpa", "happy", "Pou Rith told me everything! Three fish on your first try!"),
			p("grandpa", "neutral", "You know, {name}... when you arrived, I thought I would have to sell this land."),
			p("grandpa", "happy", "But you've made it a home again. Here: my old workbench, and some savings I hid under the house."),
			p("player", nil, "Thank you, Grandpa. I'll make you proud."),
		},
	},
	proud = {
		main = true, title = "The Pride of Srok Srae", giver = "grandpa", turnin = "grandpa",
		desc = "Grandpa's last wish: make the farm the pride of Srok Srae.",
		goals = { { type = "money", n = 100000, text = "Save 100,000 riel" } },
		reward = { max_energy = 20, items = { { "krama", 1 } } },
		start = {
			p("grandpa", "neutral", "One last wish from an old man. Make this farm the pride of Srok Srae."),
			p("grandpa", "happy", "Save up 100,000 riel and come show me. Then I'll know the farm is in good hands."),
		},
		progress = {
			p("grandpa", "neutral", "100,000 riel, {name}. Sell at Yeay Sok's for cash, ship from the basket, catch big fish... you'll find a way."),
		},
		done = {
			p("grandpa", "happy", "One hundred thousand riel! Your grandmother would be dancing the Robam Kngaok!"),
			p("grandpa", "neutral", "I have nothing left to teach you. Srok Srae has a true farmer again."),
			p("grandpa", "happy", "Now sit with me a while, and tell me about the city..."),
		},
	},

	-- ============================================================ side quests
	side_chili = {
		title = "Noodle Cart Chilies", giver = "yeay_sok", turnin = "yeay_sok", requires = "harvest",
		desc = "The noodle cart has run out of chilies.",
		goals = { { type = "have", item = "chili", n = 10, text = "Bring 10 Chili" } }, consume = true,
		reward = { money = 15000 },
		start = {
			p("yeay_sok", "neutral", "Aiyo, the noodle cart ran out of chilies again! Can you bring me 10 Chili? I'll pay 15,000 riel."),
		},
		progress = { p("yeay_sok", "neutral", "10 Chili for the noodle cart, dear. Chilies grow in the Hot Season.") },
		done = { p("yeay_sok", "happy", "Spicy and fresh! Here's your 15,000 riel. The noodle man will be so happy.") },
	},
	side_sugar = {
		title = "Offering of Palm Sugar", giver = "monk", turnin = "monk", requires = "wat",
		desc = "The monks need palm sugar for the morning offering.",
		goals = { { type = "have", item = "palm_sugar", n = 3, text = "Bring 3 Palm Sugar" } }, consume = true,
		reward = { max_energy = 10 },
		start = {
			p("monk", "neutral", "The villagers bring rice each morning, but our palm sugar is gone. Could you offer 3 Palm Sugar?"),
			p("monk", "neutral", "Tap a sugar palm with your knife, then cook 3 palm juice into sugar. Merit flows both ways."),
		},
		progress = { p("monk", "neutral", "3 Palm Sugar, when you are ready. There is no hurry in merit.") },
		done = { p("monk", "happy", "Thank you, child. May this merit give you strength. You feel lighter already, I think.") },
	},
	side_snakehead = {
		title = "The Snakehead Challenge", giver = "pou_rith", turnin = "pou_rith", requires = "catch",
		desc = "Pou Rith bets you can't catch a snakehead.",
		goals = { { type = "catch", item = "snakehead", n = 1, text = "Catch a Snakehead" } },
		reward = { items = { { "copper_rod", 1 } } },
		start = {
			p("pou_rith", "happy", "Think you're a real fisher now? Catch me a Snakehead, a Trey Ros, and I'll give you my copper-ringed rod!"),
		},
		progress = { p("pou_rith", "neutral", "Snakeheads fight hard. Keep the bar right on top of them!") },
		done = { p("pou_rith", "happy", "A Trey Ros! A deal's a deal. This rod has caught giants. Treat it well!") },
	},
	side_amok = {
		title = "Grandma's Amok", giver = "grandpa", turnin = "grandpa", requires = "home",
		desc = "Grandpa misses Grandma's fish amok.",
		goals = { { type = "have", item = "fish_amok", n = 1, text = "Bring 1 Fish Amok" } }, consume = true,
		reward = { money = 20000 },
		start = {
			p("grandpa", "neutral", "Your grandmother made the best fish amok in the province. I haven't tasted it in years..."),
			p("grandpa", "happy", "If you build a clay kiln, cook fish with 2 lemongrass. Bring me one Fish Amok?"),
		},
		progress = { p("grandpa", "neutral", "Fish and 2 lemongrass, steamed in the kiln. That's all it takes.") },
		done = {
			p("grandpa", "happy", "...It tastes just like hers. Thank you, {name}."),
			p("grandpa", "neutral", "Take this. 20,000 riel. Don't argue with your elders!"),
		},
	},
	side_pets = {
		title = "A Scratch Behind the Ears", giver = "lina", turnin = "lina", requires = "village",
		desc = "Lina thinks every animal in Srok Srae deserves some love.",
		goals = { { type = "pet", n = 5, text = "Pet 5 animals (walk up and press E)" } },
		reward = { money = 8000 },
		start = {
			p("lina", "happy", "Oh! You must be Ta Vuthy's grandchild. I'm Lina, I look after the animals of Srok Srae."),
			p("lina", "neutral", "Dogs, cats, chickens, even the big water buffalo... they all get lonely. Could you pet five of them for me?"),
			p("lina", "neutral", "Just walk up to one and press E. Watch out for the sparrows, though. They're shy!"),
		},
		progress = { p("lina", "neutral", "Look for the arrow above an animal's head, then press E to pet it. Five animals, please!") },
		done = {
			p("lina", "happy", "They all look so happy! I can tell you're good with animals."),
			p("lina", "neutral", "Here's 8,000 riel. And if you ever want a friend of your own, my puppies and kittens are looking for homes!"),
		},
	},

	-- ============================================================ v0.10: the Village Chief (gold rewards)
	chief_paths = {
		title = "Mending the Village Paths", giver = "chief", turnin = "chief", requires = "village",
		desc = "The rains washed out the village paths. Mekhum Sarin needs wood and stone.",
		goals = { { type = "have", item = "wood", n = 20, text = "Bring 20 Wood" }, { type = "have", item = "stone", n = 15, text = "Bring 15 Stone" } },
		consume = true, reward = { gold = 1, money = 5000 },
		start = {
			p("chief", "neutral", "Ah, Ta Vuthy's grandchild! I am Sarin, the mekhum, the chief of Srok Srae. Welcome home."),
			p("chief", "neutral", "The monsoon washed out half our paths. Could you bring me 20 Wood and 15 Stone? The village will pay you in gold."),
		},
		progress = { p("chief", "neutral", "20 Wood and 15 Stone for the paths. The forest south of your farm has plenty of both.") },
		done = {
			p("chief", "happy", "Excellent! The children can walk to school without wading through mud."),
			p("chief", "neutral", "Here is 1 G of gold and 5,000 riel. Gold keeps its value, keep it safe. The goldsmith in Phsar can trade it."),
		},
	},
	chief_rice = {
		title = "Rice for the Village Store", giver = "chief", turnin = "chief", requires = "chief_paths",
		desc = "The village rice store is low before the cool season.",
		goals = { { type = "have", item = "rice", n = 10, text = "Bring 10 Rice" } }, consume = true,
		reward = { gold = 2 },
		start = { p("chief", "neutral", "Our village rice store runs low every year before the harvest. Could you spare 10 Rice? 2 G of gold for it.") },
		progress = { p("chief", "neutral", "10 Rice for the store, {name}. Rice grows in the Rainy Season.") },
		done = { p("chief", "happy", "The store is full again! No family in Srok Srae will go hungry. 2 G of gold, as promised.") },
	},
	chief_eggs = {
		title = "Eggs for the School", giver = "chief", turnin = "chief", requires = "chief_rice",
		desc = "The school children need a good breakfast.",
		goals = { { type = "have", item = "egg", n = 6, text = "Bring 6 Chicken Eggs" } }, consume = true,
		reward = { gold = 1, money = 8000 },
		start = {
			p("chief", "neutral", "The schoolteacher tells me the little ones come to class hungry. Do you keep chickens?"),
			p("chief", "neutral", "Pou Chea in Phsar sells hens. Bring me 6 Chicken Eggs for their breakfast."),
		},
		progress = { p("chief", "neutral", "6 eggs for the school. Feed your hens every day and they lay every morning.") },
		done = { p("chief", "happy", "The children will be so happy! Here, 1 G of gold and 8,000 riel.") },
	},
	chief_fruit = {
		title = "Fruit for the Pagoda Fair", giver = "chief", turnin = "chief", requires = "chief_eggs",
		desc = "The village fair needs fresh fruit.",
		goals = { { type = "have", item = "mango", n = 5, text = "Bring 5 Mangoes" } }, consume = true,
		reward = { gold = 2 },
		start = { p("chief", "neutral", "We're holding a fair for the wat. Mangoes from a farm in the village would be perfect. Plant a tree, and bring me 5!") },
		progress = { p("chief", "neutral", "Yeay Sok sells fruit saplings. A mango tree fruits every few days once it's grown.") },
		done = { p("chief", "happy", "Sweet as honey! 2 G of gold for you.") },
	},
	chief_pepper = {
		title = "Pepper for the Governor", giver = "chief", turnin = "chief", requires = "chief_fruit",
		desc = "The provincial governor is visiting. Impress him with Kampot pepper.",
		goals = { { type = "have", item = "kampot_pepper", n = 5, text = "Bring 5 Kampot Pepper" } }, consume = true,
		reward = { gold = 3 },
		start = { p("chief", "neutral", "The governor visits next month! Nothing says Cambodia like Kampot pepper. Grow 5 for me, would you?") },
		progress = { p("chief", "neutral", "Kampot Pepper grows in the Rainy Season, slowly, but it keeps fruiting.") },
		done = { p("chief", "happy", "The governor will be impressed! 3 G of gold. You've done so much for Srok Srae.") },
	},
	chief_ruins = {
		title = "Treasure of the Ruins", giver = "chief", turnin = "chief", requires = "chief_pepper",
		desc = "Gold nuggets lie in the rocks around Angkor Wat.",
		goals = { { type = "have", item = "gold", n = 5, text = "Bring 5 Gold Nuggets" } }, consume = true,
		reward = { gold = 3, max_energy = 20 },
		start = {
			p("chief", "neutral", "Past the forest stands Angkor Wat, the great temple. The rocks around it sparkle with gold."),
			p("chief", "neutral", "Bring 5 Gold Nuggets for the village temple fund. I'll reward you well."),
		},
		progress = { p("chief", "neutral", "Angkor Wat is east of the forest. Break the speckled rocks with your pickaxe.") },
		done = { p("chief", "happy", "Our ancestors' gold! Take 3 G for yourself. And the village thanks you from the heart.") },
	},

	-- ============================================================ v0.10: Achar Sok (festival quests, once a year)
	achar_merit = {
		title = "Firewood for the Wat Kitchen", giver = "achar", turnin = "achar", requires = "village",
		desc = "The wat kitchen cooks for the monks every morning.",
		goals = { { type = "have", item = "wood", n = 15, text = "Bring 15 Wood" } }, consume = true,
		reward = { money = 6000, gold = 1 },
		start = {
			p("achar", "neutral", "Sok sabay, child. I am Achar Sok. I look after the wat's ceremonies and festivals."),
			p("achar", "neutral", "The kitchen fire cooks for the monks before dawn. Could you bring 15 Wood? Merit and a small gift in return."),
		},
		progress = { p("achar", "neutral", "15 Wood for the wat kitchen, when you can.") },
		done = {
			p("achar", "happy", "Sadhu, sadhu! Thank you. Here is a small gift from the wat."),
			p("achar", "neutral", "Come and see me during every festival. There is always something to prepare!"),
		},
	},
	achar_new_year = {
		festival = "new_year", title = "Flowers for Choul Chnam Thmey", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "Achar Sok is decorating the sand stupas for Khmer New Year.",
		goals = { { type = "have", item = "rumduol", n = 4, text = "Bring 4 Rumduol Flowers" } }, consume = true,
		reward = { gold = 1, money = 10000 },
		start = { p("achar", "happy", "Soursdey Chnam Thmey! The sand stupas need flowers. Bring me 4 Rumduol flowers from the meadows?") },
		progress = { p("achar", "neutral", "Rumduol flowers grow wild near the farm and the forest. 4, please.") },
		done = { p("achar", "happy", "Beautiful! The stupas will bring the whole village luck this year. 1 G of gold for you.") },
	},
	achar_visak = {
		festival = "visak_bochea", title = "Visak Bochea Offering", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "Sweets for the monks on Buddha's Day.",
		goals = { { type = "have", item = "palm_sugar", n = 3, text = "Bring 3 Palm Sugar" } }, consume = true,
		reward = { gold = 1, max_energy = 10 },
		start = { p("achar", "neutral", "Tonight the monks lead the candle procession. Could you offer 3 Palm Sugar for their sweets?") },
		progress = { p("achar", "neutral", "3 Palm Sugar, child. Tap a sugar palm and cook the juice.") },
		done = { p("achar", "happy", "May the light of Visak Bochea guide you. Sadhu!") },
	},
	achar_plough = {
		festival = "royal_ploughing", title = "Trays for the Royal Oxen", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "The village makes its own offering trays for the Royal Ploughing Ceremony.",
		goals = { { type = "have", item = "peanut", n = 5, text = "Bring 5 Peanuts" } }, consume = true,
		reward = { gold = 2 },
		start = { p("achar", "neutral", "Today the royal oxen choose from seven trays: rice, corn, beans, sesame... Bring me 5 Peanuts for our village tray?") },
		progress = { p("achar", "neutral", "Peanuts grow in the Hot Season. 5 for the tray!") },
		done = { p("achar", "happy", "A fine tray! If the oxen were here, they'd eat every one. 2 G of gold for you.") },
	},
	achar_pchum_ben = {
		festival = "pchum_ben", title = "Bay Ben for the Ancestors", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "Rice balls for the spirits of the ancestors.",
		goals = { { type = "have", item = "rice", n = 5, text = "Bring 5 Rice" } }, consume = true,
		reward = { gold = 2 },
		start = { p("achar", "neutral", "During Pchum Ben the gates of the spirit world open. We throw bay ben, sticky rice balls, for hungry ghosts. Bring 5 Rice?") },
		progress = { p("achar", "neutral", "5 Rice for the bay ben. Your ancestors are waiting.") },
		done = { p("achar", "happy", "Your ancestors will not go hungry this year. 2 G of gold, with the wat's blessing.") },
	},
	achar_kathen = {
		festival = "kathen", title = "Robes for Bon Kathen", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "Cloth for the monks' new robes.",
		goals = { { type = "have", item = "krama", n = 2, text = "Bring 2 Krama" } }, consume = true,
		reward = { gold = 1, money = 15000 },
		start = { p("achar", "neutral", "Bon Kathen! The village parades new robes for the monks. Could you bring 2 Krama to wrap the offerings?") },
		progress = { p("achar", "neutral", "Yeay Sok sells krama in the village. 2, please.") },
		done = { p("achar", "happy", "Wonderful. The procession starts soon, join us! A gift for you, from the wat.") },
	},
	achar_water = {
		festival = "water_festival", title = "A Feast for the Boat Crews", giver = "achar", turnin = "achar", requires = "achar_merit",
		desc = "The long-boat crews are hungry after the race.",
		goals = { { type = "have", item = "grilled_fish", n = 3, text = "Bring 3 Grilled Fish" } }, consume = true,
		reward = { gold = 2, money = 10000 },
		start = { p("achar", "happy", "Bon Om Touk! The boat crews paddle all day. Grill 3 fish for them at a kiln?") },
		progress = { p("achar", "neutral", "3 Grilled Fish for the crews. Cook fish in a clay kiln.") },
		done = { p("achar", "happy", "The crews cheer your name! Enjoy the moon salute tonight. 2 G of gold and 10,000 riel.") },
	},
}

-- Things NPCs say when there's no quest business. One is picked at random.
M.idle = {
	grandpa = {
		{ p("grandpa", "neutral", "When I was young, the rains came like clockwork. Now? Ha! The rains come when they feel like it.") },
		{ p("grandpa", "happy", "Have you eaten rice yet? That's how we say hello in Cambodia, you know.") },
		{ p("grandpa", "neutral", "Light incense at the spirit house now and then. Neak Ta looks after the farm.") },
		{ p("grandpa", "happy", "A farm needs a dog, you know. Lina in the village has puppies looking for a home.") },
		{ p("grandpa", "neutral", "Water your crops every day, or they won't grow. Rain does the job for you, though.") },
	},
	yeay_sok = {
		{ p("yeay_sok", "happy", "Business is good when the farmers are happy! What can I do for you, {name}?") },
		{ p("yeay_sok", "neutral", "I pay extra for one item every day. Check the Sell tab, it changes each morning.") },
	},
	monk = {
		{ p("monk", "neutral", "The river does not hurry, yet it reaches the sea.") },
		{ p("monk", "happy", "Come to the wat during festivals. The whole village gathers here.") },
	},
	pou_rith = {
		{ p("pou_rith", "neutral", "The Tonle Sap is a strange lake. In the rainy season it swells, and the river runs backwards!") },
		{ p("pou_rith", "happy", "They say a Mekong Giant Catfish was seen during Bon Om Touk. Bigger than a boat! ...Maybe a small boat.") },
		{ p("pou_rith", "neutral", "A copper-ringed rod gives you a wider bar. Makes the big ones easier.") },
	},
}

M.idle.lina = {
	{ p("lina", "happy", "Every animal has its own personality. My cat Num Pang thinks she owns the market!") },
	{ p("lina", "neutral", "Pet your animal friends every day. The more they love you, the more they'll bring you little gifts.") },
	{ p("lina", "happy", "Hello, {name}! Have you come to meet the puppies?") },
}

M.idle.chief = {
	{ p("chief", "neutral", "Srok Srae has grown! New houses, a cafe, even a clothes shop in Phsar. Your grandfather wouldn't believe it.") },
	{ p("chief", "happy", "If you need gold, the goldsmith in Phsar trades. Gold never goes bad, they say.") },
	{ p("chief", "neutral", "Kep beach is east of the river. Try the crab with Kampot pepper!") },
}
M.idle.achar = {
	{ p("achar", "neutral", "Every festival I have something to prepare. Come and see me on festival days, child.") },
	{ p("achar", "happy", "Merit is like rice: plant it, tend it, and it feeds you later.") },
	{ p("achar", "neutral", "Angkor Wat, beyond the forest, was built by our ancestors a thousand years ago. Treat them with respect.") },
}
M.idle.srey = { { p("srey", "happy", "Hungry, {name}? Nothing fills you up like bai sach chrouk!") } }
M.idle.vuth = { { p("vuth", "happy", "A cold iced coffee on a hot day. Nothing better, bong!") } }
M.idle.chantrea = { { p("chantrea", "happy", "Silk from Takeo, cotton from Kandal. What would you like to wear?") } }
M.idle.sreypov = {
	{ p("sreypov", "happy", "Sok sabay! Sunglasses, jasmine garlands, a gold chain... Everything a farmer needs to look nice at the market.") },
	{ p("sreypov", "neutral", "I thread the jasmine garlands myself every morning. People give them as offerings at the wat, too.") },
}
M.idle.meas = { { p("meas", "neutral", "We count gold in G, one G for every chi you'd weigh on my scale. Buy or sell, I give fair prices.") } }
M.idle.chea = { { p("chea", "happy", "Healthy animals! Feed them every day and they'll pay you back, eggs and milk every morning.") } }
M.idle.nimol = { { p("nimol", "happy", "Kep crab, caught this morning! Fry it with green pepper, delicious.") } }

-- Yeay Sok's and Lina's idle chat ends with a choice to open their shops.
M.idle_choices = {
	lina = {
		{ text = "Show me the pets.", menu = "petshop" },
		{ text = "Just visiting!", pages = { p("lina", "happy", "Come back any time. The kittens love visitors.") } },
	},
	yeay_sok = {
		{ text = "Show me your goods.", menu = "shop" },
		{ text = "Fruit tree saplings?", menu = "vendor:nursery" },
		{ text = "Just saying hello!", pages = { p("yeay_sok", "happy", "Such a polite grandchild! Ta Vuthy raised you well.") } },
	},
}
local SHOPKEEP = { srey = "food_shop", vuth = "cafe", chantrea = "clothes", meas = "goldsmith", sreypov = "accessories", chea = "livestock", nimol = "seafood" }
for npc, v in pairs(SHOPKEEP) do
	M.idle_choices[npc] = {
		{ text = "Let me see what you have.", menu = "vendor:" .. v },
		{ text = "Just looking, thanks!", pages = { p(npc, "happy", "Come back any time!") } },
	}
end

return M
