-- Fishing at the Tonle Sap: which fish bite, and the reeling mini-game.
-- Pure Lua (no Defold calls) so it can be tested headless.
--
-- Reeling: the bar runs from 0 (bottom) to 1 (top). The green catch zone rises while you hold
-- SPACE / the mouse button and sinks when you let go. Keep the fish inside it to fill the
-- progress meter. Full meter = caught, empty = it escapes.
local M = {}

--   diff   = difficulty 0..100 (how fast and how often the fish darts)
--   motion = "smooth" | "dart" | "sinker" (likes the bottom) | "floater" (likes the top)
--   w      = bite weight per season (0 = never). rare fish get extra weight from the copper rod.
M.fish = {
	{ id = "trey_riel", name = "Trey Riel", diff = 12, motion = "smooth", cm = { 5, 12 }, sell = 600,
	  w = { hot = 40, rainy = 30, cool = 40 },
	  desc = "The little silver fish Cambodia's money is named after. Shoals of them fill the Tonle Sap." },
	{ id = "prawn", name = "River Prawn (Bangkear)", diff = 28, motion = "floater", cm = { 8, 20 }, sell = 1800,
	  w = { hot = 8, rainy = 25, cool = 10 },
	  desc = "A big-clawed river prawn. Grilled bangkear is a riverside favourite." },
	{ id = "catfish", name = "Catfish (Trey Andaeng)", diff = 34, motion = "sinker", cm = { 20, 45 }, sell = 2200,
	  w = { hot = 12, rainy = 20, cool = 20 },
	  desc = "A whiskered bottom-feeder that hides in the mud." },
	{ id = "snakehead", name = "Snakehead (Trey Ros)", diff = 45, motion = "dart", cm = { 25, 60 }, sell = 3200,
	  w = { hot = 20, rainy = 15, cool = 15 },
	  desc = "A fierce hunter. The classic fish for Amok and Samlor Machu." },
	{ id = "giant_barb", name = "Giant Barb (Trey Kol Raing)", diff = 68, motion = "dart", cm = { 50, 120 }, sell = 9000,
	  w = { hot = 3, rainy = 5, cool = 6 }, rare = true,
	  desc = "Cambodia's national fish, golden and strong. A proud catch." },
	{ id = "mekong_catfish", name = "Mekong Giant Catfish (Trey Reach)", diff = 88, motion = "sinker", cm = { 150, 280 }, sell = 30000,
	  w = { hot = 0, rainy = 1, cool = 2 }, rare = true, legend = true,
	  desc = "The 'royal fish', a legend of the great lake. Some fishermen wait a lifetime to see one." },
}
M.by_id = {}
for _, f in ipairs(M.fish) do M.by_id[f.id] = f end

M.ROD = {
	[1] = { zone = 0.24, bite = 1.0, rare = 1.0 },   -- bamboo rod
	[2] = { zone = 0.30, bite = 0.75, rare = 2.0 },  -- copper-ringed rod
}

-- Choose the fish that bites. rnd = math.random (passed in so tests can control it).
function M.pick(season_id, rod, festival, rnd)
	rnd = rnd or math.random
	local tier = M.ROD[rod] or M.ROD[1]
	local total, list = 0, {}
	for _, f in ipairs(M.fish) do
		local w = f.w[season_id] or 0
		if f.rare then w = w * tier.rare end
		if festival and f.legend then w = w + 2 end   -- Bon Om Touk brings the giants up
		if w > 0 then total = total + w; table.insert(list, { f, w }) end
	end
	local r = rnd() * total
	for _, e in ipairs(list) do
		r = r - e[2]
		if r <= 0 then return e[1] end
	end
	return list[#list][1]
end

-- Seconds until a bite.
function M.bite_time(rod, raining, rnd)
	rnd = rnd or math.random
	local t = 1.5 + rnd() * 4.0
	if raining then t = t * 0.7 end
	return t * (M.ROD[rod] or M.ROD[1]).bite
end

function M.new_reel(fish, rod, rnd)
	rnd = rnd or math.random
	local tier = M.ROD[rod] or M.ROD[1]
	return {
		fish = fish, rnd = rnd,
		zone_h = tier.zone, zone_y = 0, zone_v = 0,
		fish_y = 0.3, fish_v = 0, target = 0.5, retarget = 0.5,
		progress = 0.35, inside = false, t = 0,
		cm = math.floor(fish.cm[1] + (fish.cm[2] - fish.cm[1]) * rnd() ^ 1.6 + 0.5),
	}
end

local function clamp(v, a, b) return math.max(a, math.min(b, v)) end

-- Advance the mini-game. Returns "caught", "lost" or nil.
function M.update(r, dt, holding)
	local f, rnd = r.fish, r.rnd
	local d = f.diff / 100
	r.t = r.t + dt

	-- the fish picks a new spot now and then; harder fish more often and further
	r.retarget = r.retarget - dt
	if r.retarget <= 0 then
		r.retarget = (1.4 - d) * (0.4 + rnd() * 0.8)
		local spread = 0.25 + d * 0.7
		local t = r.fish_y + (rnd() * 2 - 1) * spread
		if f.motion == "sinker" then t = t - 0.15 * rnd()
		elseif f.motion == "floater" then t = t + 0.15 * rnd() end
		if f.motion == "dart" and rnd() < d then t = rnd() end
		r.target = clamp(t, 0.03, 0.97)
	end
	local k = 2.5 + d * 9
	r.fish_v = r.fish_v + (r.target - r.fish_y) * k * dt
	r.fish_v = r.fish_v * (1 - math.min(1, (4 - d * 2) * dt))
	r.fish_y = clamp(r.fish_y + r.fish_v * dt, 0.0, 1.0)

	-- the catch zone
	if holding then r.zone_v = r.zone_v + 3.4 * dt else r.zone_v = r.zone_v - 2.8 * dt end
	r.zone_y = r.zone_y + r.zone_v * dt
	if r.zone_y < 0 then
		r.zone_y = 0
		r.zone_v = (r.zone_v < -0.6) and (-r.zone_v * 0.3) or 0
	elseif r.zone_y > 1 - r.zone_h then
		r.zone_y = 1 - r.zone_h
		r.zone_v = math.min(0, r.zone_v)
	end

	r.inside = r.fish_y >= r.zone_y and r.fish_y <= r.zone_y + r.zone_h
	if r.inside then r.progress = r.progress + 0.24 * dt
	else r.progress = r.progress - (0.10 + d * 0.14) * dt end
	if r.progress >= 1 then r.progress = 1; return "caught" end
	if r.progress <= 0 then r.progress = 0; return "lost" end
	return nil
end

return M
