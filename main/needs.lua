-- Player needs (v0.10): health, hunger and thirst, all 0..100 (100 = healthy / full / not thirsty).
-- Pure Lua so it can be tested headless. game.script calls tick() once per in-game minute.
--
--   hunger  drops ~70 a day, thirst ~105 a day (twice as fast while sprinting).
--   At 0 hunger or 0 thirst you lose health; well fed and watered, health slowly comes back.
--   Health 0 = you collapse (like passing out) and wake up at home.
local S = require "main.state"
local items = require "main.items"

local M = {}

M.HUNGER_PER_MIN = 0.06
M.THIRST_PER_MIN = 0.09
M.HURT_PER_MIN = 0.15        -- health lost per minute while starving or parched
M.HEAL_PER_MIN = 0.04        -- health regained per minute when hunger and thirst are both above 50
M.SPRINT_COST = 2            -- needs drain this many times faster while sprinting

local function clamp(v) return math.max(0, math.min(100, v)) end

local function fix()
	S.health = S.health or 100; S.hunger = S.hunger or 100; S.thirst = S.thirst or 100
end

-- Advance one in-game minute. Returns a list of warning strings (crossing thresholds) and true if you collapsed.
function M.tick(sprinting)
	fix()
	local k = sprinting and M.SPRINT_COST or 1
	local warn = {}
	local h0, t0 = S.hunger, S.thirst
	S.hunger = clamp(S.hunger - M.HUNGER_PER_MIN * k)
	S.thirst = clamp(S.thirst - M.THIRST_PER_MIN * k)
	if h0 > 25 and S.hunger <= 25 then table.insert(warn, "Your stomach growls. Time to eat something! [F]") end
	if t0 > 25 and S.thirst <= 25 then table.insert(warn, "Your mouth is dry. Drink something, or press E facing water.") end
	if h0 > 0 and S.hunger <= 0 then table.insert(warn, "You're starving! You're losing health.") end
	if t0 > 0 and S.thirst <= 0 then table.insert(warn, "You're parched! You're losing health.") end
	if S.hunger <= 0 or S.thirst <= 0 then
		S.health = clamp(S.health - M.HURT_PER_MIN * ((S.hunger <= 0 and S.thirst <= 0) and 2 or 1))
	elseif S.hunger > 50 and S.thirst > 50 then
		S.health = clamp(S.health + M.HEAL_PER_MIN)
	end
	return warn, S.health <= 0
end

-- What an item does when eaten or drunk: energy, hunger, thirst, health (missing fields = 0).
-- Food without explicit numbers fills hunger by its energy value.
function M.effects(id)
	local it = items.get(id)
	local hunger = it.hunger
	if hunger == nil then hunger = (it.type == "food" and not it.drink) and math.max(5, it.energy or 0) or 0 end
	return { energy = it.energy or 0, hunger = hunger, thirst = it.thirst or 0, health = it.health or 0 }
end

-- Can eating this do anything right now?
function M.wants(id)
	fix()
	local e = M.effects(id)
	return (e.energy > 0 and S.energy < S.max_energy) or (e.hunger > 0 and S.hunger < 99)
		or (e.thirst > 0 and S.thirst < 99) or (e.health > 0 and S.health < 99)
end

-- Apply an item's effects (the caller removes it from the bag). Returns a message.
function M.consume(id)
	fix()
	local it, e = items.get(id), M.effects(id)
	S.energy = math.min(S.max_energy, S.energy + e.energy)
	S.hunger = clamp(S.hunger + e.hunger)
	S.thirst = clamp(S.thirst + e.thirst)
	S.health = clamp(S.health + e.health)
	local parts = {}
	if e.energy > 0 then table.insert(parts, "+" .. e.energy .. " energy") end
	if e.hunger > 0 then table.insert(parts, "+" .. e.hunger .. " food") end
	if e.thirst > 0 then table.insert(parts, "+" .. e.thirst .. " drink") end
	if e.health > 0 then table.insert(parts, "+" .. e.health .. " health") end
	return "You " .. ((it.drink or (e.thirst > 0 and e.hunger == 0)) and "drink" or "eat") .. " the " .. it.name .. ". " .. table.concat(parts, ", ")
end

-- Drink from the river, a pond or a well (E facing water).
function M.drink_water()
	fix()
	if S.thirst >= 99 then return "You're not thirsty." end
	S.thirst = clamp(S.thirst + 30)
	return "You drink some cool water. +30 drink"
end

-- Overnight: you get a little hungry and thirsty; sleep heals if you went to bed fed.
function M.overnight(passed_out)
	fix()
	S.hunger = clamp(S.hunger - 12)
	S.thirst = clamp(S.thirst - 15)
	if S.hunger > 20 and S.thirst > 20 then S.health = clamp(S.health + 40) end
	if passed_out then   -- whoever carried you home also gave you rice and water
		S.health = math.max(S.health, 40)
		S.hunger = math.max(S.hunger, 35); S.thirst = math.max(S.thirst, 35)
	end
	S.health = math.max(S.health, 10)   -- you always wake up able to walk
end

return M
