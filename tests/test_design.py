"""The design's own rules: every load check passes, and the moving parts fit together at every height setting."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

from crane import checks, design as d  # noqa: E402

DROPBEAR_H = 1.861


def test_every_load_check_passes():
    failed = [f"{c.name}: {c.use:.0%}" for c in checks.structure() if not c.ok]
    assert not failed, failed


@pytest.mark.parametrize("s", d.SETTINGS, ids=lambda s: f"{s['ft']}ft")
def test_mast_and_post_stay_joined(s):
    # the mast clears the floor, the pin hole is on the mast with room to spare, and the pin plus one guide pair are
    # always at least 30 cm apart
    assert s["mast_bottom"] >= 0.05
    edge = 2 * checks.PIN_D
    assert edge <= s["hole_from_mast_top"] <= d.MAST_L - edge
    assert d.FOOT_TOP + 0.04 <= s["mast_guide_z"] <= d.POST_TOP - 0.04
    arm = (d.Z_TOP_GUIDE - d.Z_PIN) if s["top_guide"] else (d.Z_PIN - s["mast_guide_z"])
    assert arm >= 0.30


def test_top_guides_only_come_out_at_5_ft():
    assert [s["ft"] for s in d.SETTINGS if not s["top_guide"]] == [5]


def test_beam_ends_beside_the_posts_not_over_them():
    assert d.BEAM_L / 2 <= d.X_POST - d.P4080.w / 2


def test_pins_at_chest_height():
    assert 1.2 <= d.Z_PIN <= 1.5


def test_trolley_travels_a_metre():
    assert 2 * d.trolley_travel() >= 1.0


def test_dropbear_lifts_at_9_ft_and_not_lower():
    by_ft = {s["ft"]: s for s in d.SETTINGS}
    assert by_ft[9]["fits_robot"] >= DROPBEAR_H
    assert by_ft[8]["fits_robot"] < DROPBEAR_H


def test_never_catch_on_a_chain():
    # the numbers the README gives: a 75 kg robot through 5 cm of slack
    assert checks.catch_force(75, 0.05, checks.LINKS["steel (chain, wire rope)"]) > 10_000
    assert checks.catch_force(75, 0.05, checks.LINKS["dynamic climbing rope, 0.5 m"]) < d.CATCH_LIMIT


def test_frame_rolls_rather_than_tips():
    for s in d.SETTINGS:
        assert checks.tip_angle(s["ft"], d.CATCH_LIMIT, True) > checks.tip_angle(s["ft"], d.CATCH_LIMIT, False) >= 20
