"""Parametric enclosure for the Calibrated AI Feedback study device.

Generates printable STL files (millimetres; import them into Tinkercad with
"Import", or slice them directly):

    stl/fit_template.stl     1.2 mm plate with the lid's hole pattern: PRINT THIS FIRST (~15 min)
    stl/base.stl             tray: full-size breadboard + ESP32 bay + palm rest, USB slot
    stl/lid.stl              top with button / LED / knob holes, vibration-module frame (printed upside down)
    stl/plunger_request.stl  1x  big button cap (Request)
    stl/plunger_small.stl    2x  small button cap (Defer, Silence)
    stl/knob.stl             1x  confidence dial knob, reaches down through the lid onto the pot shaft
    stl/led_tube.stl         1x  light pipe over the RGB LED (print in white/clear for a glowing dot)
    preview.png              quick visual check

    pip install manifold3d trimesh numpy matplotlib
    python hardware/enclosure/enclosure.py

The hole positions follow docs/donanim_baglanti_rehberi.html exactly:
    Request e5/e7/f5/f7 -> column 6     Defer -> column 12     Silence -> column 18   (over the centre channel)
    RGB LED c30..c33 -> column 31.5, row c                      Potentiometer f40/f42/f44 -> column 42
Measure your parts and edit the PARAMETERS block; everything else follows.
"""

from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

# ============================================================== PARAMETERS (mm) — measure yours
# Full-size 830-point breadboard (63 columns). Measure length, width, height (without the adhesive liner).
BB_L, BB_W, BB_H = 165.1, 54.6, 8.5
BB_COL1_X = 4.4          # left edge of the breadboard -> centre of the column-1 holes
PITCH = 2.54             # hole pitch (always 0.1")

BTN_H = 5.0              # 6x6 tactile button: breadboard top -> top of the button stem
POT_PINS_COL = 42        # middle pin of the potentiometer (guide: f40, f42, f44)
POT_SHAFT_DY = -7.5      # shaft centre relative to the pin row, along Y (negative = towards row j / the user)
POT_SHAFT_TOP = 22.0     # breadboard top -> tip of the pot shaft
POT_SHAFT_D = 6.0        # shaft diameter (WH148-type: 6 mm)
LED_FLANGE = 3.0         # breadboard top -> underside of the LED's rim (the 5.8 mm collar)

ESP_L, ESP_W = 51.5, 28.5  # ESP32 DevKit 30-pin (38-pin boards: about 55 x 28)
VIB_L, VIB_W = 31.0, 22.0  # vibration module PCB footprint (+ ~1 mm), taped inside the frame under the palm rest

WALL, FLOOR, LID_T = 2.4, 2.0, 2.4
INNER_H = 28.0           # floor top -> lid underside: room for jumpers and the ESP32's female jumper plugs
PALM_D = 24.0            # palm rest strip in front of the breadboard (the user's hand + the vibration motor)
GAP_BB_ESP = 4.0
ESP_BAY_D = 40.0         # depth of the ESP32 bay behind the breadboard (board + corner post)
END_GAP = 3.0            # free space at each breadboard end
FIT = 0.3                # general printing clearance

SEG = 96                 # circle resolution
OUT = Path(__file__).parent / "stl"

# ============================================================== derived geometry
IN_L = BB_L + 2 * END_GAP
IN_W = PALM_D + BB_W + GAP_BB_ESP + ESP_BAY_D
OUT_L, OUT_W = IN_L + 2 * WALL, IN_W + 2 * WALL
Z_BB_TOP = FLOOR + BB_H
Z_LID_BOT = FLOOR + INNER_H
Z_LID_TOP = Z_LID_BOT + LID_T

BB_X0 = WALL + END_GAP                    # breadboard lower-left corner (outer box coordinates)
BB_Y0 = WALL + PALM_D
CH_Y = BB_Y0 + BB_W / 2                   # centre channel; row e = +3.81, a = +13.97, f = -3.81, j = -13.97
ROW = {r: CH_Y + s * (3.81 + i * PITCH) for s, rows in ((1, "edcba"), (-1, "fghij")) for i, r in enumerate(rows)}


def col_x(c):
    return BB_X0 + BB_COL1_X + (c - 1) * PITCH


BUTTONS = {  # name: (x, y, shaft diameter, flange diameter)
    "request": (col_x(6), CH_Y, 12.0, 15.0),
    "defer": (col_x(12), CH_Y, 9.5, 13.0),
    "silence": (col_x(18), CH_Y, 9.5, 13.0),
}
LED_XY = (col_x(31.5), ROW["c"])
POT_XY = (col_x(POT_PINS_COL), ROW["f"] + POT_SHAFT_DY)
ESP_X0 = WALL + IN_L - 1.5 - ESP_L        # USB end against the right wall
ESP_Y0 = BB_Y0 + BB_W + GAP_BB_ESP + 1.0
VIB_XY = (col_x(10), WALL + PALM_D / 2)   # under the palm rest, next to the buttons
POSTS = [(WALL + 4, WALL + 4), (WALL + IN_L - 4, WALL + 4), (WALL + 4, WALL + IN_W - 4), (WALL + IN_L - 4, WALL + IN_W - 4)]
POST_S = 8.0


# ============================================================== helpers
def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, d, d_top=None):
    r_top = (d_top if d_top is not None else d) / 2
    return Manifold.cylinder(z1 - z0, d / 2, r_top, SEG).translate([x, y, z0])


def union(parts):
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def save(m, name, flip=False):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=False)  # Manifold output is already watertight; merging would break 0.01 mm features
    if flip:
        tm.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    tm.apply_translation([-tm.bounds[0][0], -tm.bounds[0][1], -tm.bounds[0][2]])  # sit on the bed at the origin
    OUT.mkdir(exist_ok=True)
    tm.export(OUT / f"{name}.stl")
    size = tm.bounds[1] - tm.bounds[0]
    print(f"{name:18s} {size[0]:6.1f} x {size[1]:6.1f} x {size[2]:5.1f} mm   watertight={tm.is_watertight}  {tm.volume / 1000:5.1f} cm3")
    return tm


# ============================================================== base
def make_base():
    shell = box(0, 0, 0, OUT_L, OUT_W, Z_LID_BOT) - box(WALL, WALL, FLOOR, WALL + IN_L, WALL + IN_W, Z_LID_BOT + 1)
    parts = [shell]
    # breadboard stops: front and back ribs (wires run above them), two tabs at the left end
    rib_h = FLOOR + 4
    for y in (BB_Y0 - FIT - 1.6, BB_Y0 + BB_W + FIT):
        parts.append(box(BB_X0 + 10, y, FLOOR - 0.01, BB_X0 + BB_L - 10, y + 1.6, rib_h))
    for y in (BB_Y0 + 8, BB_Y0 + BB_W - 18):
        parts.append(box(BB_X0 - FIT - 1.6, y, FLOOR - 0.01, BB_X0 - FIT, y + 10, rib_h))
    # ESP32 bay: corner guides (board lies pins-up, USB end at the right wall)
    g, arm = 1.2, 8.0
    ex0, ey0, ey1 = ESP_X0 - FIT - g, ESP_Y0 - FIT - g, ESP_Y0 + ESP_W + FIT
    parts += [box(ex0, ey0, FLOOR - 0.01, ex0 + arm, ey0 + g, FLOOR + 3),      # front-left L
              box(ex0, ey0, FLOOR - 0.01, ex0 + g, ey0 + arm, FLOOR + 3),
              box(ex0, ey1, FLOOR - 0.01, ex0 + arm, ey1 + g, FLOOR + 3),      # back-left L
              box(ex0, ey1 + g - arm, FLOOR - 0.01, ex0 + g, ey1 + g, FLOOR + 3)]
    # corner posts for M3 x 10 self-tapping screws
    for (x, y) in POSTS:
        h = POST_S / 2 + 0.6   # overlaps the walls by 0.6 mm: no coincident edges, solid fusion
        parts.append(box(x - h, y - h, FLOOR - 0.01, x + h, y + h, Z_LID_BOT))
    base = union(parts)
    for (x, y) in POSTS:
        base = base - cyl(x, y, Z_LID_BOT - 12, Z_LID_BOT + 1, 2.6)
    # USB slot in the right wall, at the ESP32's USB connector
    usb_y = ESP_Y0 + ESP_W / 2
    base = base - box(OUT_L - WALL - 1, usb_y - 6.5, FLOOR, OUT_L + 1, usb_y + 6.5, FLOOR + 10)
    # small feet recesses for rubber pads are left to Tinkercad if wanted
    return base


# ============================================================== lid (modelled in use position, exported upside down)
def make_lid():
    plate = box(0, 0, Z_LID_BOT, OUT_L, OUT_W, Z_LID_TOP)
    # locating skirt inside the walls, notched at the corner posts
    sk_t, sk_d = 1.6, 4.0
    x0, y0, x1, y1 = WALL + FIT, WALL + FIT, WALL + IN_L - FIT, WALL + IN_W - FIT
    skirt = box(x0, y0, Z_LID_BOT - sk_d, x1, y1, Z_LID_BOT + 0.01) - box(x0 + sk_t, y0 + sk_t, Z_LID_BOT - sk_d - 1, x1 - sk_t, y1 - sk_t, Z_LID_BOT + 1)
    for (x, y) in POSTS:
        skirt = skirt - box(x - POST_S / 2 - 1, y - POST_S / 2 - 1, Z_LID_BOT - sk_d - 1, x + POST_S / 2 + 1, y + POST_S / 2 + 1, Z_LID_BOT + 1)
    # frame for the vibration module, under the palm rest
    vx, vy = VIB_XY
    frame = box(vx - VIB_L / 2 - 1.2, vy - VIB_W / 2 - 1.2, Z_LID_BOT - 3, vx + VIB_L / 2 + 1.2, vy + VIB_W / 2 + 1.2, Z_LID_BOT + 0.01) \
        - box(vx - VIB_L / 2, vy - VIB_W / 2, Z_LID_BOT - 4, vx + VIB_L / 2, vy + VIB_W / 2, Z_LID_BOT + 1) \
        - box(vx + VIB_L / 2 - 1, vy - 4, Z_LID_BOT - 4, vx + VIB_L / 2 + 2, vy + 4, Z_LID_BOT + 1)   # wire exit
    lid = union([plate, skirt, frame])
    holes = []
    for (x, y, shaft, _) in BUTTONS.values():
        holes.append(cyl(x, y, Z_LID_BOT - 1, Z_LID_TOP + 1, shaft + 0.8))
    holes.append(cyl(*LED_XY, Z_LID_BOT - 1, Z_LID_TOP + 1, 7.4))
    holes.append(cyl(*POT_XY, Z_LID_BOT - 1, Z_LID_TOP + 1, 9.0))
    for (x, y) in POSTS:
        holes.append(cyl(x, y, Z_LID_BOT - 1, Z_LID_TOP + 1, 3.4))
        holes.append(cyl(x, y, Z_LID_TOP - 1.8, Z_LID_TOP + 0.01, 3.4, 6.4))   # countersink
    # thin palm-rest groove so the vibration spot is easy to find (0.6 mm deep ring)
    holes.append(cyl(vx, vy, Z_LID_TOP - 0.6, Z_LID_TOP + 1, 22) - cyl(vx, vy, Z_LID_TOP - 1, Z_LID_TOP + 2, 20))
    return lid - union(holes)


# ============================================================== moving parts
def make_plunger(shaft, flange):
    """Sits on the tactile button; the flange's 45-degree top stops it under the lid. Exported shaft-down."""
    z_btn = Z_BB_TOP + BTN_H
    z_stop = Z_LID_BOT - 0.4                       # cone top, 0.4 mm below the lid at rest
    cone_h = (flange - shaft) / 2
    z_flange_top = z_stop - cone_h
    parts = [
        cyl(0, 0, z_btn, z_flange_top - 1.2, 5.0),                    # stem onto the button
        cyl(0, 0, z_btn - 0.01, z_btn + 1.0, 3.2, 5.0),               # small nub centres it on the 3.5 mm actuator
        cyl(0, 0, z_flange_top - 1.2, z_flange_top, flange),          # flange
        cyl(0, 0, z_flange_top - 0.01, z_stop, flange, shaft),        # 45-degree chamfer (printable, self-centring)
        cyl(0, 0, z_stop - 0.01, Z_LID_TOP + 2.5, shaft),             # shaft, 2.5 mm proud of the lid
    ]
    return union(parts)


def make_knob():
    """Grip above the lid + a stem down through the lid hole onto the pot shaft. Exported grip-down."""
    z_tip = Z_BB_TOP + POT_SHAFT_TOP
    engage = 8.0
    z_grip0 = Z_LID_TOP + 0.6
    z_stem0 = min(z_tip - engage, Z_LID_BOT - 1)
    grip = cyl(0, 0, z_grip0, z_grip0 + 11, 22, 20)
    for i in range(18):                                  # finger ridges
        a = 2 * np.pi * i / 18
        grip = grip + box(-0.8, -0.8, z_grip0, 0.8, 0.8, z_grip0 + 11).rotate([0, 0, np.degrees(a)]).translate([10.6 * np.cos(a), 10.6 * np.sin(a), 0])
    stem = cyl(0, 0, z_stem0, z_grip0 + 0.01, 8.2)
    knob = grip + stem
    knob = knob - cyl(0, 0, z_stem0 - 1, z_tip + 0.5, POT_SHAFT_D + 0.25)            # bore
    knob = knob - box(-0.5, -POT_SHAFT_D, z_tip - 6, 0.5, POT_SHAFT_D, z_tip + 0.5)   # slit: grips knurled shafts
    knob = knob - box(-0.6, 3.0, z_grip0 + 10.4, 0.6, 10.2, z_grip0 + 12)             # pointer groove (top stays flat for printing)
    return knob


def make_led_tube():
    z0 = Z_BB_TOP + LED_FLANGE + 0.2
    tube = cyl(0, 0, z0, Z_LID_TOP, 7.0) - cyl(0, 0, z0 - 1, Z_LID_TOP - 0.8, 5.35)   # 0.8 mm diffuser cap on top
    return tube


def make_fit_template():
    """Lay on the breadboard, push two jumper pins through the corner holes: do the big holes sit over the parts?"""
    t = 1.2
    plate = box(BB_X0, BB_Y0, 0, BB_X0 + BB_L, BB_Y0 + BB_W, t)
    holes = [cyl(x, y, -1, t + 1, s + 0.8) for (x, y, s, _) in BUTTONS.values()]
    holes += [cyl(*LED_XY, -1, t + 1, 7.4), cyl(*POT_XY, -1, t + 1, 9.0)]
    holes += [cyl(col_x(c), ROW[r], -1, t + 1, 1.3) for c, r in ((1, "a"), (63, "j"), (63, "a"), (1, "j"))]
    holes += [cyl(col_x(c), ROW[r], -1, t + 1, 1.3) for c, r in ((40, "f"), (44, "f"), (30, "c"), (33, "c"))]
    return plate - union(holes)


# ============================================================== preview (cross-sections: honest and easy to check)
def _to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


def _segments(ax, m, origin, normal, axes, color, lw=1.2):
    seg = trimesh.intersections.mesh_plane(_to_tm(m), normal, origin)
    for a, b in seg:
        ax.plot([a[axes[0]], b[axes[0]]], [a[axes[1]], b[axes[1]]], color=color, lw=lw)


def preview(base, lid, plungers, knob, tube, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig, axs = plt.subplots(3, 1, figsize=(11, 15), gridspec_kw={"height_ratios": [OUT_W, OUT_W, 45]})
    ax = axs[0]
    ax.set_title(f"Base, top view: section at z = {FLOOR + 1.5:.1f} mm (grey) + parts (dashed)")
    _segments(ax, base, [0, 0, FLOOR + 1.5], [0, 0, 1], (0, 1), "#555")
    ax.add_patch(Rectangle((BB_X0, BB_Y0), BB_L, BB_W, fill=False, ls="--", ec="#c08a00", lw=1.2))
    ax.text(BB_X0 + 2, BB_Y0 + 2, "breadboard 830", color="#c08a00", fontsize=8)
    ax.add_patch(Rectangle((ESP_X0, ESP_Y0), ESP_L, ESP_W, fill=False, ls="--", ec="#2b2d42", lw=1.2))
    ax.text(ESP_X0 + 2, ESP_Y0 + 2, "ESP32 (pins up)  USB ->", fontsize=8)
    ax.add_patch(Rectangle((VIB_XY[0] - VIB_L / 2, VIB_XY[1] - VIB_W / 2), VIB_L, VIB_W, fill=False, ls=":", ec="#7a3e9d"))
    ax.text(VIB_XY[0] - VIB_L / 2, VIB_XY[1] + VIB_W / 2 + 1, "vibration module (taped under lid)", color="#7a3e9d", fontsize=8)
    for n, (x, y, sh, _) in BUTTONS.items():
        ax.plot(x, y, "o", color="#e4572e"); ax.text(x - 3, y + 8, n, fontsize=8, color="#e4572e")
    ax.plot(*LED_XY, "s", color="#1b9e77"); ax.text(LED_XY[0] - 3, LED_XY[1] + 3, "LED", fontsize=8, color="#1b9e77")
    ax.plot(*POT_XY, "D", color="#3b8ea5"); ax.text(POT_XY[0] + 3, POT_XY[1], "pot shaft", fontsize=8, color="#3b8ea5")
    ax.text(3, 3, "front (user)", fontsize=8)
    ax = axs[1]
    ax.set_title("Lid, top view (as seen by the user)")
    _segments(ax, lid, [0, 0, Z_LID_TOP - 1.2], [0, 0, 1], (0, 1), "#555")
    ax = axs[2]
    ax.set_title("Side section through the button row (y = centre channel)")
    o, nrm = [0, CH_Y, 0], [0, 1, 0]
    _segments(ax, base, o, nrm, (0, 2), "#555")
    _segments(ax, lid, o, nrm, (0, 2), "#888")
    for p in plungers.values():
        _segments(ax, p, o, nrm, (0, 2), "#e4572e")
    ax.add_patch(Rectangle((BB_X0, FLOOR), BB_L, BB_H, fill=True, fc="#f2efe6", ec="#c08a00"))
    for (x, y, _, _) in BUTTONS.values():
        ax.add_patch(Rectangle((x - 3, Z_BB_TOP), 6, BTN_H, fc="#333"))
    for a in axs:
        a.set_aspect("equal"); a.grid(alpha=0.2)
    axs[2].set_xlim(0, OUT_L * 0.45); axs[2].set_ylim(-2, Z_LID_TOP + 6)
    fig.tight_layout()
    fig.savefig(path, dpi=100)


def main():
    base, lid = make_base(), make_lid()
    plungers = {n: make_plunger(s, f).translate([x, y, 0]) for n, (x, y, s, f) in BUTTONS.items()}
    knob = make_knob().translate([*POT_XY, 0])
    tube = make_led_tube().translate([*LED_XY, 0])
    # collision checks in the assembled position
    for name, part in [*plungers.items(), ("knob", knob), ("led_tube", tube)]:
        clash = (part ^ lid).volume() + (part ^ base).volume()
        print(f"clearance check {name:9s}: {'OK' if clash < 1e-3 else f'CLASH {clash:.2f} mm3'}")
    print(f"\nOuter size {OUT_L:.1f} x {OUT_W:.1f} x {Z_LID_TOP:.1f} mm (fits a 220 x 220 bed)\n")
    save(make_fit_template(), "fit_template")
    save(base, "base")
    save(lid, "lid", flip=True)
    small = [save(make_plunger(*BUTTONS["request"][2:]), "plunger_request", flip=True),
             save(make_plunger(*BUTTONS["defer"][2:]), "plunger_small", flip=True)]
    small += [small[1].copy(), save(make_knob(), "knob", flip=True), save(make_led_tube(), "led_tube", flip=True)]
    # one plate with every small part in the right quantity (Request x1, small x2, knob, LED tube)
    x, placed = 0.0, []
    for m in small:
        m = m.copy()
        m.apply_translation([x - m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]])
        placed.append(m)
        x = m.bounds[1][0] + 8
    plate = trimesh.util.concatenate(placed)
    plate.export(OUT / "small_parts_plate.stl")
    print(f"small_parts_plate  {plate.extents[0]:6.1f} x {plate.extents[1]:6.1f} x {plate.extents[2]:5.1f} mm   (5 parts, print in one go)")
    preview(base, lid, plungers, knob, tube, Path(__file__).parent / "preview.png")
    print("preview.png written")


if __name__ == "__main__":
    main()
