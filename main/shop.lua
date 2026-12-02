-- Yeay Sok's market stall (Village). Buy seeds and goods, or sell from your bag for cash on the spot.
-- Each morning she wants one item and pays +50% for it (S.demand).
local data = require "main.data"
local items = require "main.items"
local inv = require "main.inventory"
local fishing = require "main.fishing"
local S = require "main.state"

local M = {}
M.DEMAND_BONUS = 1.5

function M.items()
	local list = {}
	for _, id in ipairs(data.seeds_for_season(S.season)) do
		table.insert(list, { id = "seed_" .. id, price = data.crops[id].seed })
	end
	table.insert(list, { id = "ak_ambok", price = items.get("ak_ambok").price })
	table.insert(list, { id = "krama", price = items.get("krama").price })
	return list
end

function M.buy(i)
	local it = M.items()[i]
	if not it then return false, nil end
	if S.money < it.price then return false, "Not enough riel." end
	if not inv.has_room_for(it.id, 1) then return false, "Your bag is full." end
	S.money = S.money - it.price
	inv.add(it.id, 1)
	return true, "Bought " .. items.get(it.id).name .. "."
end

-- ---------------------------------------------------------------- selling
-- Pick tomorrow's wanted item: a crop of this season or a fish.
function M.roll_demand()
	local pool = {}
	for _, id in ipairs(data.seeds_for_season(S.season)) do table.insert(pool, id) end
	for _, f in ipairs(fishing.fish) do if not f.legend then table.insert(pool, f.id) end end
	S.demand = pool[math.random(#pool)]
end

function M.price(id)
	local base = items.get(id).sell or 0
	if id == S.demand then return math.floor(base * M.DEMAND_BONUS) end
	return base
end

local function sellable(id)
	local it = items.get(id)
	return it.sell and it.sell > 0 and it.type ~= "tool"
end

-- Everything in your bag Yeay Sok will buy, one row per item id (in bag order).
function M.sell_list()
	local list, seen = {}, {}
	for i = 1, inv.SIZE do
		local s = S.inv[i]
		if s and sellable(s.id) then
			if not seen[s.id] then
				seen[s.id] = { id = s.id, count = 0, price = M.price(s.id) }
				table.insert(list, seen[s.id])
			end
			seen[s.id].count = seen[s.id].count + s.count
		end
	end
	return list
end

function M.sell(id, n)
	if not sellable(id) then return false, "Yeay Sok doesn't buy that." end
	n = math.min(n or 1, inv.count(id))
	if n <= 0 then return false, nil end
	local price = M.price(id)
	inv.remove(id, n)
	S.money = S.money + price * n
	return true, "Sold " .. n .. " " .. items.get(id).name .. " for " .. data.riel(price * n) .. "."
end

-- Sell every crop and fish in the bag.
function M.sell_harvest()
	local total, count = 0, 0
	for _, row in ipairs(M.sell_list()) do
		local t = items.get(row.id).type
		if t == "crop" or t == "fish" then
			total = total + row.price * row.count
			count = count + row.count
			inv.remove(row.id, row.count)
		end
	end
	if count == 0 then return false, "You have no crops or fish to sell." end
	S.money = S.money + total
	return true, "Sold " .. count .. " crops and fish for " .. data.riel(total) .. "."
end

return M
