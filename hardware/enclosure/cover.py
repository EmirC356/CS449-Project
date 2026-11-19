"""LIGHT VERSION: one open-bottom cover that sits on the table over the breadboard.

Only the breadboard is covered. The ESP32 stays outside (behind it, or taped under the table edge);
the jumpers leave through the notch in the back wall. Same hole positions as the full enclosure
(the breadboard layout of docs/donanim_baglanti_rehberi.html), same button caps, knob and LED tube.

    python hardware/enclosure/cover.py

Writes stl/cover.stl (printed top-down, no supports) and stl/cover_small_parts_plate.stl.
Measurements (breadboard size, button height, pot) are edited in enclosure.py's PARAMETERS block.
"""

import numpy as np
import trimesh

import enclosure as E
from enclosure import box, cyl, union, save, BB_L, BB_W, BB_H, BB_COL1_X, PITCH, BTN_H

T = 1.6                  # wall and top thickness (4 perimeters with a 0.4 mm nozzle)
CL = 1.0                 # clearance around the breadboard (the cover also locates the breadboard)
WIRE_ROOM = 15.0         # breadboard top -> underside of the cover (jumpers bend under it)
NOTCH_H = 14.0           # cable notch in the back wall

IN_L, IN_W = BB_L + 2 * CL, BB_W + 2 * CL
OUT_L, OUT_W = IN_L + 2 * T, IN_W + 2 * T
BX0, BY0 = T + CL, T + CL                 # breadboard corner (the cover stands on the table, z = 0)
Z_BB_TOP = BB_H
Z_TOP_BOT = BB_H + WIRE_ROOM
Z_TOP = Z_TOP_BOT + T
CH_Y = BY0 + BB_W / 2
ROW_C, ROW_F = CH_Y + 3.81 + 2 * PITCH, CH_Y - 3.81


def col_x(c):
    return BX0 + BB_COL1_X + (c - 1) * PITCH


BUTTONS = {"request": (col_x(6), CH_Y, 12.0, 15.0), "defer": (col_x(12), CH_Y, 9.5, 13.0), "silence": (col_x(18), CH_Y, 9.5, 13.0)}
LED_XY = (col_x(31.5), ROW_C)
POT_XY = (col_x(E.POT_PINS_COL), ROW_F + E.POT_SHAFT_DY)


def make_cover():
    shell = box(0, 0, 0, OUT_L, OUT_W, Z_TOP) - box(T, T, -1, T + IN_L, T + IN_W, Z_TOP_BOT)
    holes = [cyl(x, y, Z_TOP_BOT - 1, Z_TOP + 1, s + 0.8) for (x, y, s, _) in BUTTONS.values()]
    holes += [cyl(*LED_XY, Z_TOP_BOT - 1, Z_TOP + 1, 7.4), cyl(*POT_XY, Z_TOP_BOT - 1, Z_TOP + 1, 9.0)]
    holes.append(box(col_x(2), OUT_W - T - 1, -1, col_x(50), OUT_W + 1, NOTCH_H))   # back wall: cables to the ESP32
    holes.append(box(OUT_L - T - 1, T + 8, -1, OUT_L + 1, T + 22, 8))              # right end: vibration-module wire
    return shell - union(holes)


def make_plunger(shaft, flange):
    z_btn, z_stop = Z_BB_TOP + BTN_H, Z_TOP_BOT - 0.4
    z_ft = z_stop - (flange - shaft) / 2
    return union([cyl(0, 0, z_btn, z_ft - 1.2, 5.0), cyl(0, 0, z_btn - 0.01, z_btn + 1.0, 3.2, 5.0),
                  cyl(0, 0, z_ft - 1.2, z_ft, flange), cyl(0, 0, z_ft - 0.01, z_stop, flange, shaft),
                  cyl(0, 0, z_stop - 0.01, Z_TOP + 2.5, shaft)])


def make_knob():
    z_tip, z_g = Z_BB_TOP + E.POT_SHAFT_TOP, Z_TOP + 0.6
    z_stem = min(z_tip - 8.0, Z_TOP_BOT - 1)
    grip = cyl(0, 0, z_g, z_g + 11, 22, 20)
    for i in range(18):
        a = 2 * np.pi * i / 18
        grip = grip + box(-0.8, -0.8, z_g, 0.8, 0.8, z_g + 11).rotate([0, 0, np.degrees(a)]).translate([10.6 * np.cos(a), 10.6 * np.sin(a), 0])
    knob = grip + cyl(0, 0, z_stem, z_g + 0.01, 8.2)
    knob = knob - cyl(0, 0, z_stem - 1, z_tip + 0.5, E.POT_SHAFT_D + 0.25)
    knob = knob - box(-0.5, -E.POT_SHAFT_D, z_tip - 6, 0.5, E.POT_SHAFT_D, z_tip + 0.5)
    return knob - box(-0.6, 3.0, z_g + 10.4, 0.6, 10.2, z_g + 12)


def make_led_tube():
    z0 = Z_BB_TOP + E.LED_FLANGE + 0.2
    return cyl(0, 0, z0, Z_TOP, 7.0) - cyl(0, 0, z0 - 1, Z_TOP - 0.8, 5.35)


def main():
    cover = make_cover()
    parts = {n: make_plunger(s, f).translate([x, y, 0]) for n, (x, y, s, f) in BUTTONS.items()}
    parts["knob"] = make_knob().translate([*POT_XY, 0])
    parts["led_tube"] = make_led_tube().translate([*LED_XY, 0])
    bb = box(BX0, BY0, 0, BX0 + BB_L, BY0 + BB_W, BB_H)
    for name, p in parts.items():
        clash = (p ^ cover).volume() + (p ^ bb).volume()
        print(f"clearance check {name:9s}: {'OK' if clash < 1e-3 else f'CLASH {clash:.2f} mm3'}")
    print(f"cover outer size {OUT_L:.1f} x {OUT_W:.1f} x {Z_TOP:.1f} mm")
    c = save(cover, "cover", flip=True)
    small = [save(make_plunger(*BUTTONS["request"][2:]), "cover_plunger_request", flip=True),
             save(make_plunger(*BUTTONS["defer"][2:]), "cover_plunger_small", flip=True)]
    small += [small[1].copy(), save(make_knob(), "cover_knob", flip=True), save(make_led_tube(), "cover_led_tube", flip=True)]
    x, placed = 0.0, []
    for m in small:
        m = m.copy()
        m.apply_translation([x - m.bounds[0][0], -m.bounds[0][1], -m.bounds[0][2]])
        placed.append(m)
        x = m.bounds[1][0] + 8
    plate = trimesh.util.concatenate(placed)
    plate.export(E.OUT / "cover_small_parts_plate.stl")
    for f in ("cover_plunger_request", "cover_plunger_small", "cover_knob", "cover_led_tube"):
        (E.OUT / f"{f}.stl").unlink()      # only the plate is needed for printing
    vol = c.volume + plate.volume
    print(f"\nPLA total about {vol * 1.24 / 1000:.0f} g ({vol / 1000:.0f} cm3 solid; the slicer gives the exact time)")


if __name__ == "__main__":
    main()
