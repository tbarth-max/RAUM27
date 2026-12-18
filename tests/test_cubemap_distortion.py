from fractions import Fraction

import pytest

from raum27.cubemap_distortion import (
    density_ratio_squared,
    face_x_point,
    face_z_point,
    normalize,
    solid_angle_density,
    squared_radius,
)


def test_center_to_edge_density_ratio_is_exactly_two_root_two():
    r_sq_center = squared_radius(Fraction(0), Fraction(0))
    r_sq_edge = squared_radius(Fraction(1), Fraction(0))
    assert r_sq_center == 1
    assert r_sq_edge == 2
    # (2*sqrt(2))^2 = 8, computed here with no sqrt at all
    assert density_ratio_squared(r_sq_center, r_sq_edge) == 8


def test_center_to_corner_density_ratio_is_exactly_three_root_three():
    r_sq_center = squared_radius(Fraction(0), Fraction(0))
    r_sq_corner = squared_radius(Fraction(1), Fraction(1))
    assert r_sq_corner == 3
    # (3*sqrt(3))^2 = 27, computed here with no sqrt at all
    assert density_ratio_squared(r_sq_center, r_sq_corner) == 27


def test_exact_ratios_match_the_float_density_field():
    import math

    center = solid_angle_density(0.0, 0.0)
    edge = solid_angle_density(1.0, 0.0)
    corner = solid_angle_density(1.0, 1.0)

    assert center == pytest.approx(1.0)
    assert center / edge == pytest.approx(2 * math.sqrt(2))
    assert center / corner == pytest.approx(3 * math.sqrt(3))


def test_density_is_maximal_at_the_face_center():
    """Sample a grid across the face and confirm the center beats every
    other sampled point, rather than asserting it from the formula alone."""
    center = solid_angle_density(0.0, 0.0)
    samples = [
        solid_angle_density(x / 10, y / 10)
        for x in range(-10, 11)
        for y in range(-10, 11)
        if (x, y) != (0, 0)
    ]
    assert all(center > s for s in samples)


def test_density_decreases_monotonically_from_center_to_corner():
    values = [solid_angle_density(t, t) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    assert values == sorted(values, reverse=True)


def test_shared_edge_gives_the_same_direction_from_either_face():
    """There is no ray that separates two adjacent faces, only rays that
    connect them. The z=1 face is parametrized by its own (u, v); the
    x=1 face by its own, independent (s, t) -- genuinely different
    functions, not the same expression reused. Their shared edge is
    u=1 on the z=1 face (point (1, v, 1)) and t=1 on the x=1 face
    (point (1, s, 1)); setting v=s=y, the two independently-computed
    directions must agree if the edge is a meeting point, not a gap.
    (A previous version of this test called the same tuple twice and
    compared it to itself -- that was tautological and proved nothing;
    this version genuinely runs both parametrizations.)"""
    for y in (-0.8, -0.2, 0.0, 0.37, 0.9):
        from_z_face = normalize(face_z_point(u=1.0, v=y))
        from_x_face = normalize(face_x_point(s=y, t=1.0))
        assert from_z_face == pytest.approx(from_x_face)
