-- Animals: wild critters that wander each zone, and pets you buy at Lina's Pet Corner (village).
-- Pure Lua (no Defold calls) so it can be tested headless. game.script moves the sprites.
--
-- Sprites (main/game.atlas): <skin>_0 idle, <skin>_walk (frames 1-2), <skin>_3 happy. Birds: bird_fly.
-- Every animal sprite faces right; game.script flips it for left.
local S = require "main.state"
local data = require "main.data"

local M = {}

M.KINDS = {
	dog     = { name = "dog", khmer = "Chhke", speed = 34, react = "It wags its tail and licks your hand!" },
	cat     = { name = "cat", khmer = "Chhma", speed = 26, react = "It purrs and rubs against your leg." },
	rabbit  = { name = "rabbit", khmer = "Tonsay", speed = 30, react = "Its nose twitches. So soft!" },
	chicken = { name = "chicken", khmer = "Moan", speed = 20, react = "Bok bok! It fluffs up its feathers." },
	duck    = { name = "duck", khmer = "Tea", speed = 14, water = true, react = "Quack! It splashes happily." },
	bird    = { name = "sparrow", khmer = "Chab", speed = 16, flies = true },
	buffalo = { name = "water buffalo", khmer = "Krabei", speed = 10, big = true, react = "It lets out a deep, happy moo." },
	cow     = { name = "cow", khmer = "Ko", speed = 9, big = true, react = "Mooo! It nudges you with its nose." },
	pig     = { name = "pig", khmer = "Chrouk", speed = 14, react = "Oink oink! It wiggles its curly tail." },
	goat    = { name = "goat", khmer = "Pope", speed = 18, react = "Maaa! It tries to nibble your sleeve." },
}

-- What Lina sells. Keys 1-8 in the Buy tab.
M.SHOP = {
	{ skin = "dog_brown",    kind = "dog",    label = "Brown Puppy",   price = 20000 },
	{ skin = "dog_black",    kind = "dog",    label = "Black Puppy",   price = 20000 },
	{ skin = "dog_cream",    kind = "dog",    label = "Cream Puppy",   price = 22000 },
	{ skin = "cat_orange",   kind = "cat",    label = "Ginger Kitten", price = 18000 },
	{ skin = "cat_grey",     kind = "cat",    label = "Grey Kitten",   price = 18000 },
	{ skin = "cat_black",    kind = "cat",    label = "Black Kitten",  price = 18000 },
	{ skin = "rabbit_white", kind = "rabbit", label = "White Bunny",   price = 12000 },
	{ skin = "rabbit_brown", kind = "rabbit", label = "Brown Bunny",   price = 12000 },
}
M.MAX_PETS = 6
M.MAX_LOVE = 10
M.GIFT_LOVE = 5          -- pets this fond of you sometimes bring a gift in the morning

-- Wild animals in each zone: { skin, count }. Ducks stay on water, birds fly off when you come close.
M.WILD = {
	farm    = { { "chicken", 3 }, { "buffalo", 1 }, { "duck", 2 }, { "bird", 2 } },
	village = { { "dog_cream", 1 }, { "cat_orange", 1 }, { "chicken", 2 }, { "bird", 2 } },
	wat     = { { "dog_brown", 1 }, { "cat_grey", 1 }, { "bird", 3 } },
	river   = { { "duck", 3 }, { "bird", 2 } },
	forest  = { { "rabbit_brown", 1 }, { "bird", 4 } },
	town    = { { "chicken", 2 }, { "cow", 1 }, { "goat", 2 }, { "pig", 1 }, { "dog_black", 1 }, { "bird", 2 } },
	kep     = { { "dog_cream", 1 }, { "bird", 3 } },
	ruins   = { { "rabbit_white", 1 }, { "bird", 4 } },
}

local NAMES = {
	dog = { "Lucky", "Kmao", "Mitt", "Chey", "Bopha", "Tiger", "Lok", "Sopheak" },
	cat = { "Mew", "Kitty", "Kampot", "Sakura", "Mango", "Pich", "Leakena", "Socheat" },
	rabbit = { "Puff", "Kakada", "Snow", "Tuk Tuk", "Nom", "Bunny" },
}
local GIFTS = {
	dog = { { "wood", 2, 4 }, { "stone", 2, 4 }, { "clay", 1, 3 }, { "copper", 1, 2 }, { "fiber", 2, 4 } },
	cat = { { "trey_riel", 1, 1 }, { "fish", 1, 1 }, { "fiber", 1, 3 } },
	rabbit = { { "fiber", 2, 5 }, { "seed_morning_glory", 1, 3 }, { "seed_long_bean", 1, 2 } },
}

function M.kind_of(skin) return skin:match("^([a-z]+)") end
function M.def(skin) return M.KINDS[M.kind_of(skin)] end

local function pets() S.pets = S.pets or {}; return S.pets end

function M.follower()
	local i = S.pet_follow
	return i and pets()[i] and i or nil
end

local function pick_name(kind)
	local used = {}
	for _, p in ipairs(pets()) do used[p.name] = true end
	local list, free = NAMES[kind] or { "Buddy" }, {}
	for _, n in ipairs(list) do if not used[n] then table.insert(free, n) end end
	if #free == 0 then return list[math.random(#list)] .. " " .. (#pets() + 1) end
	return free[math.random(#free)]
end

-- Buy shop entry i. Returns ok, message.
function M.buy(i)
	local e = M.SHOP[i]
	if not e then return false end
	if #pets() >= M.MAX_PETS then return false, "Your farm is full of pets! (" .. M.MAX_PETS .. " at most)" end
	if S.money < e.price then return false, "You need " .. data.riel(e.price) .. " for the " .. e.label .. "." end
	S.money = S.money - e.price
	local p = { skin = e.skin, kind = e.kind, name = pick_name(e.kind), love = 0 }
	table.insert(pets(), p)
	local msg = "You adopted a " .. e.label .. "! You named it " .. p.name .. "."
	if not M.follower() then
		S.pet_follow = #pets()
		msg = msg .. " " .. p.name .. " walks with you now."
	else
		msg = msg .. " It's waiting for you on the farm."
	end
	return true, msg
end

-- Choose the pet that walks with you (nil = everyone stays home on the farm).
function M.set_follow(i)
	if i and not pets()[i] then return false end
	if i and S.pet_follow == i then i = nil end   -- picking the walker again sends it home
	S.pet_follow = i
	if i then return true, pets()[i].name .. " will walk with you." end
	return true, "Your pet will wait for you at the farm."
end

-- Pet one of your own animals. Returns message, first_time_today.
function M.pet_own(i)
	local p = pets()[i]
	if not p then return "" end
	local react = M.KINDS[p.kind].react
	if p.petted then return p.name .. " leans into your hand. " .. react, false end
	p.petted = true
	p.love = math.min(M.MAX_LOVE, (p.love or 0) + 1)
	local msg = "You pet " .. p.name .. ". " .. react .. "  (Love " .. p.love .. "/" .. M.MAX_LOVE .. ")"
	if p.love == M.GIFT_LOVE then msg = msg .. "  " .. p.name .. " trusts you now and may bring you gifts!" end
	return msg, true
end

-- Pet a wild animal (key = zone + spawn index). +3 energy the first time each day.
function M.pet_wild(skin, key)
	local d = M.def(skin)
	S.wild_petted = S.wild_petted or {}
	if S.wild_petted[key] then return "You pet the " .. d.name .. " again. " .. d.react, false end
	S.wild_petted[key] = true
	S.energy = math.min(S.max_energy, S.energy + 3)
	return "You pet the " .. d.name .. ". " .. d.react .. "  (+3 energy)", true
end

-- New morning: reset the "petted today" flags and roll gifts. Returns { { pet name, item id, n } }.
function M.morning(rnd)
	rnd = rnd or math.random
	S.wild_petted = {}
	local gifts = {}
	for _, p in ipairs(pets()) do
		p.petted = false
		if (p.love or 0) >= M.GIFT_LOVE and rnd() < 0.35 then
			local list = GIFTS[p.kind]
			if list then
				local g = list[math.floor(rnd() * #list) + 1]
				table.insert(gifts, { p.name, g[1], g[2] + math.floor(rnd() * (g[3] - g[2] + 1)) })
			end
		end
	end
	return gifts
end

return M
