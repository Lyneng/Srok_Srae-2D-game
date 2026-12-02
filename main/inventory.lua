-- Inventory: S.inv[1..SIZE] = { id = "wood", count = 12 } or nil. Slots 1..10 are the hotbar.
local items = require "main.items"
local S = require "main.state"

local M = { SIZE = 30, HOTBAR = 10 }

-- returns how many did NOT fit
function M.add(id, n)
	local max = items.get(id).stack or 99
	for i = 1, M.SIZE do
		local s = S.inv[i]
		if s and s.id == id and s.count < max then
			local k = math.min(n, max - s.count)
			s.count = s.count + k
			n = n - k
			if n == 0 then return 0 end
		end
	end
	for i = 1, M.SIZE do
		if not S.inv[i] then
			local k = math.min(n, max)
			S.inv[i] = { id = id, count = k }
			n = n - k
			if n == 0 then return 0 end
		end
	end
	return n
end

-- id may be "@group" (e.g. "@fish") to match any item of that group.
local function matches(s, id)
	if not s then return false end
	if id:sub(1, 1) == "@" then return items.get(s.id).group == id:sub(2) end
	return s.id == id
end

function M.count(id)
	local c = 0
	for i = 1, M.SIZE do
		local s = S.inv[i]
		if matches(s, id) then c = c + s.count end
	end
	return c
end

-- Removes n items. For a group, the cheapest items go first.
function M.remove(id, n)
	if M.count(id) < n then return false end
	local order = {}
	for i = M.SIZE, 1, -1 do order[#order + 1] = i end
	if id:sub(1, 1) == "@" then
		table.sort(order, function(a, b)
			local sa, sb = S.inv[a], S.inv[b]
			local pa = sa and (items.get(sa.id).sell or 0) or math.huge
			local pb = sb and (items.get(sb.id).sell or 0) or math.huge
			if pa ~= pb then return pa < pb end
			return a > b
		end)
	end
	for _, i in ipairs(order) do
		local s = S.inv[i]
		if matches(s, id) then
			local k = math.min(n, s.count)
			s.count = s.count - k
			n = n - k
			if s.count == 0 then S.inv[i] = nil end
			if n == 0 then return true end
		end
	end
	return true
end

function M.take_slot(i, n)
	local s = S.inv[i]
	if not s then return end
	s.count = s.count - (n or 1)
	if s.count <= 0 then S.inv[i] = nil end
end

function M.has_room_for(id, n)
	local max = items.get(id).stack or 99
	local room = 0
	for i = 1, M.SIZE do
		local s = S.inv[i]
		if not s then room = room + max
		elseif s.id == id then room = room + (max - s.count) end
		if room >= n then return true end
	end
	return false
end

function M.selected()
	local s = S.inv[S.hot]
	return s and s.id or nil
end

function M.swap(a, b)
	S.inv[a], S.inv[b] = S.inv[b], S.inv[a]
end

function M.can_craft(r)
	for id, n in pairs(r.needs) do
		if M.count(id) < n then return false end
	end
	return true
end

function M.craft(r, station)
	if r.station and r.station ~= station then
		local names = { workbench = "a workbench", kiln = "a clay kiln" }
		return false, "You need to use " .. (names[r.station] or r.station) .. " for that."
	end
	if not M.can_craft(r) then return false, "Missing materials." end
	if not M.has_room_for(r.out[1], r.out[2]) then return false, "Your bag is full." end
	for id, n in pairs(r.needs) do M.remove(id, n) end
	M.add(r.out[1], r.out[2])
	if M.on_craft then M.on_craft(r.out[1], r.out[2]) end   -- set by main/quests.lua (no require here: Defold rejects cycles)
	return true, "Crafted " .. (r.out[2] > 1 and (r.out[2] .. " x ") or "") .. items.get(r.out[1]).name .. "!"
end

return M
