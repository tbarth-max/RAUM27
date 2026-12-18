"""Cube-map projection: why equal-area patches on a cube's face do not
correspond to equal solid angle on the sphere they map to -- and why
that falloff is worst exactly at the edges and corners.

Projecting the flat square face z=1 (parametrized by x,y in [-1,1]) onto
the unit sphere by normalizing (x,y,1)/|(x,y,1)| is the standard
cube-map construction used for environment maps and skyboxes in
computer graphics. The solid angle a small patch dx*dy on the face
subtends, divided by its own flat area, is

    dOmega/dA = 1 / (x^2 + y^2 + 1)^(3/2)

(the standard solid-angle-of-a-tilted-patch formula, applied to a plane
at perpendicular distance 1). This is maximal at the face center
(x=y=0, density 1) and falls off toward the edges and corners. The
falloff ties directly to the cube's own diagonal lengths already in
cube_symmetry.py -- not asserted, verified exactly via the squared
density ratio (which avoids introducing an irrational sqrt):

    center -> edge midpoint (x=1, y=0): density ratio = 2*sqrt(2) (ratio^2 = 8)
    center -> corner (x=1, y=1):        density ratio = 3*sqrt(3) (ratio^2 = 27)

A scattering mechanism built into each of a cube's 6 faces (hit every
direction, "disco ball" style) inherits exactly this: it reaches every
direction on the sphere, but not uniformly. Coverage is best looking
straight out through a face's center and up to ~5.2x sparser near its
corners -- the same reason real-time cube-map textures show visible
seams and uneven detail near face edges and corners, not a flaw
specific to any particular mirror construction.

What this does NOT claim: that the underlying map is discontinuous at
the seams between faces -- two adjacent faces agree exactly on the
physical direction along their shared edge, by construction (both
parametrizations describe the same sphere). What varies is resolution
(how much physical area corresponds to a given solid angle), not the
existence or continuity of the mapping itself.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Tuple

Vector3 = Tuple[float, float, float]


def face_z_point(u: float, v: float) -> Vector3:
    """A point on the z=1 face, parametrized by its own (u, v) coordinates."""
    return (u, v, 1.0)


def face_x_point(s: float, t: float) -> Vector3:
    """A point on the x=1 face, parametrized by its own, independent
    (s, t) coordinates -- not the same variables as face_z_point, on
    purpose: the two faces don't share a coordinate system, only the
    physical points where they meet."""
    return (1.0, s, t)


def normalize(v: Vector3) -> Vector3:
    r = math.sqrt(sum(c * c for c in v))
    return (v[0] / r, v[1] / r, v[2] / r)


def squared_radius(x: Fraction, y: Fraction) -> Fraction:
    """x^2 + y^2 + 1 for a point (x, y) on the face z=1, i.e. the squared
    distance from the cube's center to that point on its face."""
    return x**2 + y**2 + 1


def density_ratio_squared(r_sq_a: Fraction, r_sq_b: Fraction) -> Fraction:
    """(density_a / density_b)^2 for two points with squared radii
    r_sq_a, r_sq_b, where density = (r_sq)^(-3/2). Squaring cancels the
    half-integer exponent, so this is exact rational arithmetic with no
    sqrt anywhere -- only the final human-readable ratio (e.g. "2*sqrt(2)")
    involves an irrational number, and this function never computes it.
    """
    return (Fraction(r_sq_b) / Fraction(r_sq_a)) ** 3


def solid_angle_density(x: float, y: float) -> float:
    """dOmega/dA at (x, y) on the face z=1, as a float, for callers who
    want the actual continuous density field rather than an exact ratio
    between two specific points."""
    r_sq = x * x + y * y + 1.0
    return r_sq**-1.5
