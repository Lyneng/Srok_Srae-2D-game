-- Quest + dialogue engine. Content lives in main/story.lua.
-- State: S.quests = { active = { [id] = { counts = { [goal_i] = n } } }, done = { [id] = true } }
-- Messages for the player are pushed to S.notices; the HUD shows them as toasts.
local story = require "main.story"
local items = require "main.items"
local data = require "main.data"
local S = require "main.state"

local M = {}

local inventory = require "main.inventory"
local function inv() return inventory end
local function notice(text) S.notices = S.notices or {}; table.insert(S.notices, text) end

inventory.on_craft = function(id, n) M.event("craft", id, n) end

function M.def(id) return story.quests[id] end
function M.npc_name(id) return id == "player" and (S.player and S.player.name or "You") or story.npcs[id].name end

local function Q() S.quests = S.quests or { active = {}, done = {} }; return S.quests end

function M.new_game()
	S.quests = { active = {}, done = {} }
end

-- Old saves (from before the story existed) already have their tools: mark the chapter as done.
function M.skip_story()
	S.quests = { active = {}, done = {} }
	for _, id in ipairs(story.order) do
		if story.quests[id].main then S.quests.done[id] = true end
	end
end

-- Festival quests (q.festival) can be done once a year: done[id] holds the year they were last finished.
function M.is_done(id)
	local d = Q().done[id]
	if story.quests[id] and story.quests[id].festival then return d == S.year end
	return d == true or (type(d) == "number")
end
function M.is_active(id) return Q().active[id] ~= nil end

function M.start(id)
	local q = story.quests[id]
	if not q or M.is_active(id) or M.is_done(id) then return end
	Q().active[id] = { counts = {} }
	if id ~= "intro" then notice("New quest: " .. q.title) end
end

-- ---------------------------------------------------------------- goals
-- Returns have, need for goal i of quest id. talking_to: the NPC being talked to (talk goals).
function M.goal_state(id, i, talking_to)
	local q, g = story.quests[id], story.quests[id].goals[i]
	local st = Q().active[id]
	if g.type == "have" then return inv().count(g.item), g.n
	elseif g.type == "money" then return S.money, g.n
	elseif g.type == "talk" then return (talking_to == g.npc) and 1 or 0, 1
	else return (st and st.counts[i] or 0), g.n end
end

function M.goal_text(id, i)
	local g = story.quests[id].goals[i]
	local have, need = M.goal_state(id, i)
	if g.type == "talk" then return g.text end
	if g.type == "money" then return g.text .. "  (" .. data.riel(math.min(have, need)) .. ")" end
	return g.text .. "  (" .. math.min(have, need) .. "/" .. need .. ")"
end

function M.ready(id, talking_to)
	local q = story.quests[id]
	for i = 1, #q.goals do
		local have, need = M.goal_state(id, i, talking_to)
		if have < need then return false end
	end
	return true
end

-- Something happened in the world: "plant", "harvest", "catch", "craft" (what = crop/fish/item id).
function M.event(kind, what, n)
	n = n or 1
	for id, st in pairs(Q().active) do
		local q = story.quests[id]
		for i, g in ipairs(q.goals) do
			if g.type == kind and (g.item == nil or g.item == what) then
				local before = st.counts[i] or 0
				st.counts[i] = math.min(g.n, before + n)
				if st.counts[i] ~= before then
					notice(q.title .. ": " .. M.goal_text(id, i))
					if M.ready(id) then notice("Talk to " .. M.npc_name(q.turnin) .. " to finish \"" .. q.title .. "\".") end
				end
			end
		end
	end
end

-- ---------------------------------------------------------------- finishing
local function give_reward(q)
	local r = q.reward or {}
	local got = {}
	for _, it in ipairs(r.items or {}) do
		local left = inv().add(it[1], it[2])
		local name = items.get(it[1]).name
		table.insert(got, (it[2] > 1 and (it[2] .. " ") or "") .. name)
		if left > 0 then notice("Your bag is full! " .. left .. " " .. name .. " fell on the ground and was lost.") end
	end
	if r.money then S.money = S.money + r.money; table.insert(got, data.riel(r.money)) end
	if r.gold then S.gold = (S.gold or 0) + r.gold; table.insert(got, r.gold .. " G") end
	if r.max_energy then
		S.max_energy = S.max_energy + r.max_energy
		S.energy = S.max_energy
		table.insert(got, "+" .. r.max_energy .. " max energy")
	end
	if #got > 0 then notice("Received: " .. table.concat(got, ", ")) end
end

function M.finish(id)
	local q = story.quests[id]
	if not M.is_active(id) then return end
	if q.consume then
		for _, g in ipairs(q.goals) do
			if g.type == "have" then inv().remove(g.item, g.n) end
		end
	end
	Q().active[id] = nil
	Q().done[id] = q.festival and S.year or true
	if id ~= "intro" then notice("Quest complete: " .. q.title) end
	give_reward(q)
	if q.next then M.start(q.next) end
end

-- ---------------------------------------------------------------- NPC helpers
local function side_available(npc)
	for _, id in ipairs(story.order) do
		local q = story.quests[id]
		local fest = q.festival and data.festival_on(S.season, S.day)
		if not q.main and q.giver == npc and not M.is_active(id) and not M.is_done(id)
			and (q.requires == nil or M.is_done(q.requires))
			and (q.festival == nil or (fest and fest.id == q.festival)) then
			return id
		end
	end
end

-- "turnin" (?) when a quest can be finished with this NPC, "quest" (!) when they have something new.
function M.marker(npc)
	for id, _ in pairs(Q().active) do
		local q = story.quests[id]
		if q.turnin == npc and M.ready(id, npc) then return "turnin" end
	end
	if side_available(npc) then return "quest" end
	return nil
end

-- The main-story quest that's active (or any active quest), for the HUD tracker.
function M.tracked()
	local first
	for _, id in ipairs(story.order) do
		if M.is_active(id) then
			if story.quests[id].main then return id end
			first = first or id
		end
	end
	return first
end

function M.active_list()
	local out = {}
	for _, id in ipairs(story.order) do if M.is_active(id) then table.insert(out, id) end end
	return out
end

function M.count_done()
	local n, total = 0, 0
	for _, id in ipairs(story.order) do
		total = total + 1
		if M.is_done(id) then n = n + 1 end
	end
	return n, total
end

-- ---------------------------------------------------------------- conversations
-- A conversation for the HUD: { npc, pages = { {who, mood, text} }, choices = { {text, pages, menu, accept} }, on_end, on_choice }
local function fill(text)
	local name = S.player and S.player.name or "friend"
	return (text:gsub("{name}", name))
end

local function copy_pages(list, into)
	into = into or {}
	for _, pg in ipairs(list or {}) do table.insert(into, { pg[1], pg[2], fill(pg[3]) }) end
	return into
end
M.copy_pages = copy_pages

function M.talk(npc)
	local conv = { npc = npc, pages = {} }

	-- 1. a quest to hand in here
	for _, id in ipairs(story.order) do
		local q = story.quests[id]
		if M.is_active(id) and q.turnin == npc and M.ready(id, npc) then
			copy_pages(q.done, conv.pages)
			local nxt = q.next and story.quests[q.next]
			if nxt and nxt.start and nxt.giver == npc then copy_pages(nxt.start, conv.pages) end
			conv.on_end = function() M.finish(id) end
			return conv
		end
	end

	-- 2. a side quest this NPC can offer
	local side = side_available(npc)
	if side then
		local q = story.quests[side]
		copy_pages(q.start, conv.pages)
		conv.choices = {
			{ text = "I'll do it!", accept = side, pages = { { npc, "happy", "Wonderful! Thank you, " .. fill("{name}") .. "." } } },
			{ text = "Maybe later.", pages = { { npc, "neutral", "No problem. Come back if you change your mind." } } },
		}
		return conv
	end

	-- 3. an active quest they care about
	for _, id in ipairs(story.order) do
		local q = story.quests[id]
		if M.is_active(id) and q.giver == npc and q.progress then
			copy_pages(q.progress, conv.pages)
			return conv
		end
	end

	-- 4. small talk
	local lines = story.idle[npc]
	if lines and #lines > 0 then copy_pages(lines[math.random(#lines)], conv.pages) end
	if story.idle_choices[npc] then
		conv.choices = {}
		for _, c in ipairs(story.idle_choices[npc]) do
			table.insert(conv.choices, { text = c.text, menu = c.menu, pages = c.pages and copy_pages(c.pages) or nil })
		end
	end
	return conv
end

-- Called by the HUD when the player picks a choice.
function M.choose(conv, choice)
	if choice.accept then M.start(choice.accept) end
end

return M
