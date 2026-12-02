-- Crafting recipes, in three tabs: tools, farm (things you place), goods (food and materials).
-- station = nil: craft anywhere with [C].  "workbench" / "kiln": press E on a placed one.
-- needs: item id -> count. "@fish" means any fish.
local M = {}

M.TABS = { { id = "tools", name = "Tools" }, { id = "farm", name = "Farm" }, { id = "goods", name = "Goods" } }
M.STATION_NAMES = { workbench = "a workbench", kiln = "a clay kiln" }

M.list = {
	-- tools
	{ cat = "tools", out = { "bamboo_rod", 1 },     needs = { bamboo = 3, fiber = 5 } },
	{ cat = "tools", out = { "sickle", 1 },         needs = { wood = 3, copper_bar = 1 },              station = "workbench" },
	{ cat = "tools", out = { "copper_axe", 1 },     needs = { wood = 5, copper_bar = 3 },              station = "workbench" },
	{ cat = "tools", out = { "copper_pickaxe", 1 }, needs = { wood = 5, copper_bar = 3 },              station = "workbench" },
	{ cat = "tools", out = { "copper_hoe", 1 },     needs = { wood = 5, copper_bar = 3 },              station = "workbench" },
	{ cat = "tools", out = { "copper_can", 1 },     needs = { copper_bar = 4, clay = 2 },              station = "workbench" },
	{ cat = "tools", out = { "copper_rod", 1 },     needs = { bamboo = 5, copper_bar = 2, fiber = 5 }, station = "workbench" },
	-- farm
	{ cat = "farm",  out = { "workbench", 1 },        needs = { wood = 20 } },
	{ cat = "farm",  out = { "fence", 5 },            needs = { wood = 5 } },
	{ cat = "farm",  out = { "kiln", 1 },             needs = { stone = 20, clay = 10 },             station = "workbench" },
	{ cat = "farm",  out = { "scarecrow", 1 },        needs = { wood = 10, fiber = 10, krama = 1 },  station = "workbench" },
	{ cat = "farm",  out = { "bamboo_sprinkler", 1 }, needs = { bamboo = 6, clay = 2 },              station = "workbench" },
	{ cat = "farm",  out = { "water_jar", 1 },        needs = { clay = 8 },                          station = "workbench" },
	{ cat = "farm",  out = { "fish_trap", 1 },        needs = { bamboo = 8, fiber = 5 },             station = "workbench" },
	-- goods
	{ cat = "goods", out = { "palm_sugar", 1 },   needs = { palm_juice = 3, wood = 1 } },
	{ cat = "goods", out = { "ak_ambok", 2 },     needs = { rice = 2, palm_sugar = 1 } },
	{ cat = "goods", out = { "copper_bar", 1 },   needs = { copper = 3, wood = 2 },              station = "kiln" },
	{ cat = "goods", out = { "grilled_fish", 1 }, needs = { ["@fish"] = 1, wood = 1 },           station = "kiln" },
	{ cat = "goods", out = { "fish_amok", 1 },    needs = { ["@fish"] = 1, lemongrass = 2 },     station = "kiln" },
}

-- All recipes in a tab (recipes for other stations are shown too, greyed out, so players can discover them).
function M.in_tab(tab)
	local out = {}
	for _, r in ipairs(M.list) do
		if r.cat == tab then table.insert(out, r) end
	end
	return out
end

-- Can this recipe be made where you are standing? (station nil = by hand)
function M.usable(r, station)
	return r.station == nil or r.station == station
end

-- Default tab when a station's menu opens.
function M.default_tab(station)
	if station == "kiln" then return "goods" end
	return "tools"
end

return M
