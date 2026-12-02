-- Shops that use the shared vendor menu (S.menu = "vendor", S.vendor = id): food shop, cafe, clothes shop,
-- goldsmith, accessories shop (v0.11), livestock pen, fruit-tree nursery and the Kep seafood stall. Pure Lua (testable headless).
--
-- A row is { label, desc, price, cur = "riel" | "gold", icon, tex ("ui" | "game"), tint = {r,g,b}, buy = function() -> ok, msg, look }
-- Rows are rebuilt every frame, so they can show what you own. Keys 1-0 or a click buy a row.
local S = require "main.state"
local data = require "main.data"
local items = require "main.items"
local inv = require "main.inventory"
local character = require "main.character"
local livestock = require "main.livestock"

local M = {}

local function gold(n) return n .. " G" end
M.gold = gold

local function pay(price, cur)
	if cur == "gold" then
		if (S.gold or 0) < price then return false, "You need " .. gold(price) .. ". The goldsmith in Phsar trades riel for gold." end
		S.gold = S.gold - price
	else
		if S.money < price then return false, "Not enough riel." end
		S.money = S.money - price
	end
	return true
end

local function effect_text(id)
	local it = items.get(id)
	local parts = {}
	if it.hunger and it.hunger > 0 then table.insert(parts, "+" .. it.hunger .. " food") end
	if it.thirst and it.thirst > 0 then table.insert(parts, "+" .. it.thirst .. " drink") end
	if it.energy and it.energy > 0 then table.insert(parts, "+" .. it.energy .. " energy") end
	if it.health and it.health > 0 then table.insert(parts, "+" .. it.health .. " health") end
	return table.concat(parts, "  ")
end

-- a row that sells n of an item for riel
local function item_row(id, n, price)
	local it = items.get(id)
	n = n or 1
	price = price or (it.price or 1000) * n
	return {
		label = it.name .. (n > 1 and ("  x" .. n) or ""), icon = it.icon, price = price, cur = "riel",
		desc = (it.type == "food" and effect_text(id) ~= "") and (effect_text(id) .. "   " .. (it.blurb or "")) or (it.blurb or it.desc or ""),
		buy = function()
			if not inv.has_room_for(id, n) then return false, "Your bag is full." end
			local ok, m = pay(price, "riel")
			if not ok then return false, m end
			inv.add(id, n)
			return true, "Bought " .. (n > 1 and (n .. " ") or "") .. it.name .. "." .. (it.type == "food" and " Eat or drink it with F." or "")
		end,
	}
end

-- ---------------------------------------------------------------- clothes
M.OUTFITS = {
	{ id = "krama_set", label = "Farmer's Krama Set", shirt = 1, shirt_color = 10, pants = 1, pants_color = 9, hat = 3, price = 8000 },
	{ id = "market_day", label = "Market Day Shirt", shirt = 2, shirt_color = 8, pants = 1, pants_color = 9, hat = 1, price = 12000 },
	{ id = "fisher", label = "Fisher's Blues", shirt = 3, shirt_color = 1, pants = 2, pants_color = 6, hat = 2, price = 9000 },
	{ id = "paddy", label = "Rice Paddy Green", shirt = 2, shirt_color = 5, pants = 1, pants_color = 10, hat = 2, price = 9000 },
	{ id = "lotus", label = "Lotus Pink", shirt = 1, shirt_color = 4, pants = 2, pants_color = 8, hat = 4, price = 10000 },
	{ id = "saffron", label = "Festival Saffron", shirt = 4, shirt_color = 3, pants = 3, pants_color = 2, hat = 1, price = 1, cur = "gold" },
	{ id = "sampot_hol", label = "Sampot Hol Silk", shirt = 4, shirt_color = 7, pants = 3, pants_color = 7, hat = 4, price = 2, cur = "gold" },
	{ id = "royal", label = "Royal Chang Kben Silk", shirt = 2, shirt_color = 8, pants = 3, pants_color = 3, hat = 1, price = 4, cur = "gold" },
}
local KEYS = { "shirt", "shirt_color", "pants", "pants_color", "hat" }

function M.wearing(o)
	for _, k in ipairs(KEYS) do if S.player[k] ~= o[k] then return false end end
	return true
end

local function outfit_row(o)
	local owned = S.outfits and S.outfits[o.id]
	local col = character.cloth_colors[o.shirt_color].col
	return {
		label = o.label, icon = "icon_shirt", tint = col, price = owned and 0 or o.price, cur = o.cur or "riel",
		owned = owned, wearing = M.wearing(o),
		desc = character.shirt_styles[o.shirt] .. " (" .. character.cloth_colors[o.shirt_color].name .. "), "
			.. character.pants_styles[o.pants] .. " (" .. character.cloth_colors[o.pants_color].name .. ")"
			.. (o.hat > 1 and (", " .. character.hats[o.hat]) or ""),
		buy = function()
			if not owned then
				local ok, m = pay(o.price, o.cur)
				if not ok then return false, m end
				S.outfits = S.outfits or {}
				S.outfits[o.id] = true
			end
			for _, k in ipairs(KEYS) do S.player[k] = o[k] end
			return true, owned and ("You change into your " .. o.label .. ".") or ("You bought the " .. o.label .. " and put it on. Looking sharp!"), true
		end,
	}
end

-- ---------------------------------------------------------------- accessories (v0.11)
M.ACCESSORIES = {
	{ acc = 2, id = "acc_sunglasses", icon = "icon_acc_sunglasses", price = 6000, desc = "Cool shades for the hot season sun." },
	{ acc = 3, id = "acc_necklace", icon = "icon_acc_necklace", price = 2, cur = "gold", desc = "A real gold chain from Ta Meas' workshop." },
	{ acc = 4, id = "acc_scarf", icon = "icon_acc_scarf", price = 5000, desc = "A red and white krama tied round the neck." },
	{ acc = 5, id = "acc_garland", icon = "icon_acc_garland", price = 4000, desc = "Fresh jasmine flowers threaded by hand. Smells lovely." },
	{ acc = 6, id = "acc_backpack", icon = "icon_acc_backpack", price = 9000, desc = "A woven bamboo basket carried on your back, like farmers do." },
}
M.HATS = {
	{ hat = 2, icon = "icon_acc_hat_straw", price = 3000, desc = "The doun: a conical straw hat that keeps off sun and rain." },
	{ hat = 3, icon = "icon_acc_hat_krama", price = 2000, desc = "A krama wrapped round the head, the farmer's way." },
	{ hat = 4, icon = "icon_acc_hat_flower", price = 1500, desc = "A frangipani flower tucked behind your ear." },
}

local function owned_key(k, v) return k .. "_" .. v end

local function wear_row(key, value, label, entry)
	S.outfits = S.outfits or {}
	local id = entry.id or owned_key(key, value)
	if key == "hat" and S.player.hat == value then S.outfits[id] = true end   -- the hat you started with counts as yours
	local owned = S.outfits[id]
	return {
		label = label, icon = entry.icon, price = owned and 0 or entry.price, cur = entry.cur or "riel",
		owned = owned, wearing = S.player[key] == value, desc = entry.desc,
		buy = function()
			if S.player[key] == value then return false, "You're already wearing it." end
			if not owned then
				local ok, m = pay(entry.price, entry.cur)
				if not ok then return false, m end
				S.outfits[id] = true
			end
			S.player[key] = value
			return true, owned and ("You put on your " .. label .. ".") or ("You bought the " .. label .. " and put it on!"), true
		end,
	}
end

local function take_off_row(key, label, desc)
	return { label = label, icon = key == "hat" and "icon_acc_hat_straw" or "icon_acc_scarf", tint = { 0.55, 0.55, 0.55 },
		price = 0, cur = "riel", desc = desc,
		buy = function()
			if (S.player[key] or 1) <= 1 then return false, "You aren't wearing one." end
			S.player[key] = 1
			return true, key == "hat" and "You take off your hat." or "You take off your accessory.", true
		end }
end

-- ---------------------------------------------------------------- the shops
M.list = {
	food_shop = {
		title = "Bong Srey's Kitchen", sub = "Food shop (Haang Bai)", keeper = "vendor_f",
		rows = function()
			return { item_row("bai_sach_chrouk"), item_row("kuy_teav"), item_row("num_banh_chok"), item_row("lok_lak"),
				item_row("nom_pang"), item_row("ak_ambok"), item_row("water") }
		end,
		tip = "Hungry? A full belly keeps your health up. Eat with F.",
	},
	cafe = {
		title = "Kafe Srok Srae", sub = "Coffee and drinks", keeper = "vendor_m",
		rows = function()
			return { item_row("iced_coffee"), item_row("sugarcane_juice"), item_row("iced_tea"), item_row("fruit_shake"),
				item_row("num_krok"), item_row("water") }
		end,
		tip = "Iced coffee gives a big energy boost. Thirst drops faster when you sprint!",
	},
	seafood = {
		title = "Kep Crab Market", sub = "Fresh from the sea", keeper = "vendor_f",
		rows = function()
			return { item_row("kdam_chha"), item_row("grilled_squid"), item_row("coconut", 1, 3000), item_row("water") }
		end,
		tip = "Kep is famous for crab fried with green Kampot pepper.",
	},
	clothes = {
		title = "Phsar Silk & Clothes", sub = "Clothes shop", keeper = "vendor_f",
		rows = function()
			local out = {}
			for _, o in ipairs(M.OUTFITS) do table.insert(out, outfit_row(o)) end
			return out
		end,
		tip = "Outfits you own can be worn again for free.",
	},
	accessories = {
		title = "Sreypov's Accessories", sub = "Accessories and hats", keeper = "sreypov",
		rows = function()
			local out = {}
			for _, a in ipairs(M.ACCESSORIES) do table.insert(out, wear_row("acc", a.acc, character.accessories[a.acc], a)) end
			for _, h in ipairs(M.HATS) do table.insert(out, wear_row("hat", h.hat, character.hats[h.hat], h)) end
			table.insert(out, take_off_row("acc", "Take off accessory", "Your accessories stay yours. Wear them again any time for free."))
			table.insert(out, take_off_row("hat", "Take off hat", "Go bareheaded for a while."))
			return out
		end,
		tip = "One accessory and one hat at a time. Anything you buy can be worn again for free.",
	},
	goldsmith = {
		title = "Meas Goldsmith", sub = "Gold (Meas), counted in G", keeper = "vendor_m",
		rows = function()
			return {
				{ label = "Buy 1 G of gold", icon = "icon_gold_chi", price = 30000, cur = "riel",
				  desc = "Gold is the safest savings in Cambodia. Clothes and big items can be paid in gold.",
				  buy = function()
					local ok, m = pay(30000, "riel"); if not ok then return false, m end
					S.gold = (S.gold or 0) + 1
					return true, "You bought 1 G of gold. You have " .. gold(S.gold) .. "."
				  end },
				{ label = "Sell 1 G of gold", icon = "icon_chi_bundle", price = 25000, cur = "riel", sell = true,
				  desc = "The goldsmith buys gold back for 25,000 riel per G.",
				  buy = function()
					if (S.gold or 0) < 1 then return false, "You don't have any gold." end
					S.gold = S.gold - 1; S.money = S.money + 25000
					return true, "Sold 1 G of gold for 25,000 riel."
				  end },
				{ label = "Smelt 5 Gold Nuggets into 1 G", icon = "icon_gold", price = 0, cur = "riel",
				  desc = "Bring raw nuggets from the forest's speckled rocks or Angkor Wat. You have " .. inv.count("gold") .. ".",
				  buy = function()
					if inv.count("gold") < 5 then return false, "You need 5 Gold Nuggets." end
					inv.remove("gold", 5); S.gold = (S.gold or 0) + 1
					return true, "The goldsmith melts your nuggets into 1 G of shiny gold!"
				  end },
			}
		end,
		tip = function() return "You have " .. gold(S.gold or 0) .. "." end,
	},
	livestock = {
		title = "Pou Chea's Livestock Pen", sub = "Farm animals", keeper = "vendor_m", tabs = { "Buy", "Sell" },
		rows = function(tab)
			local out = {}
			if tab == 2 then
				for i, a in ipairs(S.livestock or {}) do
					if i > 10 then break end
					local k = livestock.KINDS[a.kind]
					table.insert(out, { label = a.name .. " the " .. k.name:lower(), icon = k.skin .. "_0", tex = "game",
						price = livestock.value(a), cur = "riel", sell = true,
						desc = "Age " .. (a.age or 0) .. " days, fed " .. (a.fed_days or 0) .. " days" .. (k.grows and ". Pigs fetch more the longer you feed them." or "."),
						buy = function() return livestock.sell(i) end })
				end
				return out
			end
			for _, kind in ipairs(livestock.ORDER) do
				local k = livestock.KINDS[kind]
				local home = livestock.HOMES[k.home]
				table.insert(out, { label = k.name .. " (" .. k.khmer .. ")", icon = k.skin .. "_0", tex = "game", price = k.price, cur = "riel",
					desc = (k.product and ("Gives " .. items.get(k.product).name .. " every fed day") or "Grows more valuable every fed day")
						.. ". Lives in the " .. home.name:lower() .. " (" .. livestock.count(k.home) .. "/" .. home.cap .. ").",
					buy = function() return livestock.buy(kind) end })
			end
			table.insert(out, item_row("feed", 5))
			table.insert(out, item_row("hay", 5))
			table.insert(out, { label = "Fish Fry  x5", icon = "icon_fish_fry", price = livestock.FRY_PRICE * 5, cur = "riel",
				desc = "Released into your farm pond. Feed them for 7 days and net grown fish.",
				buy = function() return livestock.buy_fry(5) end })
			return out
		end,
		tip = "Chickens and ducks live in the coop, cows, goats and pigs in the cow house on your farm.",
	},
	nursery = {
		title = "Yeay Sok's Fruit Saplings", sub = "Plant on your farm", keeper = "yeay_sok",
		rows = function()
			local out = {}
			for _, k in ipairs(data.fruit_order) do table.insert(out, item_row("sapling_" .. k)) end
			return out
		end,
		tip = "Plant a sapling anywhere on your farm. It fruits every few days once grown, in every season.",
	},
}

function M.rows(id, tab)
	local v = M.list[id]
	if not v then return {} end
	return v.rows(tab or 1)
end

function M.tip(id)
	local t = M.list[id] and M.list[id].tip
	if type(t) == "function" then return t() end
	return t or ""
end

-- Buy row i. Returns ok, message, look_changed.
function M.buy(id, i, tab)
	local r = M.rows(id, tab)[i]
	if not r then return false end
	return r.buy()
end

function M.price_text(r)
	if r.owned then return r.wearing and "Wearing" or "Owned - wear" end
	if r.price == 0 then return "Free" end
	if r.cur == "gold" then return gold(r.price) end
	return (r.sell and "+" or "") .. data.riel(r.price)
end

function M.affordable(r)
	if r.sell or r.owned or r.price == 0 then return true end
	if r.cur == "gold" then return (S.gold or 0) >= r.price end
	return S.money >= r.price
end

return M
