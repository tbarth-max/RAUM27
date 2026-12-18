import math

import pytest

from raum27.mirror_steering import (
    crosses_near_center,
    lissajous_curve,
    reflect_angle_deg,
    rotations_about_different_axes_do_not_commute,
    two_stage_deflection,
)


def test_45_degree_mirror_turns_a_beam_by_90_degrees():
    # The periscope mirror: incoming beam along the x-axis (0 deg).
    assert reflect_angle_deg(incoming_deg=0, mirror_deg=45) == 90


def test_90_degree_mirror_sends_the_beam_straight_back():
    assert reflect_angle_deg(incoming_deg=0, mirror_deg=90) == 180


def test_same_45_degree_mirror_sends_opposite_beams_up_and_down():
    up = reflect_angle_deg(incoming_deg=0, mirror_deg=45)
    down = reflect_angle_deg(incoming_deg=180, mirror_deg=45)
    assert up == 90
    assert down == -90
    assert up - down == 180  # genuinely opposite directions


def test_reflect_angle_matches_exact_vector_reflection():
    """Cross-checked against the exact 2D reflect-across-a-line formula
    (reflection matrix for a line at angle alpha), not just the shorthand
    2*alpha - theta_in rule, to make sure the shorthand is actually right."""

    def vector_reflect_angle(incoming_deg, mirror_deg):
        theta_in = math.radians(incoming_deg)
        alpha = math.radians(mirror_deg)
        v = (math.cos(theta_in), math.sin(theta_in))
        c, s = math.cos(2 * alpha), math.sin(2 * alpha)
        out = (c * v[0] + s * v[1], s * v[0] - c * v[1])
        return math.degrees(math.atan2(out[1], out[0]))

    for incoming in (0, 30, 90, 180, 217):
        for mirror in (0, 20, 45, 73, 90, 134):
            expected = vector_reflect_angle(incoming, mirror)
            actual = reflect_angle_deg(incoming, mirror) % 360
            # normalize both into the same [0, 360) representative
            diff = (actual - (expected % 360)) % 360
            assert diff < 1e-9 or diff > 360 - 1e-9


def test_two_stage_gimbal_axes_are_independent():
    xy_out, xz_out = two_stage_deflection(
        incoming_deg_xy=0, tilt_xy_deg=45, incoming_deg_xz=0, tilt_xz_deg=90
    )
    assert xy_out == 90
    assert xz_out == 180

    # changing one stage's tilt must not affect the other stage's result
    xy_out_2, xz_out_2 = two_stage_deflection(
        incoming_deg_xy=0, tilt_xy_deg=10, incoming_deg_xz=0, tilt_xz_deg=90
    )
    assert xz_out_2 == xz_out  # XZ stage unaffected by the XY stage's tilt


def test_small_tilts_the_two_rotation_orders_agree():
    order_1, order_2 = rotations_about_different_axes_do_not_commute(
        tilt_xy_deg=0.001, tilt_xz_deg=0.001
    )
    for row1, row2 in zip(order_1, order_2):
        for a, b in zip(row1, row2):
            assert a == pytest.approx(b, abs=1e-6)


def test_larger_tilts_the_two_rotation_orders_disagree():
    """This is the honest limit: a single mirror tilted about two axes at
    once does NOT reduce to two independent 2*angle rules once both
    tilts are non-trivial, because rotating about different axes doesn't
    commute. Demonstrated directly rather than only asserted."""
    order_1, order_2 = rotations_about_different_axes_do_not_commute(
        tilt_xy_deg=30, tilt_xz_deg=40
    )
    differs = any(
        abs(a - b) > 1e-6 for row1, row2 in zip(order_1, order_2) for a, b in zip(row1, row2)
    )
    assert differs


def test_one_to_two_ratio_gives_the_classic_figure_eight():
    curve = lissajous_curve(freq_ratio_xy=1, freq_ratio_xz=2, samples=1024)
    assert len(curve) == 1024
    # the figure-eight repeatedly crosses back through the center
    assert crosses_near_center(curve) >= 3
    # stays within the unit square, since both components are sines
    assert all(abs(x) <= 1.0 and abs(y) <= 1.0 for x, y in curve)


def test_equal_ratio_gives_a_closed_loop_not_a_figure_eight():
    """Contrast case: 1:1 frequency ratio at 90 degrees phase traces a
    circle, which never revisits the center -- the figure-eight shape is
    specific to the 1:2 ratio, not an artifact of the sampling or the
    center-crossing check itself."""
    curve = lissajous_curve(freq_ratio_xy=1, freq_ratio_xz=1, phase_xz_deg=90, samples=1024)
    assert crosses_near_center(curve) == 0
    radii = [math.hypot(x, y) for x, y in curve]
    assert max(radii) == pytest.approx(1.0, abs=1e-9)
    assert min(radii) == pytest.approx(1.0, abs=1e-9)
