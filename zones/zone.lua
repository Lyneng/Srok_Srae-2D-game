local M = {}
M.list = {
	farm = { name = "Srae (Farm)", proxy = "/game#farm_proxy",
		exits = { { x = 48, y = 10, w = 1, h = 4, to = "village", spawn = { 2, 12 } } } },
	village = { name = "Phum (Village)", proxy = "/game#village_proxy",
		exits = { { x = 1, y = 10, w = 1, h = 4, to = "farm", spawn = { 46, 12 } } } },
	-- wat, river, forest ...
	farm    = { name = "Srae (Farm)",    ..., map = { x = 60,  y = 170, w = 300, h = 190 } },
	village = { name = "Phum (Village)", ..., map = { x = 380, y = 200, w = 220, h = 150 } },
}
return M
