"""ULTRA-LIGHT DUAL-BREADBOARD FRAME: minimal outer perimeter frame only (pure Python, zero deps).

Designed for 2 standard 830-point breadboards placed side-by-side (BB1 + BB2)
with the ESP32 bridging the middle seam (USB pointing left).
- Open bottom & open top (cover the top with cardboard / foamboard).
- 4.0 mm inner top rim gives a clean ledge to tape/glue the cardboard cover.
- Open-bottom USB slot on the left wall (lift frame off without unplugging USB).
- Small open-bottom cable notch on the front wall (vibration module / pot wires).
- Exported upside-down (top rim flat on the bed at z=0) -> ZERO overhangs, ZERO supports.

    python hardware/enclosure/frame_dual.py

Writes stl/frame_dual.stl.
"""

from pathlib import Path
import struct

# ============================================================== PARAMETERS (mm)
BB_L = 165.1     # one 830-point breadboard length
BB_W = 54.6      # one 830-point breadboard width (2x side-by-side = 109.2 mm)
CL = 1.2         # clearance around the pair of breadboards
T = 1.6          # outer wall thickness (4 perimeters on 0.4 mm nozzle)
H = 24.0         # total frame height (8.5 mm breadboard + 15.5 mm jumper/ESP32 room)
RIM_W = 4.0      # inner top lip width for resting/taping the cardboard cover
RIM_T = 1.6      # top lip thickness

USB_W = 24.0     # left-wall USB cutout width (centered on seam between BB1 & BB2)
USB_H = 20.0     # cutout height from table bottom (leaves 4 mm solid bridge at top rim)
CABLE_W = 18.0   # front-wall cable notch width (vibration module / pot)
CABLE_H = 10.0   # cutout height from table bottom

IN_L = BB_L + 2 * CL
IN_W = 2 * BB_W + 2 * CL
OUT_L = IN_L + 2 * T
OUT_W = IN_W + 2 * T

USB_Y0 = OUT_W / 2 - USB_W / 2
USB_Y1 = OUT_W / 2 + USB_W / 2
CAB_X0 = T + 26.0
CAB_X1 = CAB_X0 + CABLE_W

OUT = Path(__file__).parent / "stl"


def is_solid(cx, cy, cz):
    """Upside-down print coordinates: z=0 is the flat top rim on the build plate, z=H is the open bottom."""
    if not (0 < cx < OUT_L and 0 < cy < OUT_W and 0 < cz < H):
        return False
    # Top rim (z in [0, RIM_T]) vs outer walls (z in [RIM_T, H])
    if cz < RIM_T:
        if (T + RIM_W) < cx < (OUT_L - T - RIM_W) and (T + RIM_W) < cy < (OUT_W - T - RIM_W):
            return False
    else:
        if T < cx < (OUT_L - T) and T < cy < (OUT_W - T):
            return False
    # Left wall USB cutout (open at z=H, i.e., table bottom)
    if cx < T and USB_Y0 < cy < USB_Y1 and cz > (H - USB_H):
        return False
    # Front wall cable notch (open at z=H, i.e., table bottom)
    if cy < T and CAB_X0 < cx < CAB_X1 and cz > (H - CABLE_H):
        return False
    return True


def build_triangles():
    xs = sorted(set([0.0, T, T + RIM_W, CAB_X0, CAB_X1, OUT_L - T - RIM_W, OUT_L - T, OUT_L]))
    ys = sorted(set([0.0, T, T + RIM_W, USB_Y0, USB_Y1, OUT_W - T - RIM_W, OUT_W - T, OUT_W]))
    zs = sorted(set([0.0, RIM_T, H - USB_H, H - CABLE_H, H]))

    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1
    grid = [
        [
            [is_solid((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, (zs[k] + zs[k + 1]) / 2)
             for k in range(nz)]
            for j in range(ny)
        ]
        for i in range(nx)
    ]

    def solid_at(i, j, k):
        return 0 <= i < nx and 0 <= j < ny and 0 <= k < nz and grid[i][j][k]

    tris = []
    # Emit outward-facing quads (2 tris each) for every boundary face
    for i in range(nx):
        x0, x1 = xs[i], xs[i + 1]
        for j in range(ny):
            y0, y1 = ys[j], ys[j + 1]
            for k in range(nz):
                if not grid[i][j][k]:
                    continue
                z0, z1 = zs[k], zs[k + 1]
                # -X face
                if not solid_at(i - 1, j, k):
                    tris.append(((-1, 0, 0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)))
                    tris.append(((-1, 0, 0), (x0, y0, z0), (x0, y1, z1), (x0, y1, z0)))
                # +X face
                if not solid_at(i + 1, j, k):
                    tris.append(((1, 0, 0), (x1, y0, z0), (x1, y1, z1), (x1, y0, z1)))
                    tris.append(((1, 0, 0), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)))
                # -Y face
                if not solid_at(i, j - 1, k):
                    tris.append(((0, -1, 0), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)))
                    tris.append(((0, -1, 0), (x0, y0, z0), (x1, y0, z1), (x0, y0, z1)))
                # +Y face
                if not solid_at(i, j + 1, k):
                    tris.append(((0, 1, 0), (x0, y1, z0), (x1, y1, z1), (x1, y1, z0)))
                    tris.append(((0, 1, 0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)))
                # -Z face
                if not solid_at(i, j, k - 1):
                    tris.append(((0, 0, -1), (x0, y0, z0), (x1, y1, z0), (x1, y0, z0)))
                    tris.append(((0, 0, -1), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)))
                # +Z face
                if not solid_at(i, j, k + 1):
                    tris.append(((0, 0, 1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)))
                    tris.append(((0, 0, 1), (x0, y0, z1), (x1, y1, z1), (x0, y1, z1)))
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
    edges = {}
    for _, a, b, c in tris:
        for u, v in ((a, b), (b, c), (c, a)):
            edges[(u, v)] = edges.get((u, v), 0) + 1
    bad = sum(1 for (u, v), cnt in edges.items() if cnt != 1 or edges.get((v, u), 0) != 1)
    return bad == 0


def write_binary_stl(path, tris):
    header = b"Dual-Breadboard Ultra-Light Frame (mm, upside-down, 0 supports)".ljust(80, b"\x00")[:80]
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for n, a, b, c in tris:
            f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))


def main():
    tris = build_triangles()
    OUT.mkdir(exist_ok=True)
    out_path = OUT / "frame_dual.stl"
    write_binary_stl(out_path, tris)
    vol_cm3 = signed_volume(tris) / 1000.0
    grams = vol_cm3 * 1.24
    ok = check_watertight(tris)
    print(f"Saved      : {out_path}")
    print(f"Triangles  : {len(tris)}")
    print(f"Watertight : {ok}")
    print(f"Outer size : {OUT_L:.1f} x {OUT_W:.1f} x {H:.1f} mm")
    print(f"Inner size : {IN_L:.1f} x {IN_W:.1f} mm (fits 2x 830-pt breadboards: {BB_L:.1f} x {2*BB_W:.1f} mm)")
    print(f"Volume     : {vol_cm3:.1f} cm3 (~{grams:.0f} g PLA, 0 supports)")


if __name__ == "__main__":
    main()
