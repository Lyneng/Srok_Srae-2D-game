-- Farm animals (v0.10): chickens and ducks live in the coop, cows, goats and pigs in the cow house,
-- and fish fry grow in the farm pond. Pure Lua (no Defold calls) so it can be tested headless.
--
--   Buy animals and feed at Pou Chea's livestock pen in Phsar (town).
--   Put Chicken Feed in the coop feeder and Hay in the cow-house trough (E with it in your bag).
--   Every night each animal eats one unit from its building. Fed animals make a product by morning
--   (eggs, milk), collected with E at the building. Pigs make nothing but grow more valuable each fed day.
--   Fish fry: Chicken Feed in the pond (E facing the farm pond). After 7 fed days the fish are ready.
local S = require "main.state"
local data = require "main.data"
local items = require "main.items"
local inv = require "main.inventory"

local M = {}

M.KINDS = {
	chicken = { name = "Chicken", khmer = "Moan", home = "coop", price = 8000, product = "egg", adult = 1, skin = "chicken" },
	duck    = { name = "Duck", khmer = "Tea", home = "coop", price = 10000, product = "duck_egg", adult = 2, skin = "duck" },
	cow     = { name = "Cow", khmer = "Ko", home = "barn", price = 60000, product = "milk", adult = 3, skin = "cow" },
	goat    = { name = "Goat", khmer = "Pope", home = "barn", price = 35000, product = "goat_milk", adult = 2, skin = "goat" },
	pig     = { name = "Pig", khmer = "Chrouk", home = "barn", price = 25000, adult = 0, skin = "pig", grows = true },
}
M.ORDER = { "chicken", "duck", "cow", "goat", "pig" }
M.HOMES = { coop = { name = "Chicken coop", feed = "feed", cap = 8 }, barn = { name = "Cow house", feed = "hay", cap = 5 } }
M.FRY_PRICE, M.FRY_MAX, M.FRY_DAYS = 1500, 10, 7

local NAMES = { "Bopha", "Chenda", "Dara", "Kolab", "Mealea", "Nary", "Pich", "Rotha", "Sokha", "Thida", "Vanna", "Ary", "Leap", "Mony" }

local function fix()
	S.livestock = S.livestock or {}
	if type(S.feed_stock) ~= "table" then S.feed_stock = { coop = 0, barn = 0, pond = 0 } end
	S.livestock_box = S.livestock_box or { coop = {}, barn = {} }
	S.livestock_box.coop = S.livestock_box.coop or {}
	S.livestock_box.barn = S.livestock_box.barn or {}
	for _, h in ipairs({ "coop", "barn", "pond" }) do S.feed_stock[h] = S.feed_stock[h] or 0 end
end
M.fix = fix

function M.count(home)
	fix()
	local n = 0
	for _, a in ipairs(S.livestock) do if M.KINDS[a.kind].home == home then n = n + 1 end end
	return n
end

-- What an animal sells for: half its price, pigs more the longer they've been fed.
function M.value(a)
	local k = M.KINDS[a.kind]
	if k.grows then return math.min(80000, math.floor(k.price * 0.6 + (a.fed_days or 0) * 3000)) end
	return math.floor(k.price * 0.5 + math.min(10, a.fed_days or 0) * 500)
end

function M.buy(kind)
	fix()
	local k = M.KINDS[kind]
	local home = M.HOMES[k.home]
	if M.count(k.home) >= home.cap then return false, "The " .. home.name:lower() .. " is full (" .. home.cap .. " animals)." end
	if S.money < k.price then return false, "You need " .. data.riel(k.price) .. " for a " .. k.name:lower() .. "." end
	S.money = S.money - k.price
	local used, free = {}, {}
	for _, a in ipairs(S.livestock) do used[a.name] = true end
	for _, n in ipairs(NAMES) do if not used[n] then table.insert(free, n) end end
	local name = #free > 0 and free[math.random(#free)] or (k.name .. " " .. (#S.livestock + 1))
	table.insert(S.livestock, { kind = kind, name = name, age = 0, fed_days = 0 })
	return true, "You bought a " .. k.name:lower() .. " named " .. name .. "! It's waiting in your " .. home.name:lower() .. "."
end

function M.sell(i)
	fix()
	local a = S.livestock[i]
	if not a then return false end
	local v = M.value(a)
	table.remove(S.livestock, i)
	S.money = S.money + v
	return true, "You sold " .. a.name .. " the " .. M.KINDS[a.kind].name:lower() .. " for " .. data.riel(v) .. "."
end

function M.buy_fry(n)
	fix()
	local have = S.pond_fish and S.pond_fish.n or 0
	n = math.min(n, M.FRY_MAX - have)
	if n <= 0 then return false, "The pond can't hold more fish right now." end
	if S.money < M.FRY_PRICE * n then return false, "Not enough riel." end
	S.money = S.money - M.FRY_PRICE * n
	S.pond_fish = { n = have + n, days = S.pond_fish and S.pond_fish.days or 0 }
	return true, "You release " .. n .. " fish fry into your farm pond. Feed them with Chicken Feed (E facing the pond)."
end

-- E at the coop or cow house: collect products, else fill the trough from your bag, else show the status.
function M.use_home(home)
	fix()
	local box = S.livestock_box[home]
	local got = {}
	for id, n in pairs(box) do
		if n > 0 then
			local left = inv.add(id, n)
			box[id] = left
			if n - left > 0 then table.insert(got, (n - left) .. " " .. items.get(id).name) end
		end
	end
	if #got > 0 then return "Collected " .. table.concat(got, ", ") .. "!" end
	local h = M.HOMES[home]
	local have = inv.count(h.feed)
	if have > 0 then
		inv.remove(h.feed, have)
		S.feed_stock[home] = S.feed_stock[home] + have
		return "You fill the " .. (home == "coop" and "feeder" or "trough") .. " with " .. have .. " " .. items.get(h.feed).name
			.. ". (" .. S.feed_stock[home] .. " in total)"
	end
	local n = M.count(home)
	if n == 0 then return h.name .. ": empty. Buy animals at Pou Chea's livestock pen in Phsar (town)." end
	return h.name .. ": " .. n .. " animals, " .. S.feed_stock[home] .. " " .. items.get(h.feed).name
		.. " in the trough. Bring more " .. items.get(h.feed).name .. " from Pou Chea."
end

-- E facing the farm pond (without a fishing rod / watering can).
function M.use_pond()
	fix()
	local p = S.pond_fish
	if p and p.days >= M.FRY_DAYS then
		local n = 0
		for _ = 1, p.n do
			local id = math.random() < 0.7 and "fish" or "trey_riel"
			if inv.add(id, 1) == 0 then n = n + 1 end
		end
		p.n = p.n - n
		if p.n <= 0 then S.pond_fish = nil end
		return "You net " .. n .. " grown fish from your pond!"
	end
	local have = inv.count("feed")
	if p and have > 0 then
		local put = math.min(have, 10)
		inv.remove("feed", put)
		S.feed_stock.pond = S.feed_stock.pond + put
		return "You scatter " .. put .. " Chicken Feed for the fish. (" .. S.feed_stock.pond .. " days of food)"
	end
	if p then return "Fish fry: " .. p.n .. " fish, " .. (M.FRY_DAYS - p.days) .. " fed days until they're grown. Food: " .. S.feed_stock.pond .. " days." end
	return nil
end

-- Overnight: animals eat, grow and make products. Returns notes for the morning toasts.
function M.overnight()
	fix()
	local notes, hungry, made = {}, 0, 0
	for _, a in ipairs(S.livestock) do
		local k = M.KINDS[a.kind]
		a.age = (a.age or 0) + 1
		if S.feed_stock[k.home] > 0 then
			S.feed_stock[k.home] = S.feed_stock[k.home] - 1
			a.fed_days = (a.fed_days or 0) + 1
			if k.product and a.age >= k.adult then
				local box = S.livestock_box[k.home]
				box[k.product] = (box[k.product] or 0) + 1
				made = made + 1
			end
		else
			hungry = hungry + 1
		end
	end
	if hungry > 0 then table.insert(notes, hungry .. " of your farm animals went hungry last night. Fill their troughs!") end
	if made > 0 then table.insert(notes, "Your animals made " .. made .. " products overnight. Collect them at the coop and cow house.") end
	local p = S.pond_fish
	if p and p.days < M.FRY_DAYS then
		if S.feed_stock.pond > 0 then
			S.feed_stock.pond = S.feed_stock.pond - 1
			p.days = p.days + 1
			if p.days == M.FRY_DAYS then table.insert(notes, "The fish in your pond are fully grown! Net them with E at the pond.") end
		else
			table.insert(notes, "The pond fish are hungry. Scatter Chicken Feed in the pond.")
		end
	end
	return notes
end

return M
