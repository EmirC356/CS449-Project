"""DEEP TOP LID FOR DUAL-BREADBOARD FRAME (pure Python, zero deps).

Matches frame_dual.stl (170.7 x 114.8 mm) with 18.0 mm tall perimeter riser walls
for generous jumper-wire & component headroom (33.5 mm total above breadboards),
plus 4 inner corner locating L-tabs that drop 3.6 mm into frame_dual's top opening
(0.4 mm clearance per side) so the lid never slides off.

Designed for taping components onto/under the lid:
- 3 button mounting zones (Request, Defer, Silence) with 10 x 6 mm wire pass-through slots
  directly behind each button so jumper wires drop straight down to the breadboards.
- Potentiometer mounting hole (7.6 mm dia, fits standard WH148 M7 bushing; shaft pokes up,
  body tapes underneath or secures with nut).
- RGB LED hole (5.6 mm dia, fits standard 5 mm LED dome from underneath).
- Vibration module locating frame on the underside (front-left palm rest, fits 31 x 22 mm PCB)
  + a 10 x 6 mm wire slot behind it (works whether taped underneath or on top).
- Exported upside-down (flat top face on the build plate at z=0) -> ZERO overhangs, ZERO supports.

    python hardware/enclosure/lid_dual.py

Writes stl/lid_dual.stl.
"""

from pathlib import Path
import math
import struct

# ============================================================== PARAMETERS (mm)
# Must match frame_dual.py
BB_L = 165.1
BB_W = 54.6
CL = 1.2
T = 1.6
RIM_W = 4.0

IN_L = BB_L + 2 * CL            # 167.5
IN_W = 2 * BB_W + 2 * CL        # 111.6
OUT_L = IN_L + 2 * T            # 170.7
OUT_W = IN_W + 2 * T            # 114.8

# Lid geometry
LID_T = 2.0                     # top plate thickness
RISE_H = 26.0                   # extra vertical headroom above frame_dual (taller than frame_dual's 24 mm)
WALL_T = 1.6                    # outer riser wall thickness (flush with frame_dual's 1.6 mm wall)
FIT = 0.4                       # clearance between corner locating tabs and frame_dual inner rim
TAB_T = 1.6                     # corner locating L-tab thickness
TAB_LEN = 10.0                  # corner locating L-tab arm length
SKIRT_H = 5.0                   # how far the 4 corner L-tabs drop into frame_dual's top opening

# Inner opening of frame_dual's top rim is [T+RIM_W, OUT_L-T-RIM_W] x [T+RIM_W, OUT_W-T-RIM_W]
SK_X0 = T + RIM_W + FIT         # 6.0
SK_X1 = OUT_L - T - RIM_W - FIT # 164.7
SK_Y0 = T + RIM_W + FIT         # 6.0
SK_Y1 = OUT_W - T - RIM_W - FIT # 108.8

# Component layout in RIGHT-SIDE-UP user coordinates:
#   X = 0 is LEFT (USB side), X = OUT_L is RIGHT
#   Y = 0 is FRONT (user / palm rest), Y = OUT_W is BACK
# Note: when flipped upside-down for printing (around X axis), y_print = OUT_W - y_user.

# 3 Button wire pass-through slots (10 x 6 mm) directly behind each button tape zone (Y ~ 66)
SLOT_W = 10.0
SLOT_H = 6.0
BTN_XS = [32.0, 64.0, 96.0]     # Request, Defer, Silence
BTN_SLOT_Y0 = 76.0              # slot Y range: [76.0, 82.0]

# Vibration module (front-left palm rest)
VIB_CX, VIB_CY = 42.0, 26.0
VIB_IN_L, VIB_IN_W = 32.5, 23.5 # fits 31 x 22 mm vibration PCB with tape clearance
VIB_WALL = 1.6
VIB_FRAME_H = 2.0               # shallow locating border on underside
VIB_SLOT_X0 = VIB_CX - SLOT_W / 2
VIB_SLOT_Y0 = 42.0              # wire pass-through slot right behind vibration zone

# Circular holes (in user coordinates)
POT_CX, POT_CY, POT_D = 140.0, 60.0, 7.6   # WH148 M7 bushing (7.0 mm + 0.6 mm fit)
LED_CX, LED_CY, LED_D = 118.0, 90.0, 5.6   # 5 mm RGB LED dome

CIRCLE_TILE_HALF = 7.0          # square tile half-size around each circular hole (14 x 14 mm)
CIRCLE_SEG = 48                 # must be divisible by 4

OUT = Path(__file__).parent / "stl"


def to_print_y(y_user):
    """Flip around X axis so top face lies on build plate (z=0) and flips cleanly onto frame_dual."""
    return OUT_W - y_user


def build_triangles():
    # Convert all Y coordinates to print coordinates (upside-down: z=0 is top face, z>0 goes down into box)
    # Rectangular through-holes (wire slots) in print coords: (x0, y0, x1, y1)
    rect_holes = []
    for bx in BTN_XS:
        y_lo = to_print_y(BTN_SLOT_Y0 + SLOT_H)
        y_hi = to_print_y(BTN_SLOT_Y0)
        rect_holes.append((bx - SLOT_W / 2, y_lo, bx + SLOT_W / 2, y_hi))
    # Vibration wire slot
    rect_holes.append((
        VIB_SLOT_X0,
        to_print_y(VIB_SLOT_Y0 + SLOT_H),
        VIB_SLOT_X0 + SLOT_W,
        to_print_y(VIB_SLOT_Y0),
    ))

    # Circular through-holes in print coords: (cx, cy, radius, x0, y0, x1, y1)
    circ_holes = []
    for cx, cy_u, dia in ((POT_CX, POT_CY, POT_D), (LED_CX, LED_CY, LED_D)):
        cy = to_print_y(cy_u)
        r = dia / 2.0
        circ_holes.append((
            cx, cy, r,
            cx - CIRCLE_TILE_HALF, cy - CIRCLE_TILE_HALF,
            cx + CIRCLE_TILE_HALF, cy + CIRCLE_TILE_HALF,
        ))

    # Vibration frame bounds in print coords
    vf_ox0 = VIB_CX - VIB_IN_L / 2 - VIB_WALL
    vf_ox1 = VIB_CX + VIB_IN_L / 2 + VIB_WALL
    vf_oy0 = to_print_y(VIB_CY + VIB_IN_W / 2 + VIB_WALL)
    vf_oy1 = to_print_y(VIB_CY - VIB_IN_W / 2 - VIB_WALL)
    vf_ix0 = VIB_CX - VIB_IN_L / 2
    vf_ix1 = VIB_CX + VIB_IN_L / 2
    vf_iy0 = to_print_y(VIB_CY + VIB_IN_W / 2)
    vf_iy1 = to_print_y(VIB_CY - VIB_IN_W / 2)

    # Collect all grid coordinates
    xs_set = {
        0.0, WALL_T, OUT_L - WALL_T, OUT_L,
        SK_X0, SK_X0 + TAB_T, SK_X0 + TAB_LEN,
        SK_X1 - TAB_LEN, SK_X1 - TAB_T, SK_X1,
        vf_ox0, vf_ix0, vf_ix1, vf_ox1,
    }
    ys_set = {
        0.0, WALL_T, OUT_W - WALL_T, OUT_W,
        SK_Y0, SK_Y0 + TAB_T, SK_Y0 + TAB_LEN,
        SK_Y1 - TAB_LEN, SK_Y1 - TAB_T, SK_Y1,
        vf_oy0, vf_iy0, vf_iy1, vf_oy1,
    }
    for x0, y0, x1, y1 in rect_holes:
        xs_set.update((x0, x1))
        ys_set.update((y0, y1))
    for _, _, _, x0, y0, x1, y1 in circ_holes:
        xs_set.update((x0, x1))
        ys_set.update((y0, y1))

    xs = sorted(xs_set)
    ys = sorted(ys_set)
    zs = sorted({0.0, LID_T, LID_T + VIB_FRAME_H, LID_T + RISE_H, LID_T + RISE_H + SKIRT_H})

    # Verify that each circular hole tile is a SINGLE grid cell (no interior grid lines crossing it)
    for idx, (cx, cy, r, x0, y0, x1, y1) in enumerate(circ_holes):
        ix0, ix1 = xs.index(x0), xs.index(x1)
        iy0, iy1 = ys.index(y0), ys.index(y1)
        if ix1 - ix0 != 1 or iy1 - iy0 != 1:
            raise RuntimeError(
                f"Circular hole {idx} tile is split by another feature's grid line "
                f"(dx={ix1-ix0}, dy={iy1-iy0}). Adjust coordinates so tiles don't overlap in X/Y projection."
            )

    nx, ny, nz = len(xs) - 1, len(ys) - 1, len(zs) - 1

    def in_rect_hole(x, y):
        for x0, y0, x1, y1 in rect_holes:
            if x0 < x < x1 and y0 < y < y1:
                return True
        return False

    def circ_hole_for_cell(i, j):
        x0, x1, y0, y1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
        for ch in circ_holes:
            if abs(x0 - ch[3]) < 1e-6 and abs(x1 - ch[5]) < 1e-6 and abs(y0 - ch[4]) < 1e-6 and abs(y1 - ch[6]) < 1e-6:
                return ch
        return None

    def is_solid(i, j, k):
        cx = (xs[i] + xs[i + 1]) / 2.0
        cy = (ys[j] + ys[j + 1]) / 2.0
        cz = (zs[k] + zs[k + 1]) / 2.0

        # Circular hole cells are handled specially for k == 0 (top plate) and empty above
        if circ_hole_for_cell(i, j) is not None:
            return False

        # Base lid plate: z in [0, LID_T]
        if cz < LID_T:
            return not in_rect_hole(cx, cy)

        # Outer perimeter riser walls: z in [LID_T, LID_T + RISE_H]
        if cz < LID_T + RISE_H:
            if not (WALL_T < cx < OUT_L - WALL_T and WALL_T < cy < OUT_W - WALL_T):
                return True

        # 4 inner corner locating L-tabs: z in [LID_T, LID_T + RISE_H + SKIRT_H]
        # Grow straight up from the top plate -> zero overhangs, drop SKIRT_H into frame_dual
        if cz < LID_T + RISE_H + SKIRT_H:
            in_outer = (SK_X0 < cx < SK_X1) and (SK_Y0 < cy < SK_Y1)
            in_inner = (SK_X0 + TAB_T < cx < SK_X1 - TAB_T) and (SK_Y0 + TAB_T < cy < SK_Y1 - TAB_T)
            near_x_corner = (cx < SK_X0 + TAB_LEN) or (cx > SK_X1 - TAB_LEN)
            near_y_corner = (cy < SK_Y0 + TAB_LEN) or (cy > SK_Y1 - TAB_LEN)
            if in_outer and not in_inner and near_x_corner and near_y_corner:
                return True

        # Vibration module locating frame: z in [LID_T, LID_T + VIB_FRAME_H]
        if cz < LID_T + VIB_FRAME_H:
            in_vo = (vf_ox0 < cx < vf_ox1) and (vf_oy0 < cy < vf_oy1)
            in_vi = (vf_ix0 < cx < vf_ix1) and (vf_iy0 < cy < vf_iy1)
            if in_vo and not in_vi:
                return True

        return False

    # Build grid
    grid = [[[is_solid(i, j, k) for k in range(nz)] for j in range(ny)] for i in range(nx)]

    # Mark circular-hole cells as "filled on outer boundary" for k == 0 so adjacent cells
    # don't emit internal faces against the circular-hole tile!
    circ_cells = set()
    for i in range(nx):
        for j in range(ny):
            if circ_hole_for_cell(i, j) is not None:
                circ_cells.add((i, j))

    def solid_for_neighbor(i, j, k):
        if not (0 <= i < nx and 0 <= j < ny and 0 <= k < nz):
            return False
        if k == 0 and (i, j) in circ_cells:
            return True
        return grid[i][j][k]

    tris = []

    # 1. Emit rectilinear voxel faces
    for i in range(nx):
        x0, x1 = xs[i], xs[i + 1]
        for j in range(ny):
            y0, y1 = ys[j], ys[j + 1]
            for k in range(nz):
                if not grid[i][j][k]:
                    continue
                z0, z1 = zs[k], zs[k + 1]
                # -X face
                if not solid_for_neighbor(i - 1, j, k):
                    tris.append(((-1, 0, 0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)))
                    tris.append(((-1, 0, 0), (x0, y0, z0), (x0, y1, z1), (x0, y1, z0)))
                # +X face
                if not solid_for_neighbor(i + 1, j, k):
                    tris.append(((1, 0, 0), (x1, y0, z0), (x1, y1, z1), (x1, y0, z1)))
                    tris.append(((1, 0, 0), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)))
                # -Y face
                if not solid_for_neighbor(i, j - 1, k):
                    tris.append(((0, -1, 0), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)))
                    tris.append(((0, -1, 0), (x0, y0, z0), (x1, y0, z1), (x0, y0, z1)))
                # +Y face
                if not solid_for_neighbor(i, j + 1, k):
                    tris.append(((0, 1, 0), (x0, y1, z0), (x1, y1, z1), (x1, y1, z0)))
                    tris.append(((0, 1, 0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)))
                # -Z face
                if not solid_for_neighbor(i, j, k - 1):
                    tris.append(((0, 0, -1), (x0, y0, z0), (x1, y1, z0), (x1, y0, z0)))
                    tris.append(((0, 0, -1), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)))
                # +Z face
                if not solid_for_neighbor(i, j, k + 1):
                    tris.append(((0, 0, 1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)))
                    tris.append(((0, 0, 1), (x0, y0, z1), (x1, y1, z1), (x0, y1, z1)))

    # 2. Emit circular-hole tiles (z in [0, LID_T]), seamlessly stitched to neighbors
    z0, z1 = 0.0, LID_T
    q = CIRCLE_SEG // 4
    for (i, j) in circ_cells:
        cx, cy, r, x0, y0, x1, y1 = circ_hole_for_cell(i, j)
        # 4 square corners in CCW order: BL, BR, TR, TL
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        # Circle vertices starting at -135 deg (pointing toward BL corner), going CCW
        cpts = [
            (cx + r * math.cos(math.radians(-135.0 + 360.0 * s / CIRCLE_SEG)),
             cy + r * math.sin(math.radians(-135.0 + 360.0 * s / CIRCLE_SEG)))
            for s in range(CIRCLE_SEG)
        ]

        # Triangulate the 2D annulus (CCW for +Z top face, reversed for -Z bottom face):
        # For each of the 4 sides s_idx = 0..3 connecting corner[s_idx] -> corner[(s_idx+1)%4]:
        #   - fan from corner[s_idx] to circle points [s_idx*q .. s_idx*q + q//2]
        #   - bridge triangle (corner[s_idx], corner[next], circle[s_idx*q + q//2])
        #   - fan from corner[next] to circle points [s_idx*q + q//2 .. (s_idx+1)*q]
        half_q = q // 2
        annulus_2d = []
        for s_idx in range(4):
            ca = corners[s_idx]
            cb = corners[(s_idx + 1) % 4]
            i_start = s_idx * q
            i_mid = i_start + half_q
            i_end = (s_idx + 1) * q

            for k_idx in range(i_start, i_mid):
                p0 = cpts[k_idx % CIRCLE_SEG]
                p1 = cpts[(k_idx + 1) % CIRCLE_SEG]
                annulus_2d.append((ca, p1, p0))

            annulus_2d.append((ca, cb, cpts[i_mid % CIRCLE_SEG]))

            for k_idx in range(i_mid, i_end):
                p0 = cpts[k_idx % CIRCLE_SEG]
                p1 = cpts[(k_idx + 1) % CIRCLE_SEG]
                annulus_2d.append((cb, p1, p0))

        # Top face (+Z) and bottom face (-Z)
        for a, b, c in annulus_2d:
            tris.append(((0, 0, 1), (a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1)))
            tris.append(((0, 0, -1), (a[0], a[1], z0), (c[0], c[1], z0), (b[0], b[1], z0)))

        # Inner cylindrical hole wall (normals point inward toward hole center)
        for s in range(CIRCLE_SEG):
            p0 = cpts[s]
            p1 = cpts[(s + 1) % CIRCLE_SEG]
            mx = (p0[0] + p1[0]) / 2.0 - cx
            my = (p0[1] + p1[1]) / 2.0 - cy
            L = math.hypot(mx, my) or 1.0
            nrm = (-mx / L, -my / L, 0.0)
            tris.append((nrm, (p0[0], p0[1], z0), (p0[0], p0[1], z1), (p1[0], p1[1], z1)))
            tris.append((nrm, (p0[0], p0[1], z0), (p1[0], p1[1], z1), (p1[0], p1[1], z0)))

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
    header = b"Dual-Breadboard Top Lid (mm, upside-down, 0 supports)".ljust(80, b"\x00")[:80]
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for n, a, b, c in tris:
            f.write(struct.pack("<12fH", *n, *a, *b, *c, 0))


def main():
    tris = build_triangles()
    OUT.mkdir(exist_ok=True)
    out_path = OUT / "lid_dual.stl"
    write_binary_stl(out_path, tris)
    vol_cm3 = signed_volume(tris) / 1000.0
    grams = vol_cm3 * 1.24
    ok, bad = check_watertight(tris)
    print(f"Saved      : {out_path}")
    print(f"Triangles  : {len(tris)}")
    print(f"Watertight : {ok} (bad edges: {bad})")
    print(f"Outer size : {OUT_L:.1f} x {OUT_W:.1f} x {LID_T + RISE_H:.1f} mm (+ {SKIRT_H:.1f} mm corner locating tabs)")
    print(f"Extra room : +{RISE_H:.1f} mm above frame_dual (total ~{15.5 + RISE_H:.1f} mm above breadboards)")
    print(f"Tabs fit   : {SK_X1 - SK_X0:.1f} x {SK_Y1 - SK_Y0:.1f} mm inside frame_dual opening (159.5 x 103.6 mm)")
    print(f"Volume     : {vol_cm3:.1f} cm3 (~{grams:.0f} g PLA, 0 supports)")


if __name__ == "__main__":
    main()
