"""Load checks. Every part is checked with P_DESIGN on the hook plus the sideways loads H_X and H_Y, at every height
setting, and the worst setting is reported. Stresses must stay under half the yield strength (Material.allowable).

Then two things that are not about strength: how far the rope may lean before the frame tips, and how hard a falling
robot pulls when the rope catches it.

    python -m crane.checks            # prints the report; exit code 1 if anything fails
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass

from . import design as d


@dataclass
class Check:
    name: str
    value: float
    limit: float
    unit: str
    where: str = ""
    note: str = ""

    @property
    def use(self) -> float:
        return self.value / self.limit

    @property
    def ok(self) -> bool:
        return self.use <= 1.0


def bolt_group_max(bolts: list[tuple[float, float]], moment: float, shear: tuple[float, float] = (0.0, 0.0)) -> float:
    """Largest bolt force in a group carrying a moment about its centroid and a shear (the elastic method)."""
    n = len(bolts)
    cx = sum(b[0] for b in bolts) / n
    cy = sum(b[1] for b in bolts) / n
    polar = sum((x - cx) ** 2 + (y - cy) ** 2 for x, y in bolts)
    worst = 0.0
    for x, y in bolts:
        fx = shear[0] / n - moment * (y - cy) / polar
        fy = shear[1] / n + moment * (x - cx) / polar
        worst = max(worst, math.hypot(fx, fy))
    return worst


def _upper_weight() -> float:
    m = sum(d._part_mass(p) for p in d.parts() if p["group"] != "base")
    return (m + d.TROLLEY["mass"]) * d.G


Z_BASE = d.FOOT_Z + d.P4080.h / 2
"""Where the portal's columns are taken as pinned (the foot's centre line)."""
PIN_D = 0.012
PIN_SHEAR_ALLOWABLE = 0.5 * 0.577 * 400e6
"""Ball-lock pins are hardened stainless (17-4PH, ~800 MPa); half of 400 MPa in shear is well inside any of them."""
WALL = 0.0022
"""Profile wall a pin or bolt bears on (each outer wall of a 40-series profile is 2.2 mm or more)."""
BEARING_ALLOWABLE = 1.5 * d.ALU_PROFILE.allowable
BOLT_PULL = 2500.0
"""What one M8 T-nut may carry pulling out of its slot (typical pull-out strength is 5 kN or more)."""
TAPPED_PULL = 4000.0
"""What an M8 bolt in a tapped profile core may carry in tension (thread strip in 6063 is about 12 kN at 15 mm)."""


def structure() -> list[Check]:
    out: list[Check] = []
    alu, plate, steel = d.ALU_PROFILE.allowable, d.ALU_PLATE.allowable, d.STEEL.allowable
    P = d.P_DESIGN
    span = 2 * d.X_MAST
    w_beam = d.P8080.kg_m * d.G
    n_col = P / 2 + _upper_weight() / 2
    worst = max(d.SETTINGS, key=lambda s: s["H"])
    tag = f"{worst['ft']} ft"

    # beam
    m = P * span / 4 + w_beam * span ** 2 / 8 + d.TROLLEY["mass"] * d.G * span / 4
    out.append(Check("beam bending, trolley in the middle", m / d.P8080.w_deep / 1e6, alu / 1e6, "MPa"))
    load = (d.WLL_KG + d.HOIST_KG) * d.G
    e_i = d.ALU_PROFILE.e_pa * d.P8080.i_deep
    sag = load * span ** 3 / (48 * e_i) + 5 * w_beam * span ** 4 / (384 * e_i)
    out.append(Check("beam sag with 200 kg (limit span / 400)", sag * 1000, span / 400 * 1000, "mm"))

    # the portal across the beam: knees and masts (sideways along the beam, H_X)
    def knee_moment(s):
        return d.H_X * (s["hook"] - Z_BASE) / 2

    mk = knee_moment(worst)
    hb = worst["H"] - Z_BASE
    m_mast = mk * (hb - d.KNEE["down"]) / hb
    out.append(Check("mast bending along the beam, below the knee plates", (m_mast / d.P4080.w_flat + n_col / d.P4080.area) / 1e6,
                     alu / 1e6, "MPa", tag))
    out.append(Check("knee plate bolts, mast side", bolt_group_max([(z, x) for x, z in d.KNEE_MAST_BOLTS], mk / 2), d.BOLT_SHEAR, "N",
                     tag, "two plates per corner; per bolt, sideways"))
    out.append(Check("knee plate bolts, beam side", bolt_group_max(d.KNEE_BEAM_BOLTS, mk / 2), d.BOLT_SHEAR, "N", tag))
    e_col = math.pi ** 2 * d.ALU_PROFILE.e_pa * d.P4080.i_flat / (2 * hb) ** 2
    out.append(Check("column buckling, swaying along the beam (one profile counted)", n_col, e_col / 2, "N", tag,
                     "Euler, both ends free to sway (K = 2), half of it allowed"))

    # across the beam (H_Y, the walking direction): posts, masts, guides, pin, fins, feet
    hy = d.H_Y / 2
    for s in d.SETTINGS:
        s["support_z"] = d.Z_TOP_GUIDE if s["top_guide"] else d.Z_PIN
    m_post = hy * (worst["hook"] - d.FIN["top"])
    out.append(Check("post bending across the beam, at the fin's top", (m_post / d.P4080.w_deep + n_col / d.P4080.area) / 1e6,
                     alu / 1e6, "MPa", tag))
    s_m = max(d.SETTINGS, key=lambda s: s["hook"] - s["support_z"])
    m_m = hy * (s_m["hook"] - s_m["support_z"])
    out.append(Check("mast bending across the beam, above the post", (m_m / d.P4080.w_deep + n_col / d.P4080.area) / 1e6, alu / 1e6,
                     "MPa", f"{s_m['ft']} ft"))

    guide, pin_side, pull = 0.0, 0.0, 0.0
    for s in d.SETTINGS:
        if s["top_guide"]:
            f = hy * (s["hook"] - d.Z_PIN) / (d.Z_TOP_GUIDE - d.Z_PIN)
        else:
            f = hy * (s["hook"] - d.Z_PIN) / (d.Z_PIN - s["mast_guide_z"])
        guide = max(guide, f / 2)
        pin_side = max(pin_side, abs(f - hy))
        # bending along the beam: the mast hands its moment to the post as a pull on the guide bolts
        hb_s = s["H"] - Z_BASE
        m_over = knee_moment(s) * max(0.0, min(d.POST_TOP, s["H"]) - Z_BASE) / hb_s
        arm = (d.Z_TOP_GUIDE - d.Z_PIN) if s["top_guide"] else (d.Z_PIN - s["mast_guide_z"])
        pull = max(pull, m_over / arm / 2)
    out.append(Check("guide bolts, sideways (across the slot)", guide, d.BOLT_SHEAR, "N", "worst setting",
                     "the mast leans on the pin and one guide pair"))
    out.append(Check("guide bolts, pulling out of the slot", pull, BOLT_PULL, "N", "worst setting"))
    v_pin = math.hypot(n_col, pin_side)
    out.append(Check("height pin, shear", v_pin / (math.pi * PIN_D ** 2 / 4) / 1e6, PIN_SHEAR_ALLOWABLE / 1e6, "MPa", "worst setting"))
    out.append(Check("height pin, bearing on the profile walls", v_pin / (2 * WALL * PIN_D) / 1e6, BEARING_ALLOWABLE / 1e6, "MPa",
                     "worst setting", "two 2.2 mm walls per profile counted, not the inner webs"))

    def base_moment(z):
        return hy * (worst["hook"] - z)

    post_bolts = d.FIN_POST_BOLTS
    zc = sum(z for _, z in post_bolts) / len(post_bolts)
    out.append(Check("base fin bolts, post side", bolt_group_max(post_bolts, base_moment(zc), (hy, 0.0)), d.BOLT_SHEAR, "N", tag))
    out.append(Check("base fin bolts, foot side", bolt_group_max(d.FIN_FOOT_BOLTS, base_moment(Z_BASE), (hy, 0.0)), d.BOLT_SHEAR, "N", tag))
    wf = 2 * d.FIN["half"]
    out.append(Check("base fin plate, bending where it meets the foot", base_moment(d.FOOT_TOP) / (d.FIN["t"] * wf ** 2 / 6) / 1e6,
                     plate / 1e6, "MPa", tag))

    share = 0.5 + d.trolley_travel() / (2 * d.X_POST)
    frame_w = d.mass_properties(worst["ft"], with_hoist=False)["mass"] * d.G
    r_side = P * share + frame_w / 2
    # the two foot profiles, bolted to the fin, bend as one 40x160 section under the post; past the upper foot, the lower alone
    wheel_y = d.footprint()["wheelbase_y"] / 2
    r_end = r_side / 2 + base_moment(Z_BASE) / (2 * wheel_y)
    i_pair = 2 * (d.P4080.i_deep + d.P4080.area * (d.P4080.h / 2) ** 2)
    m_mid = r_end * wheel_y
    out.append(Check("foot bending under the post (both profiles)", m_mid / (i_pair / d.P4080.h) / 1e6, alu / 1e6, "MPa", tag,
                     "trolley at its end, sideways load toward this end"))
    m_end = r_end * (wheel_y - d.UPPER_FOOT_L / 2)
    out.append(Check("foot bending where the upper foot ends", m_end / d.P4080.w_deep / 1e6, alu / 1e6, "MPa", tag))

    # casters and their brackets
    wheelbase = d.footprint()["wheelbase_y"]
    normal = ((d.WLL_KG + d.HOIST_KG) * d.G * share + frame_w / 2) / 2
    out.append(Check("caster load lifting 200 kg, trolley at its end", normal / d.G, d.CASTER["rating_kg"], "kg", "",
                     "against the caster's rolling rating"))
    design = r_side / 2 + hy * worst["hook"] / wheelbase
    out.append(Check("caster load at the design load and sideways load", design / d.G, 2 * d.CASTER["rating_kg"], "kg", tag,
                     "against twice the rolling rating (a caster's static capacity)"))
    lever = d.ANGLE["t"] + d.ANGLE["leg"] / 2
    m_angle = design * lever
    out.append(Check("caster bracket, angle bending", m_angle / (d.ANGLE["width"] * d.ANGLE["t"] ** 2 / 6) / 1e6, steel / 1e6, "MPa"))
    out.append(Check("caster bracket, top bolt tension in the foot end", m_angle / (d.FOOT_Z + 0.06 - d.CASTER["height"]), TAPPED_PULL,
                     "N", "", "the angle's heel bears on the foot end below"))

    # trolley
    tr = d.TROLLEY
    m_axle = (P / 4) * (tr["cheek_y"] - tr["wheel_y"])
    out.append(Check("trolley axle (M8, class 10.9), bending", m_axle / (math.pi * 0.008 ** 3 / 32) / 1e6, d.BOLT_10_9.allowable / 1e6,
                     "MPa"))
    m_hook = P * (2 * tr["cheek_y"]) / 4
    out.append(Check("hook bar (M16, class 8.8), bending", m_hook / (math.pi * 0.016 ** 3 / 32) / 1e6, d.BOLT_8_8.allowable / 1e6, "MPa"))
    out.append(Check("trolley wheel, load on its two 608 bearings", P / 4, 2 * 1370 / 2, "N", "", "half of their static rating"))
    out.append(Check("trolley cheek, hook bar bearing", (P / 2) / (0.016 * tr["cheek_t"]) / 1e6, 1.5 * steel / 1e6, "MPa"))
    return out


# ----------------------------------------------------------------------------------------------------------- tipping
def tip_angle(ft: int, tension: float, rolling: bool, axis: str = "y") -> float:
    """The rope angle (degrees off vertical) at which the frame starts to tip, for a rope pulling `tension` from the hook.
    Locked casters: the pull tips the frame about the far wheels. Free casters: the frame rolls, and only the part of the
    pull above the frame's centre of mass tips it."""
    s = d.setting(ft)
    mp = d.mass_properties(ft)
    w = mp["mass"] * d.G
    fp = d.footprint()
    half = (fp["wheelbase_y"] if axis == "y" else fp["wheelbase_x"]) / 2 - d.CASTER["swivel"]
    lever = s["hook"] - (mp["cg_z"] if rolling else 0.0)
    lo, hi = 0.0, math.pi / 2
    for _ in range(60):
        th = (lo + hi) / 2
        if tension * math.sin(th) * lever > (w + tension * math.cos(th)) * half:
            hi = th
        else:
            lo = th
    return math.degrees(lo)


# ----------------------------------------------------------------------------------------------------------- falls
LINKS = {
    "steel (chain, wire rope)": 2.0e6,
    "polyester sling, 0.5 m": 6.5e5,
    "dynamic climbing rope, 0.5 m": 4.8e4,
    "dynamic climbing rope, 1.0 m": 2.4e4,
}
"""Stiffness (N/m) of what sits between the hoist hook and the robot. Dynamic rope: EA of about 24 kN, from the UIAA
drop test (80 kg, about 9 kN on a 2.8 m rope); it gets stiffer as the rope ages."""


def catch_force(mass_kg: float, slack: float, k: float) -> float:
    """Peak pull when a robot drops `slack` metres before the line goes tight (a spring catch, no damping)."""
    mg = mass_kg * d.G
    return mg + math.sqrt(mg ** 2 + 2 * k * mg * slack)


# ----------------------------------------------------------------------------------------------------------- report
def report() -> tuple[str, bool]:
    checks = structure()
    ok = all(c.ok for c in checks)
    lines = ["# Load checks", "",
             f"Generated by `python -m crane.checks` from `crane/design.py`. Rated load {d.WLL_KG:.0f} kg. Every part is checked "
             f"with **{d.P_DESIGN / 1000:.2f} kN** on the hook (the rated load, a {d.HOIST_KG:.0f} kg hoist and {d.RIGGING_KG:.0f} kg of "
             f"rigging, times 1.5), plus {d.H_X:.0f} N sideways along the beam and {d.H_Y:.0f} N across it, at every height setting. "
             f"Stresses must stay under half the yield strength. Aluminium profiles are taken at {d.ALU_PROFILE.yield_pa / 1e6:.0f} MPa "
             f"(the floor for 6063-T5) with the lightest section found; a bolt into a T-nut is allowed {d.BOLT_SHEAR:.0f} N sideways.",
             "", "| check | value | limit | use | where | note |", "|---|---:|---:|---:|---|---|"]
    for c in checks:
        flag = "" if c.ok else " **FAIL**"
        lines.append(f"| {c.name} | {c.value:.3g} {c.unit} | {c.limit:.3g} {c.unit} | {c.use * 100:.0f}%{flag} | {c.where} | {c.note} |")
    lines += ["", "## Tipping", "",
              "The rope angle off vertical at which the frame starts to tip, across the beam (the walking direction, the short "
              "base). Locked casters tip about the far wheels; free casters let the frame roll, which tips far later.", "",
              "| setting | robot hanging (75 kg), locked | robot hanging, rolling | a caught fall (3 kN), locked | a caught fall, rolling | along the beam, fall, locked |",
              "|---|---:|---:|---:|---:|---:|"]
    for s in d.SETTINGS:
        ft = s["ft"]
        lines.append(f"| {ft} ft | {tip_angle(ft, 75 * d.G, False):.0f}° | {tip_angle(ft, 75 * d.G, True):.0f}° | "
                     f"{tip_angle(ft, d.CATCH_LIMIT, False):.0f}° | {tip_angle(ft, d.CATCH_LIMIT, True):.0f}° | "
                     f"{tip_angle(ft, d.CATCH_LIMIT, False, 'x'):.0f}° |")
    lines += ["", "## Catching a fall", "",
              "Peak pull on the hook when a robot drops through some slack before the line goes tight, by what is in the line. "
              f"Keep it under {d.CATCH_LIMIT / 1000:.1f} kN.", "",
              "| robot | slack | " + " | ".join(LINKS) + " |", "|---|---|" + "---:|" * len(LINKS)]
    for m in (35, 60, 75, 100):
        for slack in (0.02, 0.05, 0.10):
            row = []
            for k in LINKS.values():
                f = catch_force(m, slack, k)
                row.append(f"{f / 1000:.1f} kN" + (" **over**" if f > d.CATCH_LIMIT else ""))
            lines.append(f"| {m} kg | {slack * 100:.0f} cm | " + " | ".join(row) + " |")
    lines += ["", "A pass here means the frame, built as drawn from parts at least as strong as the ones assumed, carries these "
              "loads with a factor of 2 on yield. It is not a certification: proof-load the built frame (below) before anyone works "
              "under it, and redo the checks with your supplier's section data if your profiles are lighter than the ones listed in "
              "`crane/design.py`."]
    return "\n".join(lines) + "\n", ok


def main() -> int:
    text, ok = report()
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
