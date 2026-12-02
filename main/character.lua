-- Character look: options shown in the creator, and how a look maps onto the layered player sprites.
-- Modular body parts (v0.12), bottom to top: shadow, legs, pants, boots, torso, arms, sleeves, head, eyes, hair, acc, hat.
-- Each part is its own sprite with its own styles; arms, sleeves, legs and boots swing on their own while walking.
-- Tinted layers are drawn in greys in the atlas and multiplied by the chosen colour at runtime.
local M = {}

M.LAYERS = { "shadow", "legs", "pants", "boots", "torso", "arms", "sleeves", "head", "eyes", "hair", "acc", "hat" }

local function c(r, g, b) return { r / 255, g / 255, b / 255 } end

M.skins = {
	{ name = "Fair", col = c(244, 208, 170) }, { name = "Light", col = c(228, 180, 136) },
	{ name = "Golden", col = c(206, 150, 104) }, { name = "Brown", col = c(170, 112, 76) },
	{ name = "Deep", col = c(124, 80, 56) },
}
M.hair_styles = { "Short", "Spiky", "Long", "Bun", "Ponytail", "Bald" }
M.hair_colors = {
	{ name = "Black", col = c(40, 34, 34) }, { name = "Dark brown", col = c(84, 52, 36) },
	{ name = "Chestnut", col = c(140, 76, 44) }, { name = "Grey", col = c(150, 150, 156) },
	{ name = "Henna", col = c(170, 56, 40) }, { name = "Indigo", col = c(60, 64, 130) },
}
M.shirt_styles = { "T-shirt", "Collar shirt", "Striped", "Long sleeve" }
M.pants_styles = { "Long pants", "Shorts", "Sampot" }
M.cloth_colors = {
	{ name = "River blue", col = c(64, 118, 182) }, { name = "Krama red", col = c(200, 52, 56) },
	{ name = "Saffron", col = c(240, 160, 50) }, { name = "Lotus pink", col = c(232, 120, 160) },
	{ name = "Rice green", col = c(96, 160, 80) }, { name = "Teal", col = c(56, 150, 146) },
	{ name = "Purple silk", col = c(122, 82, 168) }, { name = "White", col = c(240, 240, 236) },
	{ name = "Charcoal", col = c(56, 56, 66) }, { name = "Earth", col = c(140, 100, 64) },
}
M.heads = { "Round", "Oval", "Square" }
M.eyes = { "Dots", "Wide", "Happy" }
M.shoes = { "Boots", "Sandals", "Barefoot" }
M.hats = { "None", "Straw hat", "Krama wrap", "Flower" }
-- Accessories (v0.11, bought at Sreypov's shop in Phsar). look.acc: 1 = none.
M.accessories = { "None", "Sunglasses", "Gold necklace", "Krama scarf", "Jasmine garland", "Bamboo backpack" }

-- Rows shown in the creator: key in the look table, label, option list, and how to name an option.
M.rows = {
	{ key = "skin", label = "Skin", list = M.skins },
	{ key = "head", label = "Head", list = M.heads },
	{ key = "eyes", label = "Eyes", list = M.eyes },
	{ key = "hair", label = "Hair", list = M.hair_styles },
	{ key = "hair_color", label = "Hair colour", list = M.hair_colors },
	{ key = "shirt", label = "Shirt", list = M.shirt_styles },
	{ key = "shirt_color", label = "Shirt colour", list = M.cloth_colors },
	{ key = "pants", label = "Pants", list = M.pants_styles },
	{ key = "pants_color", label = "Pants colour", list = M.cloth_colors },
	{ key = "shoes", label = "Shoes", list = M.shoes },
	{ key = "hat", label = "Hat", list = M.hats },
}

function M.option_name(row, i)
	local v = row.list[i]
	return type(v) == "table" and v.name or v
end

M.NAME_MAX = 12

function M.default()
	return { name = "Dara", skin = 3, hair = 1, hair_color = 1, shirt = 1, shirt_color = 1,
		pants = 1, pants_color = 9, hat = 2, head = 1, eyes = 1, shoes = 1 }
end

local NAMES = { "Dara", "Sophea", "Vanna", "Bopha", "Sokha", "Rithy", "Chanthy", "Visal", "Kosal", "Sreymom", "Piseth", "Malis" }

function M.random(keep_name)
	local look = { name = keep_name or NAMES[math.random(#NAMES)] }
	for _, row in ipairs(M.rows) do look[row.key] = math.random(#row.list) end
	return look
end

-- Make sure a loaded/edited look has every field in range.
function M.sanitize(look)
	local d = M.default()
	look = look or {}
	local out = { name = (type(look.name) == "string" and look.name ~= "") and look.name or d.name }
	for _, row in ipairs(M.rows) do
		local v = tonumber(look[row.key]) or d[row.key]
		if v < 1 or v > #row.list then v = d[row.key] end
		out[row.key] = math.floor(v)
	end
	local acc = tonumber(look.acc) or 1
	out.acc = (acc >= 1 and acc <= #M.accessories) and math.floor(acc) or 1
	return out
end

-- Style number for a sprite layer, or nil if the layer is hidden for this look.
function M.layer_style(look, layer)
	if layer == "hair" then
		if look.hair > 5 then return nil end   -- Bald
		return look.hair
	elseif layer == "hat" then
		if look.hat == 1 then return nil end
		return look.hat - 1
	elseif layer == "acc" then
		if not look.acc or look.acc <= 1 then return nil end
		return look.acc - 1
	elseif layer == "torso" or layer == "sleeves" then return look.shirt
	elseif layer == "pants" then return look.pants
	elseif layer == "head" then return look.head or 1
	elseif layer == "eyes" then return look.eyes or 1
	elseif layer == "boots" then
		local sh = look.shoes or 1
		if sh >= 3 then return nil end   -- Barefoot
		return sh
	end
	return 1
end

-- RGB tint {r,g,b} (0..1) for a part; untinted parts return white.
function M.layer_tint(look, layer)
	if layer == "legs" or layer == "arms" or layer == "head" then return M.skins[look.skin].col
	elseif layer == "hair" then return M.hair_colors[look.hair_color].col
	elseif layer == "torso" or layer == "sleeves" then return M.cloth_colors[look.shirt_color].col
	elseif layer == "pants" then return M.cloth_colors[look.pants_color].col
	end
	return { 1, 1, 1 }
end

return M
