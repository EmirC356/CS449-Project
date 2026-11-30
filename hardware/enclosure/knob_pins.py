"""LOCKING WEDGE PINS FOR knob.stl (pure Python, zero deps).

knob.stl has a 1.0 mm wide x 6.5 mm tall through-slit across its 8.2 mm stem.
When knob.stl sits loosely on a 6 mm potentiometer shaft, sliding one of these
tapered wedge pins through that side slit (and into/against the split pot shaft)
locks the knob firmly with zero wobble.

Generates a single tiny print plate with 3 pin thicknesses (0.8, 1.0, 1.2 mm)
so you can pick the tightest fit for your printer's tolerance (~3 min, < 1 g PLA).

    python hardware/enclosure/knob_pins.py

Writes stl/knob_pins.stl.
"""

from pathlib import Path
import math
import struct

OUT = Path(__file__).parent / "stl"

# Pin 2D profile (printed flat on build plate so layer lines run lengthwise for max strength):
#   Grip head: x in [0, HEAD_L], y in [0, HEAD_W]
#   Tapered blade: x in [HEAD_L, HEAD_L + BLADE_L], tapers from ROOT_W to TIP_W (centered in Y)
HEAD_L = 4.5
HEAD_W = 8.4
BLADE_L = 10.5      # passes cleanly through the 8.2 mm stem + 2.3 mm lead-in
ROOT_W = 6.0        # snug fit inside knob.stl's 6.5 mm tall slit
TIP_W = 4.4         # tapered nose for easy insertion

THICKNESSES = [0.8, 1.0, 1.2]   # 4, 5, 6 layers at 0.2 mm layer height
SPACING_Y = 12.0


def pin_polygon_ccw(y_offset):
    """Return 8-vertex CCW 2D polygon for a T-headed tapered locking pin."""
    yc = y_offset + HEAD_W / 2.0
    return [
        (0.0, y_offset),
        (HEAD_L, y_offset),
        (HEAD_L, yc - ROOT_W / 2.0),
        (HEAD_L + BLADE_L, yc - TIP_W / 2.0),
        (HEAD_L + BLADE_L, yc + TIP_W / 2.0),
        (HEAD_L, yc + ROOT_W / 2.0),
        (HEAD_L, y_offset + HEAD_W),
        (0.0, y_offset + HEAD_W),
    ]


def extrude_pin(poly, height):
    """Extrude the 8-vertex symmetric pin polygon from z=0 to z=height (100% watertight)."""
    # Triangulate the 2D polygon into 6 non-overlapping CCW triangles:
    # Head rect: (0,1,6), (0,6,7)  -- wait: vertices 1->2->5->6 share edge at x=HEAD_L!
    # To avoid T-junctions on the x=HEAD_L edge, triangulate using ALL 8 vertices cleanly:
    #   Head: (0, 1, 2), (0, 2, 5), (0, 5, 6), (0, 6, 7)
    #   Blade: (2, 3, 4), (2, 4, 5)
    idx_tris = [
        (0, 1, 2),
        (0, 2, 5),
        (0, 5, 6),
        (0, 6, 7),
        (2, 3, 4),
        (2, 4, 5),
    ]
    tris = []
    z0, z1 = 0.0, height

    # Top (+Z) and bottom (-Z) faces
    for a, b, c in idx_tris:
        pa, pb, pc = poly[a], poly[b], poly[c]
        tris.append(((0, 0, 1), (pa[0], pa[1], z1), (pb[0], pb[1], z1), (pc[0], pc[1], z1)))
        tris.append(((0, 0, -1), (pa[0], pa[1], z0), (pc[0], pc[1], z0), (pb[0], pb[1], z0)))

    # Side walls
    n = len(poly)
    for i in range(n):
        p0 = poly[i]
        p1 = poly[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1.0
        # Outward normal for CCW polygon edge (p0 -> p1) is (dy, -dx)
        nrm = (dy / L, -dx / L, 0.0)
        tris.append((nrm, (p0[0], p0[1], z0), (p1[0], p1[1], z0), (p1[0], p1[1], z1)))
        tris.append((nrm, (p0[0], p0[1], z0), (p1[0], p1[1], z1), (p0[0], p0[1], z1)))

    return tris


def signed_volume(tris):
    vol = 0.0
    for _, a, b, c in tris:
        vol += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        ) / 6.0
    return vol


def check_watertight(tris):
    def qv(v):
        return (round(v[0], 5), round(v[1], 5), round(v[2], 5))
    edges = {}
    for _, a, b, c in tris:
        qa, qb, qc = qv(a), qv(b), qv(c)
        for u, v in ((qa, qb), (qb, qc), (qc, qa)):
            edges[(u, v)] = edges.get((u, v), 0) + 1
    bad = sum(1 for (u, v), cnt in edges.items() if cnt != 1 or edges.get((v, u), 0) != 1)
    return bad == 0, bad


def write_binary_stl(path, tris):
    header = b"Knob Locking Wedge Pins 0.8/1.0/1.2 mm (mm, flat, 0 supports)".ljust(80, b"\x00")[:80]
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for n, a, b, c in tris:
            f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))


def main():
    tris = []
    for idx, t in enumerate(THICKNESSES):
        poly = pin_polygon_ccw(idx * SPACING_Y)
        tris.extend(extrude_pin(poly, t))

    OUT.mkdir(exist_ok=True)
    out_path = OUT / "knob_pins.stl"
    write_binary_stl(out_path, tris)
    vol_cm3 = signed_volume(tris) / 1000.0
    grams = vol_cm3 * 1.24
    ok, bad = check_watertight(tris)
    print(f"Saved      : {out_path}")
    print(f"Triangles  : {len(tris)}")
    print(f"Watertight : {ok} (bad edges: {bad})")
    print(f"Pins       : 3x ({', '.join(f'{t:.1f} mm' for t in THICKNESSES)} thick, {HEAD_L + BLADE_L:.1f} mm long)")
    print(f"Volume     : {vol_cm3:.2f} cm3 (~{grams:.2f} g PLA, 0 supports)")


if __name__ == "__main__":
    main()
