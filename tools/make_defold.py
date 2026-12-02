"""Writes the Defold text resources (game.project, collection, .go, atlas, input, gui)."""
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
def w(rel, s):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(s)

w("game.project", """[project]
title = Srok Srae
version = 0.1.0

[bootstrap]
main_collection = /main/main.collectionc

[input]
game_binding = /input/game.input_bindingc

[display]
width = 1280
height = 720
high_dpi = 0

[script]
shared_state = 1

[graphics]
default_texture_min_filter = nearest
default_texture_mag_filter = nearest

[collection]
max_instances = 2048

[sprite]
max_count = 2048

[gui]
max_count = 32
""")

w(".gitignore", "/.internal\n/build\n/.externalToolBuilders\n.DS_Store\n/builds\n")

# ---------------- input ----------------
keys = [("KEY_W", "up"), ("KEY_UP", "up"), ("KEY_S", "down"), ("KEY_DOWN", "down"),
        ("KEY_A", "left"), ("KEY_LEFT", "left"), ("KEY_D", "right"), ("KEY_RIGHT", "right"),
        ("KEY_SPACE", "use"), ("KEY_E", "interact"), ("KEY_ENTER", "interact"),
        ("KEY_1", "tool1"), ("KEY_2", "tool2"), ("KEY_3", "tool3"), ("KEY_4", "tool4"),
        ("KEY_TAB", "next_seed"), ("KEY_F", "eat"), ("KEY_ESC", "back")]
s = ""
for k, a in keys:
    s += f'key_trigger {{\n  input: {k}\n  action: "{a}"\n}}\n'
s += 'mouse_trigger {\n  input: MOUSE_BUTTON_LEFT\n  action: "use"\n}\n'
s += 'mouse_trigger {\n  input: MOUSE_BUTTON_RIGHT\n  action: "interact"\n}\n'
w("input/game.input_binding", s)

# ---------------- atlases ----------------
imgs = sorted(f[:-4] for f in os.listdir(os.path.join(ROOT, "assets/images")) if f.endswith(".png"))
s = ""
for i in imgs:
    s += f'images {{\n  image: "/assets/images/{i}.png"\n}}\n'
for d in ("down", "up", "side"):
    s += f'animations {{\n  id: "walk_{d}"\n'
    for fr in (1, 0):
        s += f'  images {{\n    image: "/assets/images/player_{d}_{fr}.png"\n  }}\n'
    s += '  playback: PLAYBACK_LOOP_FORWARD\n  fps: 6\n  flip_horizontal: 0\n  flip_vertical: 0\n}\n'
s += "margin: 0\nextrude_borders: 2\ninner_padding: 0\n"
w("main/game.atlas", s)
w("main/map.atlas", 'images {\n  image: "/assets/map/map_bg.png"\n}\nimages {\n  image: "/assets/map/map_fg.png"\n}\nmargin: 0\nextrude_borders: 2\ninner_padding: 0\n')

def sprite(anim, atlas, y=0.0):
    data = (f'default_animation: \\"{anim}\\"\\n"\n'
            f'  "material: \\"/builtins/materials/sprite.material\\"\\n"\n'
            f'  "textures {{\\n"\n'
            f'  "  sampler: \\"texture_sampler\\"\\n"\n'
            f'  "  texture: \\"{atlas}\\"\\n"\n'
            f'  "}}\\n"\n  ""')
    return (f'embedded_components {{\n  id: "sprite"\n  type: "sprite"\n  data: "{data}\n'
            f'  position {{\n    x: 0.0\n    y: {y}\n    z: 0.0\n  }}\n}}\n')

w("main/player.go", sprite("player_down_0", "/main/game.atlas", 10.0))
w("main/plot.go", sprite("soil", "/main/game.atlas"))
w("main/crop.go", sprite("crop_seed", "/main/game.atlas"))
w("main/cursor.go", sprite("cursor", "/main/game.atlas"))
w("main/map_bg.go", sprite("map_bg", "/main/map.atlas"))
w("main/map_fg.go", sprite("map_fg", "/main/map.atlas"))
w("main/camera.go", '''embedded_components {
  id: "camera"
  type: "camera"
  data: "aspect_ratio: 1.0\\n"
  "fov: 0.7854\\n"
  "near_z: -1.0\\n"
  "far_z: 1.0\\n"
  "auto_aspect_ratio: 1\\n"
  "orthographic_projection: 1\\n"
  "orthographic_zoom: 3.0\\n"
  ""
}
''')
w("main/plot.factory", 'prototype: "/main/plot.go"\nload_dynamically: false\n')
w("main/crop.factory", 'prototype: "/main/crop.go"\nload_dynamically: false\n')
w("main/game.go", '''components {
  id: "game"
  component: "/main/game.script"
}
components {
  id: "hud"
  component: "/main/hud.gui"
}
components {
  id: "plotfactory"
  component: "/main/plot.factory"
}
components {
  id: "cropfactory"
  component: "/main/crop.factory"
}
''')
w("main/hud.gui", '''script: "/main/hud.gui_script"
fonts {
  name: "default"
  font: "/builtins/fonts/default.font"
}
material: "/builtins/materials/gui.material"
adjust_reference: ADJUST_REFERENCE_PARENT
max_nodes: 512
''')

MAP_W, MAP_H = 48 * 16, 30 * 16
def inst(id_, proto, x, y, z):
    return (f'instances {{\n  id: "{id_}"\n  prototype: "{proto}"\n'
            f'  position {{\n    x: {x}\n    y: {y}\n    z: {z}\n  }}\n}}\n')
s = 'name: "main"\n'
s += inst("map_bg", "/main/map_bg.go", MAP_W / 2, MAP_H / 2, 0.0)
s += inst("map_fg", "/main/map_fg.go", MAP_W / 2, MAP_H / 2, 0.9)
s += inst("cursor", "/main/cursor.go", 0.0, 0.0, 0.3)
s += inst("player", "/main/player.go", 104.0, 296.0, 0.5)
s += inst("camera", "/main/camera.go", 384.0, 240.0, 0.0)
s += inst("game", "/main/game.go", 0.0, 0.0, 0.0)
s += "scale_along_z: 0\n"
w("main/main.collection", s)
print("defold files written; atlas images:", len(imgs))
