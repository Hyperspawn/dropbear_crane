"""The crane as numbers: every dimension, part and mass in one place. The load checks (checks.py), the parts list and the
3D viewer all read this file, so changing a number here changes all three.

Units: metres, kilograms, newtons, pascals. Axes: x along the beam, y along the feet (the robot walks along y, through the
frame), z up. The origin is on the floor at the centre.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

FT = 0.3048
G = 9.81

# ----------------------------------------------------------------------------------------------------------- the rating
WLL_KG = 200.0
"""Working load limit: the most it may lift."""
HOIST_KG = 7.0
"""A 500 kg manual chain hoist (the default lifting device) weighs about this; it hangs below the trolley."""
RIGGING_KG = 3.0
"""Shackle, load cell, lift yoke: an allowance."""
P_DESIGN = 1.5 * G * (WLL_KG + HOIST_KG + RIGGING_KG)
"""Every part is checked with this hanging from the hook (3.09 kN): the rated load, hoist and rigging, times 1.5."""
CATCH_LIMIT = 3000.0
"""The most a caught fall may pull on the hook (checks.catch_force says how to stay under it)."""
H_X = 0.10 * P_DESIGN
"""Sideways load along the beam, at the hook, with the design load. The trolley rolls toward the robot, so this stays small."""
H_Y = 0.30 * P_DESIGN
"""Sideways load across the beam (the walking direction): a rope 17 degrees off vertical, about where the frame would tip."""
BOLT_SHEAR = 1000.0
"""What one M8 bolt into a T-nut may carry sideways. Slip loads are typically 1.5-3 kN at 25 N m; this is the floor."""


@dataclass(frozen=True)
class Material:
    name: str
    yield_pa: float
    e_pa: float
    density: float

    @property
    def allowable(self) -> float:
        """Half the yield strength (a design factor of 2, on top of the 1.5 in P_DESIGN)."""
        return self.yield_pa / 2


ALU_PROFILE = Material("6063-T5 aluminium extrusion", 110e6, 69e9, 2700)
"""110 MPa is the EN 755-2 floor for 6063-T5 (walls over 3 mm). Most T-slot profiles are 130-240 MPa; this is the worst."""
ALU_PLATE = Material("6082-T6 or 6061-T6 aluminium plate", 240e6, 69e9, 2700)
STEEL = Material("S235 steel", 235e6, 200e9, 7850)
BOLT_8_8 = Material("bolt, class 8.8", 640e6, 200e9, 7850)
BOLT_10_9 = Material("bolt, class 10.9", 940e6, 200e9, 7850)


@dataclass(frozen=True)
class Profile:
    """A 40-series T-slot profile (8 mm slot). w x h is the section; 'deep' bending bends the h side."""

    name: str
    w: float
    h: float
    i_deep: float
    i_flat: float
    w_deep: float
    w_flat: float
    kg_m: float
    source: str

    @property
    def area(self) -> float:
        return self.kg_m / ALU_PROFILE.density


P4080 = Profile("40x80", 0.040, 0.080, 58.8e-8, 14.8e-8, 14.5e-6, 7.45e-6, 2.342,
                "Alux 4080, 8 mm slot: the lightest 40x80 found (others are 61-98 cm4)")
P8080 = Profile("80x80", 0.080, 0.080, 124e-8, 124e-8, 31.0e-6, 31.0e-6, 5.07,
                "Systeal 80x80 I-type, 8 mm slot (I 124 cm4, 5.07 kg/m; W = I / 40 mm)")

# ----------------------------------------------------------------------------------------------------------- the frame
CASTER = {"wheel_d": 0.125, "height": 0.160, "plate": (0.100, 0.085), "swivel": 0.038, "rating_kg": 150.0, "mass": 1.6}
"""125 mm polyurethane swivel caster with total lock (stops the wheel and the swivel); 160 mm floor to top plate."""
ANGLE = {"leg": 0.100, "t": 0.010, "width": 0.100}
"""Each caster hangs off a foot end on a 100 mm piece of 100x100x10 steel angle."""
FOOT_L = 1.60
"""The lower foot, casters at its ends."""
UPPER_FOOT_L = 1.45
"""A second 40x80 on top of the foot, under the post. Bolted to the fin, the pair works as one 40x160 beam."""
FOOT_Z = CASTER["height"] + 0.010
FOOT_TOP = FOOT_Z + 2 * P4080.h
POST_L = 1.45
MAST_L = 1.45
X_MAST = 0.980
"""Mast centre to frame centre. The beam spans the two mast centres (1.96 m) and ends flush with their outer faces."""
GLIDE = 0.001
"""A printed glide strip between post and mast."""
X_POST = X_MAST + P4080.w + GLIDE
BEAM_L = 2 * X_MAST + P4080.w
POST_TOP = FOOT_TOP + POST_L
Z_PIN = 1.36
"""The height pin's hole in each post: chest height, the same at every setting. You never need a ladder."""
Z_TOP_GUIDE = POST_TOP - 0.040
"""Two bolts through the post's top run in the mast's outer slots (they come out for the 5 ft setting)."""
MAST_GUIDE = 0.31
"""Two bolts through the mast, this far up from its bottom, run in the post's inner slots."""
KNEE = {"along": 0.40, "down": 0.35, "t": 0.005}
"""Knee plates: on both faces of each beam-mast corner, this far along the beam and down the mast."""
FIN = {"half": 0.28, "top": 1.10, "top_half": 0.05, "t": 0.006}
"""Base fin: one tapered plate on the outer face of each post and both foot profiles."""
TROLLEY = {"length": 0.16, "axle_dx": 0.055, "wheel_d": 0.052, "wheel_w": 0.032, "wheel_y": 0.020, "cheek_t": 0.006,
           "cheek_y": 0.047, "hook_dz": -0.030, "top_dz": 0.140, "bottom_dz": -0.060, "mass": 1.8}
"""Two steel cheeks, two axles, four skateboard wheels (52 mm, 608 bearings) on the beam's top, an M16 hook bar under it."""
HOIST_HEADROOM = 0.30
"""Top hook to bottom hook of a 500 kg chain hoist, fully closed."""
YOKE_ABOVE_HEAD = 0.10
"""The lift yoke's eye sits this far above the robot's head."""
LIFT = 0.20
"""How far a robot is lifted off the floor in the fit rule."""
SETTINGS_FT = (5, 6, 7, 8, 9)

FASTENER_KG = 3.0
"""Bolts, T-nuts, pins, printed parts: an allowance."""

# bolt layouts (frame coordinates of each bolt, used by the checks and the parts list)
FIN_POST_BOLTS = [(y, z) for z in (0.38, 0.52, 0.66, 0.80, 0.94, 1.06) for y in (-0.02, 0.02)]
FIN_FOOT_BOLTS = [(y, z) for z in (FOOT_Z + 0.02, FOOT_Z + 0.06, FOOT_Z + 0.10, FOOT_Z + 0.14) for y in (-0.24, -0.08, 0.08, 0.24)]
KNEE_MAST_BOLTS = [(X_MAST, dz) for dz in (-0.06, -0.17, -0.28)]
KNEE_BEAM_BOLTS = [(x, dz) for dz in (0.02, 0.06) for x in (X_MAST - 0.04, X_MAST - 0.17, X_MAST - 0.30)]


def ft_to_m(ft: float) -> float:
    return ft * FT


def trolley_travel() -> float:
    """How far the trolley's centre can go from the middle before its cheeks meet the knee plates."""
    stop = X_MAST + P4080.w / 2 - KNEE["along"]
    return stop - TROLLEY["length"] / 2 - 0.005


def setting(ft: int) -> dict:
    """Everything that depends on the height setting. H is the beam's underside: the mast tops."""
    h = ft_to_m(ft)
    mast_bottom = h - MAST_L
    hook = h + TROLLEY["hook_dz"]
    lowest_hook = hook - HOIST_HEADROOM
    return {
        "ft": ft,
        "H": h,
        "hook": hook,
        "top": max(h + TROLLEY["top_dz"], POST_TOP),
        "mast_bottom": mast_bottom,
        "hole_from_mast_top": h - Z_PIN,
        "top_guide": h > Z_TOP_GUIDE + 0.04 and mast_bottom < Z_TOP_GUIDE - 0.04,
        "mast_guide_z": mast_bottom + MAST_GUIDE,
        "lowest_hook": lowest_hook,
        "fits_robot": lowest_hook - YOKE_ABOVE_HEAD - LIFT,
    }


SETTINGS = [setting(ft) for ft in SETTINGS_FT]


def pin_holes() -> list[dict]:
    """The mast's pin holes, one per setting, as distances below the mast's top."""
    return [{"ft": s["ft"], "from_top": s["hole_from_mast_top"]} for s in SETTINGS]


# ----------------------------------------------------------------------------------------------------------- geometry
# Every part as a primitive the viewer draws: profiles (T-slot section extruded along an axis), plates (a polygon extruded
# along its normal), cylinders and boxes. Groups: 'base' stands still; 'upper' (beam, masts) has z measured from H;
# 'trolley' has z from H and x from the trolley's position.

def _profile(name, p: Profile, axis, start, length, u, group, caps=()):
    return {"kind": "profile", "name": name, "section": [p.w, p.h], "axis": axis, "start": list(start), "length": length,
            "u": u, "group": group, "caps": list(caps)}


def _plate(name, normal, at, t, points, material, group):
    return {"kind": "plate", "name": name, "normal": normal, "at": at, "t": t, "points": [list(p) for p in points],
            "material": material, "group": group}


def _cyl(name, axis, center, r, length, material, group, **kw):
    return {"kind": "cyl", "name": name, "axis": axis, "center": list(center), "r": r, "length": length,
            "material": material, "group": group, **kw}


def _box(name, center, size, material, group, **kw):
    return {"kind": "box", "name": name, "center": list(center), "size": list(size), "material": material, "group": group, **kw}


def parts() -> list[dict]:
    out: list[dict] = []
    a, t = ANGLE["leg"], ANGLE["t"]
    for s in (-1, 1):
        side = "left" if s < 0 else "right"
        xp, xm = s * X_POST, s * X_MAST
        # ---- base
        out.append(_profile(f"foot {side}", P4080, "y", (xp, -FOOT_L / 2, FOOT_Z + P4080.h / 2), FOOT_L, "x", "base"))
        out.append(_profile(f"upper foot {side}", P4080, "y", (xp, -UPPER_FOOT_L / 2, FOOT_Z + 1.5 * P4080.h), UPPER_FOOT_L, "x", "base",
                            caps=["start", "end"]))
        out.append(_profile(f"post {side}", P4080, "z", (xp, 0.0, FOOT_TOP), POST_L, "x", "base", caps=["end"]))
        xo = s * (X_POST + P4080.w / 2 + FIN["t"] / 2)
        out.append(_plate(f"base fin {side}", "x", xo, FIN["t"], [
            (-FIN["half"], FOOT_Z + 0.002), (FIN["half"], FOOT_Z + 0.002), (FIN["half"], FOOT_TOP),
            (FIN["top_half"], FIN["top"]), (-FIN["top_half"], FIN["top"]), (-FIN["half"], FOOT_TOP)], "plate", "base"))
        for (y, z) in FIN_POST_BOLTS + FIN_FOOT_BOLTS:
            out.append(_cyl("fin bolt", "x", (xo + s * (FIN["t"] / 2 + 0.004), y, z), 0.0065, 0.008, "steel", "base"))
        for e in (-1, 1):
            ye = e * FOOT_L / 2
            cy = e * (FOOT_L / 2 + a / 2)
            out.append(_box("caster angle", (xp, ye + e * t / 2, CASTER["height"] + a / 2), (ANGLE["width"], t, a), "steel", "base"))
            out.append(_box("caster angle", (xp, cy, CASTER["height"] + t / 2), (ANGLE["width"], a, t), "steel", "base"))
            out.append(_box("caster plate", (xp, cy, CASTER["height"] - 0.003), (CASTER["plate"][0], CASTER["plate"][1], 0.006), "caster", "base"))
            out.append(_cyl("caster swivel", "z", (xp, cy, CASTER["height"] - 0.018), 0.030, 0.024, "caster", "base"))
            wy = cy - e * CASTER["swivel"]
            for f in (-1, 1):
                out.append(_box("caster fork", (xp + f * 0.026, (cy + wy) / 2, 0.095), (0.006, 0.07, 0.10), "caster", "base"))
            out.append(_cyl("caster wheel", "x", (xp, wy, CASTER["wheel_d"] / 2), CASTER["wheel_d"] / 2, 0.040, "wheel_dark", "base"))
            out.append(_cyl("caster hub", "x", (xp, wy, CASTER["wheel_d"] / 2), 0.028, 0.044, "caster", "base"))
            out.append(_box("caster pedal", (xp, wy + e * 0.075, 0.115), (0.03, 0.05, 0.008), "caster", "base"))
        # the height pin: through the post and the mast, pulled from outside the frame
        x_in, x_out = X_MAST - P4080.w / 2 - 0.004, X_POST + P4080.w / 2 + 0.012
        out.append(_cyl("height pin", "x", (s * (x_in + x_out) / 2, 0.0, Z_PIN), 0.006, x_out - x_in, "steel", "base"))
        out.append(_box("pin grip", (s * (x_out + 0.012), 0.0, Z_PIN), (0.024, 0.030, 0.012), "printed", "base"))
        for y in (-0.02, 0.02):
            out.append(_cyl("top guide bolt", "x", (s * (X_POST + P4080.w / 2 + 0.004), y, Z_TOP_GUIDE), 0.0065, 0.008,
                            "steel", "base", hide_ft=[5]))
        # ---- upper (z from H)
        out.append(_profile(f"mast {side}", P4080, "z", (xm, 0.0, -MAST_L), MAST_L, "x", "upper"))
        xk = X_MAST + P4080.w / 2
        for e in (-1, 1):
            yk = e * (P8080.w / 2 + KNEE["t"] / 2)
            pts = [(xk, 0.08), (xk - KNEE["along"], 0.08), (xk - KNEE["along"], 0.0), (xk - P4080.w, -KNEE["down"]),
                   (xk, -KNEE["down"])]
            out.append(_plate(f"knee plate {side}", "y", yk, KNEE["t"], [(s * x, z) for x, z in pts], "plate", "upper"))
            for (x, z) in KNEE_MAST_BOLTS + KNEE_BEAM_BOLTS:
                out.append(_cyl("knee bolt", "y", (s * x, yk + e * (KNEE["t"] / 2 + 0.004), z), 0.0065, 0.008, "steel", "upper"))
        for y in (-0.02, 0.02):
            out.append(_cyl("beam bolt", "z", (xm, y, P8080.h + 0.004), 0.0065, 0.008, "steel", "upper"))
            out.append(_cyl("mast guide bolt", "x", (s * (X_MAST - P4080.w / 2 - 0.004), y, -MAST_L + MAST_GUIDE), 0.0065,
                            0.008, "steel", "upper"))
        for hole in pin_holes():
            out.append(_cyl("pin hole", "x", (s * (X_MAST - P4080.w / 2 - 0.0004), 0.0, -hole["from_top"]), 0.0062, 0.001,
                            "hole", "upper", ft=hole["ft"]))
    out.append(_profile("beam", P8080, "x", (-BEAM_L / 2, 0.0, P8080.h / 2), BEAM_L, "y", "upper", caps=["start", "end"]))
    # ---- trolley (z from H, x from the trolley)
    tr = TROLLEY
    zc = (tr["top_dz"] + tr["bottom_dz"]) / 2
    for e in (-1, 1):
        out.append(_box("trolley cheek", (0.0, e * tr["cheek_y"], zc), (tr["length"], tr["cheek_t"], tr["top_dz"] - tr["bottom_dz"]),
                        "steel_dark", "trolley"))
        for f in (-1, 1):
            out.append(_box("glide pad", (f * tr["axle_dx"], e * (P8080.w / 2 + 0.0025), 0.04), (0.03, 0.003, 0.03), "printed", "trolley"))
            out.append(_box("bumper", (f * (tr["length"] / 2 + 0.003), e * tr["cheek_y"], zc), (0.006, 0.014, 0.05), "printed", "trolley"))
    za = P8080.h + tr["wheel_d"] / 2
    for f in (-1, 1):
        out.append(_cyl("axle", "y", (f * tr["axle_dx"], 0.0, za), 0.004, 2 * tr["cheek_y"] + 0.02, "steel", "trolley"))
        for e in (-1, 1):
            out.append(_cyl("wheel", "y", (f * tr["axle_dx"], e * tr["wheel_y"], za), tr["wheel_d"] / 2, tr["wheel_w"], "wheel", "trolley"))
    out.append(_cyl("hook bar", "y", (0.0, 0.0, tr["hook_dz"]), 0.008, 2 * tr["cheek_y"] + 0.03, "steel", "trolley"))
    return out


def height_marks() -> list[dict]:
    """The numbers on the masts' front faces: the one beside the pin is the setting you are at."""
    return [{"ft": h["ft"], "z": -h["from_top"]} for h in pin_holes()]


# ----------------------------------------------------------------------------------------------------------- mass
def _polygon_area(points) -> float:
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))) / 2


def _part_mass(p: dict) -> float:
    if p["kind"] == "profile":
        return p["length"] * (P8080.kg_m if p["section"][0] == P8080.w else P4080.kg_m)
    if p["kind"] == "plate":
        rho = ALU_PLATE.density if p["material"] == "plate" else STEEL.density
        return _polygon_area(p["points"]) * p["t"] * rho
    if p["name"] == "caster angle":
        return p["size"][0] * p["size"][1] * p["size"][2] * STEEL.density
    return 0.0


def mass_properties(ft: int, with_hoist: bool = True) -> dict:
    """Frame mass and the height of its centre of mass at a setting (casters, trolley, hoist and fasteners included)."""
    s = setting(ft)
    m, mz = 0.0, 0.0
    for p in parts():
        pm = _part_mass(p)
        if pm == 0.0:
            continue
        if p["kind"] == "profile":
            z = p["start"][2] + (p["length"] / 2 if p["axis"] == "z" else 0.0)
        elif p["kind"] == "plate":
            z = sum(q[1] for q in p["points"]) / len(p["points"])
        else:
            z = p["center"][2]
        if p["group"] != "base":
            z += s["H"]
        m += pm
        mz += pm * z
    extras = [(4 * CASTER["mass"], CASTER["height"] / 2), (TROLLEY["mass"], s["H"] + 0.04), (FASTENER_KG, 0.9)]
    if with_hoist:
        extras.append((HOIST_KG, s["hook"] - 0.15))
    for em, ez in extras:
        m += em
        mz += em * ez
    return {"mass": m, "cg_z": mz / m}


def footprint() -> dict:
    x = X_POST + P4080.w / 2 + FIN["t"]
    y = FOOT_L / 2 + ANGLE["t"] + ANGLE["leg"]
    return {"x": 2 * x, "y": 2 * y, "wheelbase_x": 2 * X_POST, "wheelbase_y": FOOT_L + 2 * ANGLE["t"] + ANGLE["leg"],
            "corridor": 2 * (X_MAST - P4080.w / 2)}


def cut_list() -> list[dict]:
    holes = ", ".join(f"{h['from_top'] * 1000:.0f}" for h in pin_holes())
    return [
        {"profile": P8080.name, "length_mm": round(BEAM_L * 1000), "qty": 1, "role": "beam",
         "work": "two 8.5 mm holes down through each end, 20 mm from the end, 20 mm either side of the middle (to the masts)"},
        {"profile": P4080.name, "length_mm": round(MAST_L * 1000), "qty": 2, "role": "masts",
         "work": f"top end tapped M8 (both cores); 12.2 mm pin holes across the 80 mm faces at {holes} mm from the top; two 8.5 mm "
                 f"holes across at {MAST_GUIDE * 1000:.0f} mm from the bottom, 20 mm either side of the middle"},
        {"profile": P4080.name, "length_mm": round(POST_L * 1000), "qty": 2, "role": "posts",
         "work": f"bottom end tapped M8 (both cores); one 12.2 mm pin hole across at {(Z_PIN - FOOT_TOP) * 1000:.0f} mm from the bottom; "
                 f"two 8.5 mm holes across at 40 mm from the top, 20 mm either side of the middle"},
        {"profile": P4080.name, "length_mm": round(UPPER_FOOT_L * 1000), "qty": 2, "role": "upper feet",
         "work": "two 8.5 mm holes down through the middle, 20 mm either side of the centre"},
        {"profile": P4080.name, "length_mm": round(FOOT_L * 1000), "qty": 2, "role": "feet",
         "work": "both ends tapped M8 (both cores); two 8.5 mm holes down through the middle, 20 mm either side of the centre"},
    ]


def bom() -> list[dict]:
    """Every bought or made part, with how many."""
    fin_bolts = len(FIN_POST_BOLTS) + len(FIN_FOOT_BOLTS)
    knee_bolts = len(KNEE_MAST_BOLTS) + len(KNEE_BEAM_BOLTS)
    tnut_bolts = 2 * fin_bolts + 4 * knee_bolts + 8
    return [
        {"part": "80x80 T-slot profile, 8 mm slot, 2000 mm", "qty": 1, "kind": "profile"},
        {"part": "40x80 T-slot profile, 8 mm slot (1450 mm x6, 1600 mm x2)", "qty": 8, "kind": "profile"},
        {"part": "base fin, 6 mm 6082-T6 / 6061-T6 aluminium plate", "qty": 2, "kind": "plate"},
        {"part": "knee plate, 5 mm 6082-T6 / 6061-T6 aluminium plate", "qty": 4, "kind": "plate"},
        {"part": "trolley cheek, 6 mm steel, 160 x 200 mm", "qty": 2, "kind": "plate"},
        {"part": "caster bracket, 100x100x10 steel angle, 100 mm long", "qty": 4, "kind": "steel"},
        {"part": "caster, 125 mm polyurethane, swivel, total lock, rated 150 kg or more", "qty": 4, "kind": "bought"},
        {"part": "height pin, 12 mm ball-lock (quick-release), 90 mm grip, with lanyard", "qty": 2, "kind": "bought"},
        {"part": "skateboard wheel 52-54 mm, 99A, with 2 x 608 bearings", "qty": 4, "kind": "bought"},
        {"part": "M8 x 110 bolt, class 10.9 (trolley axles) + nyloc nut + steel spacer sleeves", "qty": 2, "kind": "fastener"},
        {"part": "M16 x 120 bolt, class 8.8 (hook bar) + nyloc nut", "qty": 1, "kind": "fastener"},
        {"part": "M8 x 16 bolt + M8 T-nut, 8 mm slot (plates)", "qty": tnut_bolts, "kind": "fastener"},
        {"part": "M8 x 55 bolt + M8 T-nut (mast guides)", "qty": 8, "kind": "fastener"},
        {"part": "M8 x 100 bolt (beam to masts)", "qty": 4, "kind": "fastener"},
        {"part": "M8 x 180 bolt (posts through both feet)", "qty": 4, "kind": "fastener"},
        {"part": "M8 x 25 bolt (caster brackets into foot ends)", "qty": 8, "kind": "fastener"},
        {"part": "M10 x 25 bolt + nyloc nut (casters to brackets)", "qty": 16, "kind": "fastener"},
        {"part": "500 kg manual chain hoist, top hook, 3 m lift", "qty": 1, "kind": "bought"},
    ]


def polygon_area(points) -> float:
    return _polygon_area([tuple(p) for p in points])


def plate_masses() -> dict:
    return {p["name"]: _part_mass(p) for p in parts() if p["kind"] == "plate"}


def profile_total_length() -> float:
    return sum(p["length"] for p in parts() if p["kind"] == "profile")


if __name__ == "__main__":
    for s in SETTINGS:
        mp = mass_properties(s["ft"])
        print(f"{s['ft']} ft: H {s['H']:.3f}  top {s['top']:.3f}  hook {s['hook']:.3f}  fits {s['fits_robot']:.2f} m  "
              f"mass {mp['mass']:.1f} kg  cg {mp['cg_z']:.2f}  top guide {s['top_guide']}")
    print(footprint(), round(trolley_travel(), 3), round(math.fsum([0]), 1))
