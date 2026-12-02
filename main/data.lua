-- Game data: seasons, crops, festivals. Tweak balance here.
local M = {}

M.DAYS_PER_SEASON = 28
M.START_MONEY = 5000 -- riel

-- Cambodia's real calendar has a hot dry season, a monsoon season and a cool dry season.
M.seasons = {
	{ id = "hot",   name = "Hot Season",   khmer = "Rodov Kdav",    rain = 0.10 },
	{ id = "rainy", name = "Rainy Season", khmer = "Rodov Vossa",   rain = 0.65 },
	{ id = "cool",  name = "Cool Season",  khmer = "Rodov Rongea",  rain = 0.05 },
}

-- grow = days to ripen (watered days), regrow = days to ripen again after a harvest (nil = single harvest)
M.crops = {
	chili         = { name = "Chili",         khmer = "Mtes",           season = "hot",   grow = 5,  regrow = 3, seed = 1500, sell = 2500 },
	watermelon    = { name = "Watermelon",    khmer = "Ov Leuk",        season = "hot",   grow = 8,  seed = 3000, sell = 9000 },
	lemongrass    = { name = "Lemongrass",    khmer = "Sloek Krey",     season = "hot",   grow = 4,  seed = 1000, sell = 2200 },
	rice          = { name = "Rice",          khmer = "Srov",           season = "rainy", grow = 10, seed = 1000, sell = 6000 },
	morning_glory = { name = "Morning Glory", khmer = "Trakuon",        season = "rainy", grow = 3,  seed = 500,  sell = 1300 },
	corn          = { name = "Corn",          khmer = "Pot",            season = "rainy", grow = 7,  regrow = 4, seed = 2000, sell = 3500 },
	long_bean     = { name = "Long Bean",     khmer = "Sandaek Kuong",  season = "cool",  grow = 6,  regrow = 3, seed = 1500, sell = 2500 },
	pumpkin       = { name = "Pumpkin",       khmer = "L'peou",         season = "cool",  grow = 9,  seed = 3000, sell = 10000 },
	sugarcane     = { name = "Sugarcane",     khmer = "Ampov",          season = "cool",  grow = 8,  seed = 2500, sell = 7000 },
	-- v0.10
	eggplant      = { name = "Eggplant",      khmer = "Trap",           season = "hot",   grow = 6,  regrow = 3, seed = 1500, sell = 2800 },
	cucumber      = { name = "Cucumber",      khmer = "Trasak",         season = "hot",   grow = 5,  regrow = 2, seed = 1200, sell = 1900 },
	peanut        = { name = "Peanut",        khmer = "Sandaek Dei",    season = "hot",   grow = 7,  seed = 1800, sell = 4600 },
	ginger        = { name = "Ginger",        khmer = "Khnhei",         season = "rainy", grow = 9,  seed = 2500, sell = 7600 },
	kampot_pepper = { name = "Kampot Pepper", khmer = "Mrech Kampot",   season = "rainy", grow = 12, regrow = 4, seed = 5000, sell = 9000 },
	taro          = { name = "Taro",          khmer = "Trav",           season = "rainy", grow = 8,  seed = 2000, sell = 5600 },
	bitter_melon  = { name = "Bitter Melon",  khmer = "Mreah",          season = "rainy", grow = 6,  regrow = 3, seed = 1500, sell = 2600 },
	sweet_potato  = { name = "Sweet Potato",  khmer = "Dumlong Chvea",  season = "cool",  grow = 7,  seed = 1500, sell = 4800 },
	tomato        = { name = "Tomato",        khmer = "Peng Pah",       season = "cool",  grow = 6,  regrow = 3, seed = 1500, sell = 2700 },
	mustard_greens = { name = "Mustard Greens", khmer = "Spai",         season = "cool",  grow = 4,  seed = 800,  sell = 2000 },
}
M.crop_order = { "chili", "watermelon", "lemongrass", "eggplant", "cucumber", "peanut",
	"rice", "morning_glory", "corn", "ginger", "kampot_pepper", "taro", "bitter_melon",
	"long_bean", "pumpkin", "sugarcane", "sweet_potato", "tomato", "mustard_greens" }

-- v0.10 fruit trees: plant a sapling on the farm. grow = days to its first fruit; then fruit every `every` days, all year.
--   n = fruit per harvest. Fruit is food (see main/items.lua).
M.fruit_trees = {
	mango     = { name = "Mango",     khmer = "Svay",      sapling = 15000, grow = 10, every = 3, n = 3, sell = 3000 },
	coconut   = { name = "Coconut",   khmer = "Daung",     sapling = 12000, grow = 10, every = 3, n = 2, sell = 2500 },
	jackfruit = { name = "Jackfruit", khmer = "Khnor",     sapling = 18000, grow = 12, every = 4, n = 1, sell = 9000 },
	papaya    = { name = "Papaya",    khmer = "Lahong",    sapling = 8000,  grow = 7,  every = 2, n = 2, sell = 2200 },
	durian    = { name = "Durian",    khmer = "Thurean",   sapling = 30000, grow = 14, every = 5, n = 1, sell = 16000 },
	banana    = { name = "Banana",    khmer = "Chek",      sapling = 6000,  grow = 6,  every = 2, n = 4, sell = 900 },
}
M.fruit_order = { "banana", "papaya", "mango", "coconut", "jackfruit", "durian" }

M.AK_AMBOK_PRICE = 3000 -- pounded flattened rice snack, restores energy
M.AK_AMBOK_ENERGY = 40

-- Festivals. season = index into M.seasons, day = first day, length = number of days.
M.festivals = {
	{ id = "new_year", season = 1, day = 1, length = 3,
	  name = "Choul Chnam Thmey", sub = "Khmer New Year",
	  intro = "Happy Khmer New Year! Villagers splash blessing water - all your crops are watered.",
	  hint = "Visit the wat to build a sand stupa (Phnom Khsach)." },
	{ id = "visak_bochea", season = 1, day = 15, length = 1,
	  name = "Visak Bochea", sub = "Buddha's Day",
	  intro = "Visak Bochea. Monks lead a candle procession around the wat tonight.",
	  hint = "Visit the wat to receive the monks' blessing." },
	{ id = "royal_ploughing", season = 1, day = 22, length = 1,
	  name = "Preah Reach Pithi Chrot Preah Neangkol", sub = "Royal Ploughing Ceremony",
	  intro = "The royal oxen are offered seven trays of food. Their choice predicts the rains...",
	  hint = nil },
	{ id = "pchum_ben", season = 2, day = 15, length = 1,
	  name = "Pchum Ben", sub = "Ancestors' Day",
	  intro = "Pchum Ben. Families bring bay ben (rice balls) to the wat for their ancestors.",
	  hint = "Offer 1 Rice at the wat (or donate 5,000 riel)." },
	{ id = "kathen", season = 3, day = 1, length = 2,
	  name = "Bon Kathen", sub = "Robe Offering",
	  intro = "Bon Kathen. The village parades new robes to the monks.",
	  hint = "Visit the wat to make an offering." },
	{ id = "water_festival", season = 3, day = 12, length = 3,
	  name = "Bon Om Touk", sub = "Water Festival",
	  intro = "Bon Om Touk! Long boats race on the river. Tonight: Sampeah Preah Khae, saluting the moon.",
	  hint = "Go to the river dock to join the boat race." },
}

function M.festival_on(season, day)
	for _, f in ipairs(M.festivals) do
		if f.season == season and day >= f.day and day < f.day + f.length then
			return f
		end
	end
	return nil
end

function M.seeds_for_season(season_index)
	local sid = M.seasons[season_index].id
	local list = {}
	for _, id in ipairs(M.crop_order) do
		if M.crops[id].season == sid then table.insert(list, id) end
	end
	return list
end

function M.riel(n)
	local s = tostring(math.floor(n))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if out:sub(1, 1) == "," then out = out:sub(2) end
	return out .. " riel"
end

return M
