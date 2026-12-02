-- Shared game state. game.script writes it, hud.gui_script reads it ([script] shared_state = 1).
-- v3: three save slots ("slot1".."slot3") plus a "meta" file remembering the last slot played.
local data = require "main.data"
local character = require "main.character"

local M = {}
local SAVE_VERSION = 3
M.SLOTS = 3

local function file(name) return sys.get_save_file("srok_srae", name) end

function M.new_game()
	M.year, M.season, M.day = 1, 1, 1
	M.minutes = 6 * 60            -- 6:00 AM; the day ends at 26*60 (2:00 AM)
	M.money = data.START_MONEY
	M.energy, M.max_energy = 100, 100
	M.water, M.max_water = 20, 20
	M.hot = 1                     -- selected hotbar slot (1..10)
	M.inv = {}                    -- you arrive with nothing; Grandpa hands out the tools (main/story.lua)
	M.shipped = {}                -- item id -> count, paid next morning
	M.plots = {}                  -- farm only: ["x,y"] = { x, y, wet, crop = { id, age, dead } }
	M.objects = {}                -- [zone]["x,y"] = { type, hp, tapped, juice, catch }
	M.visited = { farm = true }
	M.raining = false
	M.rain_chance = nil           -- set by the Royal Ploughing Ceremony
	M.blessed = false             -- Pchum Ben blessing
	M.done = {}                   -- once-per-year festival actions
	M.demand = nil                -- item Yeay Sok pays +50% for today
	M.fish_log = {}               -- fish id -> biggest catch in cm
	M.quests = { active = {}, done = {} }   -- see main/quests.lua
	M.pets = {}                   -- { skin, kind, name, love, petted } bought at Lina's Pet Corner (main/animals.lua)
	M.pet_follow = nil            -- index into pets of the one walking with you
	M.health, M.hunger, M.thirst = 100, 100, 100   -- v0.10 needs: hunger/thirst 100 = full, 0 = starving/parched
	M.gold = 0                    -- gold currency, in chi (Meas)
	M.livestock = {}              -- { kind, name, age, fed, love, product } (main/livestock.lua)
	M.pond_fish = nil             -- fish fry growing in the farm pond: { n, days, fed }
	M.feed_stock = { coop = 0, barn = 0, pond = 0 }   -- feed in the troughs (one unit per animal per day)
	M.livestock_box = { coop = {}, barn = {} }       -- products waiting to be collected: item id -> n
	M.outfits = {}                -- outfit id -> true (bought at the clothes shop)
	M.props = nil                 -- world-props version of this save (8 = has the v0.8 forage + gold rocks)
	M.player = M.player or character.default()
	M.zone = "farm"
	M.px, M.py = 0, 0
	M.played = 0                  -- days played (shown on the slot card)
	-- runtime only (not saved)
	M.menu = nil                  -- nil | "inventory" | "craft" | "shop" | "petshop" | "map" | "quests" | "dialogue" | "pause"
	M.craft_station = nil
	M.craft_tab = "tools"
	M.shop_tab = "buy"
	M.fishing = nil               -- { phase = "wait" | "bite" | "reel" | "caught", ... } while fishing
	M.dialog = nil                -- the open conversation (S.menu == "dialogue")
	M.notices = {}                -- quest messages waiting to be shown as toasts
	M.wild_petted = {}            -- wild animals already petted today
	M.pet_tab = "buy"             -- pet shop tab: "buy" | "mine"
	M.vendor = nil                -- open shop id while S.menu == "vendor" (main/vendors.lua)
	M.sprinting = false
	M.target = nil                -- what the selection arrow points at: { label, x, y } (world pixels)
end

M.screen = "title"                -- "title" | "slots" | "create" | "play"
M.slot = nil                      -- slot number being played
M.slot_mode = "load"              -- "load" | "new" (what the slot screen is picking for)
M.new_game()

local SAVE_KEYS = { "year", "season", "day", "minutes", "money", "energy", "max_energy", "water", "max_water", "hot",
	"inv", "shipped", "plots", "objects", "visited", "raining", "rain_chance", "blessed", "done", "player",
	"zone", "px", "py", "played", "demand", "fish_log", "quests", "pets", "pet_follow", "props",
	"health", "hunger", "thirst", "gold", "livestock", "pond_fish", "feed_stock", "outfits", "livestock_box" }

function M.save(slot)
	slot = slot or M.slot
	if not slot then return false end
	local t = { version = SAVE_VERSION, saved_at = os.time() }
	for _, k in ipairs(SAVE_KEYS) do t[k] = M[k] end
	local ok = sys.save(file("slot" .. slot), t)
	if ok then sys.save(file("meta"), { last = slot }) end
	return ok
end

-- Read a slot without applying it (for the slot cards). Returns nil when empty or from an old version.
function M.peek(slot)
	local t = sys.load(file("slot" .. slot))
	if not t or t.version ~= SAVE_VERSION then return nil end
	return t
end

function M.load(slot)
	local t = M.peek(slot)
	if not t then return false end
	M.new_game()
	for _, k in ipairs(SAVE_KEYS) do
		if t[k] ~= nil then M[k] = t[k] end
	end
	M.player = character.sanitize(M.player)
	if t.quests == nil then M.quests = nil end   -- pre-story save: game.script skips the story chapter
	M.slot = slot
	M.menu = nil
	sys.save(file("meta"), { last = slot })
	return true
end

function M.delete(slot)
	sys.save(file("slot" .. slot), { version = 0 })
end

-- Last slot played, if it still holds a save.
function M.last_slot()
	local t = sys.load(file("meta"))
	if t and t.last and M.peek(t.last) then return t.last end
	return nil
end

return M
