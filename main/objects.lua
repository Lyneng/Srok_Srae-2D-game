-- World object types. Natural ones are placed by the "objects" layer of each zone tilemap;
-- placeable ones come from items with place = "<type>".
--   anim  = sprite in game.atlas      h     = sprite height in pixels (for positioning)
--   tool  = tool needed ("any" = anything)   hp = hits needed
--   block = blocks walking            drops = { { item, min, max, chance } }
--   item  = item you get back when you pick it up (placeables)
local M = {}

M.types = {
	tree        = { anim = "obj_tree", h = 48, tool = "axe", hp = 4, block = true, respawn = true, regrow = true,
	                leaves = "stump", drops = { { "wood", 4, 6 }, { "fiber", 0, 1 } } },
	sugar_palm  = { anim = "obj_palm", h = 80, tool = "knife", hp = 0, block = true, tap = true },
	bamboo      = { anim = "obj_bamboo", h = 40, tool = "axe", hp = 2, block = true, respawn = true,
	                drops = { { "bamboo", 2, 3 } } },
	rock        = { anim = "obj_rock", h = 16, tool = "pickaxe", hp = 3, block = true, respawn = true,
	                drops = { { "stone", 2, 4 } } },
	copper_rock = { anim = "obj_copper_rock", h = 16, tool = "pickaxe", hp = 4, block = true, respawn = true,
	                drops = { { "stone", 1, 2 }, { "copper", 1, 2 } } },
	clay        = { anim = "obj_clay", h = 16, tool = "hoe", hp = 1, block = false, respawn = true,
	                drops = { { "clay", 1, 3 } } },
	weeds       = { anim = "obj_weeds", h = 16, tool = "any", hp = 1, block = false, respawn = true,
	                drops = { { "fiber", 1, 2 } } },
	-- v0.8: forage + gold ore
	flowers     = { anim = "obj_flowers", h = 16, tool = "any", hp = 1, block = false, respawn = true, forage = true,
	                drops = { { "rumduol", 1, 2 }, { "fiber", 0, 1 } } },
	mushroom    = { anim = "obj_mushroom", h = 16, tool = "any", hp = 1, block = false, respawn = true, forage = true,
	                drops = { { "mushroom", 1, 2 } } },
	gold_rock   = { anim = "obj_gold_rock", h = 16, tool = "pickaxe", hp = 6, block = true, respawn = true,
	                drops = { { "stone", 1, 3 }, { "gold", 1, 2 } } },
	-- v0.9: more things to chop and break. Chopped trees leave a stump behind.
	teak        = { anim = "obj_teak", h = 48, tool = "axe", hp = 6, block = true, respawn = true, regrow = true,
	                leaves = "stump", drops = { { "wood", 6, 9 }, { "fiber", 0, 2 } } },
	sapling     = { anim = "obj_sapling", h = 24, tool = "axe", hp = 1, block = true, respawn = true, regrow = true,
	                drops = { { "wood", 1, 2 }, { "fiber", 1, 1 } } },
	stump       = { anim = "obj_stump", h = 16, tool = "axe", hp = 3, block = true, respawn = true,
	                drops = { { "wood", 2, 4 } } },
	log         = { anim = "obj_log", h = 16, tool = "axe", hp = 5, block = true, respawn = true,
	                drops = { { "wood", 6, 10 } } },
	bush        = { anim = "obj_bush", h = 16, tool = "axe", hp = 2, block = true, respawn = true, regrow = true,
	                drops = { { "fiber", 2, 3 }, { "wood", 0, 1 } } },
	boulder     = { anim = "obj_boulder", h = 16, tool = "pickaxe", hp = 8, block = true, respawn = true,
	                drops = { { "stone", 6, 10 }, { "copper", 0, 1 } } },
	twig        = { anim = "obj_twig", h = 16, tool = "any", hp = 1, block = false, respawn = true, regrow = true,
	                drops = { { "wood", 1, 2 } } },
	pebble      = { anim = "obj_pebble", h = 16, tool = "pickaxe", hp = 1, block = false, respawn = true, regrow = true,
	                drops = { { "stone", 1, 2 } } },

	workbench   = { anim = "obj_workbench", h = 24, tool = "any", hp = 1, block = true, item = "workbench", station = "workbench" },
	fence       = { anim = "obj_fence", h = 24, tool = "any", hp = 1, block = true, item = "fence" },
	scarecrow   = { anim = "obj_scarecrow", h = 32, tool = "any", hp = 1, block = true, item = "scarecrow", scare = 4 },
	sprinkler   = { anim = "obj_sprinkler", h = 16, tool = "any", hp = 1, block = true, item = "bamboo_sprinkler", sprinkler = true },
	water_jar   = { anim = "obj_jar", h = 24, tool = "any", hp = 1, block = true, item = "water_jar", water = true },
	kiln        = { anim = "obj_kiln", h = 24, tool = "any", hp = 1, block = true, item = "kiln", station = "kiln" },
	fish_trap   = { anim = "obj_trap", h = 16, tool = "any", hp = 1, block = true, item = "fish_trap", trap = true, on_water = true },
}

-- v0.10 fruit trees (planted from saplings on the farm). o.age = days since planting, o.ripe = fruit hanging.
local data = require "main.data"
for kind, _ in pairs(data.fruit_trees) do
	M.types["fruit_" .. kind] = { anim = "ftree_" .. kind .. "_0", h = 24, tool = "axe", hp = 8, block = true, fruit = kind,
		drops = { { "wood", 3, 6 } } }
end

function M.stage(o)
	local def = M.types[o.type]
	local f = data.fruit_trees[def.fruit]
	local age = o.age or 0
	if age < math.ceil(f.grow * 0.4) then return 0 end
	if age < f.grow then return 1 end
	return o.ripe and 3 or 2
end

-- sprite height in pixels (fruit trees grow)
function M.height(o)
	local def = M.types[o.type]
	if def.fruit then return ({ [0] = 24, 40, 48, 48 })[M.stage(o)] end
	return def.h
end

function M.anim(o)
	local def = M.types[o.type]
	if def.fruit then return "ftree_" .. def.fruit .. "_" .. M.stage(o) end
	if def.tap and o.tapped then return "obj_palm_tapped" end
	if def.trap and (o.catch or 0) > 0 then return "obj_trap_full" end
	return def.anim
end

return M
