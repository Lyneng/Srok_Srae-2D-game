-- Every item in the game. icon = image name in main/ui.atlas.
-- type: tool | seed | crop | fish | material | food | place
-- group = "fish": counts for recipes that need "@fish" (any fish).
local data = require "main.data"

local M = {}

M.list = {
	-- tools
	hoe          = { name = "Hoe (Chab Kuok)", icon = "icon_hoe", type = "tool", tool = "hoe", stack = 1,
	                 desc = "Digs farm soil. Also digs up clay." },
	copper_hoe   = { name = "Copper Hoe", icon = "icon_copper_hoe", type = "tool", tool = "hoe", reach = 3, stack = 1,
	                 desc = "Digs 3 tiles in a row." },
	copper_axe   = { name = "Copper Axe", icon = "icon_copper_axe", type = "tool", tool = "axe", power = 2, stack = 1,
	                 desc = "Chops twice as hard. Trees fall in 2 swings." },
	copper_pickaxe = { name = "Copper Pickaxe", icon = "icon_copper_pickaxe", type = "tool", tool = "pickaxe", power = 2, stack = 1,
	                 desc = "Breaks rocks twice as fast." },
	sickle       = { name = "Sickle (Kandiev)", icon = "icon_sickle", type = "tool", tool = "sickle", stack = 1,
	                 desc = "Harvests ripe crops and cuts weeds in a 3x3 square." },
	bamboo_rod   = { name = "Bamboo Fishing Rod", icon = "icon_bamboo_rod", type = "tool", tool = "rod", rod = 1, stack = 1,
	                 desc = "Face the Tonle Sap and press SPACE to cast. Hold SPACE to reel." },
	copper_rod   = { name = "Copper-Ringed Rod", icon = "icon_copper_rod", type = "tool", tool = "rod", rod = 2, stack = 1,
	                 desc = "A bigger catch bar, faster bites and better odds of rare fish." },
	watering_can = { name = "Watering Can", icon = "icon_watering_can", type = "tool", tool = "can", capacity = 20, stack = 1,
	                 desc = "Holds 20 water. Refill at the river, pond, well or a water jar." },
	copper_can   = { name = "Copper Can", icon = "icon_copper_can", type = "tool", tool = "can", capacity = 40, stack = 1,
	                 desc = "Holds 40 water." },
	axe          = { name = "Axe (Puthau)", icon = "icon_axe", type = "tool", tool = "axe", stack = 1,
	                 desc = "Chops trees and bamboo." },
	pickaxe      = { name = "Pickaxe", icon = "icon_pickaxe", type = "tool", tool = "pickaxe", stack = 1,
	                 desc = "Breaks rocks. Copper rocks give copper." },
	knife        = { name = "Kombet Knife", icon = "icon_knife", type = "tool", tool = "knife", stack = 1,
	                 desc = "Cuts weeds. Taps sugar palms for palm juice." },

	-- materials and produce
	wood       = { name = "Wood", icon = "icon_wood", type = "material", stack = 99, desc = "From trees." },
	stone      = { name = "Stone", icon = "icon_stone", type = "material", stack = 99, desc = "From rocks." },
	rumduol    = { name = "Rumduol Flower", icon = "icon_rumduol", type = "material", stack = 99, sell = 350,
	               desc = "Cambodia's national flower. Sweet-scented, and Yeay Sok buys them for garlands." },
	mushroom   = { name = "Straw Mushroom (Phset)", icon = "icon_mushroom", type = "food", energy = 15, stack = 99, sell = 400,
	               desc = "Found in the forest. Eat it [F] for +15 energy, or sell it." },
	gold       = { name = "Gold Nugget (Meas)", icon = "icon_gold", type = "material", stack = 99, sell = 4000,
	               desc = "Rare gold from the speckled rocks in the eastern forest. Worth a lot at the market." },
	copper     = { name = "Copper Ore", icon = "icon_copper", type = "material", stack = 99, sell = 800,
	               desc = "From copper rocks in the forest. Smelt it in a kiln." },
	copper_bar = { name = "Copper Bar", icon = "icon_copper_bar", type = "material", stack = 99, sell = 3000,
	               desc = "Smelted in a clay kiln. Used for copper tools." },
	bamboo     = { name = "Bamboo (Russey)", icon = "icon_bamboo", type = "material", stack = 99, desc = "From bamboo clumps." },
	fiber      = { name = "Fiber", icon = "icon_fiber", type = "material", stack = 99, desc = "From weeds." },
	clay       = { name = "Clay (Dei Eth)", icon = "icon_clay", type = "material", stack = 99, desc = "Dig clay patches with the hoe." },
	krama      = { name = "Krama", icon = "icon_krama", type = "material", stack = 20, price = 5000,
	               desc = "The checked Khmer scarf. Yeay Sok sells them." },
	palm_juice = { name = "Palm Juice (Tuk Thnot)", icon = "icon_palm_juice", type = "food", energy = 10, stack = 50, sell = 1500,
	               desc = "Fresh sugar-palm sap. Cook it into palm sugar." },
	palm_sugar = { name = "Palm Sugar (Skor Thnot)", icon = "icon_palm_sugar", type = "food", energy = 20, stack = 50, sell = 5000,
	               desc = "Kampong Speu's sweet treasure." },
	fish       = { name = "Small Fish (Trey Touch)", icon = "icon_fish", type = "food", group = "fish", energy = 25, stack = 50, sell = 1500,
	               desc = "Caught in a bamboo fish trap." },
	grilled_fish = { name = "Grilled Fish (Trey Ang)", icon = "icon_grilled_fish", type = "food", energy = 50, stack = 20, sell = 2500,
	               desc = "Fish grilled over the kiln. +50 energy." },
	fish_amok  = { name = "Fish Amok (Amok Trey)", icon = "icon_fish_amok", type = "food", energy = 90, stack = 20, sell = 9000,
	               desc = "Steamed fish curry in a banana-leaf cup. Cambodia's signature dish. +90 energy." },
	ak_ambok   = { name = "Ak Ambok", icon = "icon_ak_ambok", type = "food", energy = 40, stack = 20, price = 3000, sell = 1500,
	               desc = "Pounded flattened rice with coconut. +40 energy." },

	-- v0.10 street food and drinks (food shop, cafe, Kep). hunger / thirst / health feed the needs bars (main/needs.lua).
	bai_sach_chrouk = { name = "Bai Sach Chrouk", icon = "icon_bai_sach_chrouk", type = "food", hunger = 60, energy = 30, stack = 20, price = 4000, sell = 1500,
	               blurb = "Grilled pork on broken rice: Cambodia's breakfast." },
	kuy_teav   = { name = "Kuy Teav", icon = "icon_kuy_teav", type = "food", hunger = 50, thirst = 15, energy = 20, stack = 20, price = 3500, sell = 1200,
	               blurb = "Pork-broth rice noodle soup." },
	num_banh_chok = { name = "Num Banh Chok", icon = "icon_num_banh_chok", type = "food", hunger = 45, energy = 25, stack = 20, price = 3000, sell = 1100,
	               blurb = "Khmer noodles with green fish curry." },
	lok_lak    = { name = "Beef Lok Lak", icon = "icon_lok_lak", type = "food", hunger = 75, energy = 45, health = 10, stack = 20, price = 8000, sell = 3000,
	               blurb = "Stir-fried beef with a lime-pepper dip." },
	nom_pang   = { name = "Nom Pang", icon = "icon_nom_pang", type = "food", hunger = 30, energy = 15, stack = 20, price = 2000, sell = 800,
	               blurb = "A crunchy Khmer baguette sandwich." },
	water      = { name = "Bottle of Water", icon = "icon_water", type = "food", drink = true, thirst = 50, hunger = 0, energy = 0, stack = 20, price = 1000,
	               blurb = "Cool, clean drinking water." },
	iced_coffee = { name = "Iced Coffee (Kafe Toek Doh Ko)", icon = "icon_iced_coffee", type = "food", drink = true, thirst = 30, hunger = 0, energy = 40, stack = 20, price = 3000, sell = 1000,
	               blurb = "Strong coffee with sweet condensed milk." },
	sugarcane_juice = { name = "Sugarcane Juice (Tuk Ampov)", icon = "icon_sugarcane_juice", type = "food", drink = true, thirst = 45, hunger = 0, energy = 10, stack = 20, price = 2000, sell = 700,
	               blurb = "Freshly pressed with a squeeze of lime." },
	iced_tea   = { name = "Iced Tea", icon = "icon_iced_tea", type = "food", drink = true, thirst = 40, hunger = 0, energy = 5, stack = 20, price = 1500, sell = 500,
	               blurb = "Jasmine tea over ice." },
	num_krok   = { name = "Num Krok", icon = "icon_num_krok", type = "food", hunger = 20, energy = 15, stack = 20, price = 2500, sell = 900,
	               blurb = "Little coconut rice cakes." },
	fruit_shake = { name = "Fruit Shake (Tuk Krolok)", icon = "icon_fruit_shake", type = "food", drink = true, thirst = 40, hunger = 10, energy = 15, stack = 20, price = 3500, sell = 1200,
	               blurb = "Blended mango, ice and condensed milk." },
	kdam_chha  = { name = "Kep Crab with Pepper", icon = "icon_kdam_chha", type = "food", hunger = 70, energy = 50, health = 15, stack = 20, price = 9000, sell = 4000,
	               blurb = "Crab fried with green Kampot peppercorns." },
	grilled_squid = { name = "Grilled Squid", icon = "icon_grilled_squid", type = "food", hunger = 35, energy = 25, stack = 20, price = 4000, sell = 1500,
	               blurb = "Charcoal-grilled on a skewer at Kep beach." },

	-- v0.10 farm animal products and supplies (main/livestock.lua)
	egg        = { name = "Chicken Egg (Pong Moan)", icon = "icon_egg", type = "food", hunger = 15, energy = 15, stack = 99, sell = 800,
	               desc = "Fresh from your coop. Eat it or sell it." },
	duck_egg   = { name = "Duck Egg (Pong Tea)", icon = "icon_duck_egg", type = "food", hunger = 18, energy = 18, stack = 99, sell = 1200,
	               desc = "Bigger and richer than a chicken egg." },
	milk       = { name = "Cow Milk (Tuk Dos Ko)", icon = "icon_milk", type = "food", drink = true, thirst = 25, hunger = 10, energy = 25, stack = 50, sell = 3000,
	               desc = "Fresh milk from your cow." },
	goat_milk  = { name = "Goat Milk", icon = "icon_goat_milk", type = "food", drink = true, thirst = 25, hunger = 10, energy = 30, stack = 50, sell = 4000,
	               desc = "Creamy goat milk." },
	feed       = { name = "Chicken Feed", icon = "icon_feed", type = "material", stack = 99, price = 500,
	               desc = "Rice bran and corn. Put it in the coop feeder or scatter it in your fish pond (E)." },
	hay        = { name = "Hay (Chambeung)", icon = "icon_hay", type = "material", stack = 99, price = 800,
	               desc = "Dried rice straw for the cow house trough (E)." },

	-- placeables
	workbench        = { name = "Workbench", icon = "icon_workbench", type = "place", place = "workbench", stack = 5,
	                     desc = "Place it, then press E on it to craft advanced items." },
	fence            = { name = "Fence", icon = "icon_fence", type = "place", place = "fence", stack = 99, desc = "Decoration." },
	scarecrow        = { name = "Scarecrow", icon = "icon_scarecrow", type = "place", place = "scarecrow", stack = 10,
	                     desc = "Keeps crows off crops within 4 tiles." },
	bamboo_sprinkler = { name = "Bamboo Sprinkler", icon = "icon_bamboo_sprinkler", type = "place", place = "sprinkler", stack = 20,
	                     desc = "Waters the 4 tiles around it every morning." },
	water_jar        = { name = "Water Jar (Pieng)", icon = "icon_water_jar", type = "place", place = "water_jar", stack = 10,
	                     desc = "A clay rain jar. Refill your watering can from it." },
	kiln             = { name = "Clay Kiln (Lo)", icon = "icon_kiln", type = "place", place = "kiln", stack = 5,
	                     desc = "Place it, then press E on it to smelt copper and cook fish." },
	fish_trap        = { name = "Fish Trap (Lop)", icon = "icon_fish_trap", type = "place", place = "fish_trap", stack = 10,
	                     desc = "Place it on water. Catches a fish every night." },
}

-- fish from main/fishing.lua
for _, f in ipairs(require("main.fishing").fish) do
	M.list[f.id] = { name = f.name, icon = "icon_" .. f.id, type = "fish", group = "fish", stack = 50, sell = f.sell, desc = f.desc }
end

-- "@group" pseudo-items, shown in recipes
M.list["@fish"] = { name = "Any fish", icon = "icon_fish", type = "material", stack = 99, desc = "" }

-- seeds and crops come from data.crops so prices live in one place
for id, c in pairs(data.crops) do
	local season = ""
	for _, s in ipairs(data.seasons) do if s.id == c.season then season = s.name end end
	M.list["seed_" .. id] = { name = c.name .. " Seeds", icon = "icon_seed_" .. id, type = "seed", crop = id, stack = 99,
		price = c.seed, desc = string.format("%s. Ripens in %d days%s.", season, c.grow, c.regrow and ", regrows" or "") }
	M.list[id] = { name = c.name .. " (" .. c.khmer .. ")", icon = "icon_" .. id, type = "crop", stack = 99, sell = c.sell,
		desc = "Sells for " .. data.riel(c.sell) .. "." }
end

-- v0.10 fruit trees: saplings (place = "fruit_<kind>") and their fruit (food)
local FRUIT_FOOD = {
	mango = { hunger = 20, thirst = 10, energy = 25 }, coconut = { hunger = 5, thirst = 45, energy = 15 },
	jackfruit = { hunger = 45, energy = 40 }, papaya = { hunger = 20, thirst = 10, energy = 20 },
	durian = { hunger = 50, energy = 60, health = 10 }, banana = { hunger = 20, energy = 20 },
}
for id, f in pairs(data.fruit_trees) do
	local e = FRUIT_FOOD[id]
	M.list[id] = { name = f.name .. " (" .. f.khmer .. ")", icon = "icon_" .. id, type = "food", hunger = e.hunger, thirst = e.thirst,
		energy = e.energy, health = e.health, stack = 99, sell = f.sell, desc = "Fruit from your own tree. Eat it [F] or sell it." }
	M.list["sapling_" .. id] = { name = f.name .. " Sapling", icon = "icon_sapling_" .. id, type = "place", place = "fruit_" .. id, stack = 10,
		price = f.sapling, desc = string.format("Plant it on your farm. First fruit after %d days, then every %d days, all year.", f.grow, f.every) }
end

local UNKNOWN = { name = "?", icon = "icon_wood", type = "material", stack = 99, desc = "" }
function M.get(id)
	return (id and M.list[id]) or UNKNOWN
end

return M
