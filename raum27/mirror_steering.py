"""Beam steering by a tilted mirror: the law of reflection, and why
"tilt angle doubles into deflection angle" holds exactly per axis for a
two-stage gimbal, but not for one flat mirror tilted about two axes at
once.

The core law (angle of incidence = angle of reflection) gives a clean
rule in 2D: a mirror line through the origin, tilted by angle `alpha`
from the x-axis, reflects an incoming ray at angle `theta_in` to
`theta_out = 2*alpha - theta_in`. Two classic, checkable consequences:

- alpha=45 deg, theta_in=0 (a beam coming in along the x-axis) ->
  theta_out=90 deg: the periscope mirror, turning a beam a quarter turn.
- alpha=90 deg (mirror facing the beam head-on) -> theta_out=180 deg:
  retroreflection, the beam goes straight back.
- The same 45-degree mirror, hit by two beams from opposite directions
  (theta_in=0 and theta_in=180), sends them to +90 and -90 degrees --
  one up, one down, from a single fixed mirror.

For steering in two planes (as in a galvanometer laser scanner), if the
device is built as two separate reflecting stages in series -- one per
plane -- each stage's deflection is independently 2 * its own tilt
angle, verified by `two_stage_deflection`. That is NOT the same claim as
"a single flat mirror tilted about two axes simultaneously splits into
two independent 2*angle rules": 3D rotations about different axes do
not commute, so composing two tilts on one mirror does not reduce to
the same simple per-axis doubling once both tilts are non-trivial --
demonstrated directly in `rotations_about_different_axes_do_not_commute`
and the corresponding test, rather than asserted.
"""

from __future__ import annotations

import math
from typing import Tuple

Vector3 = Tuple[float, float, float]
Matrix3 = Tuple[Vector3, Vector3, Vector3]


def reflect_angle_deg(incoming_deg: float, mirror_deg: float) -> float:
    """theta_out = 2*mirror_deg - incoming_deg, the 2D law of reflection
    for a mirror line through the origin tilted by `mirror_deg` from the
    x-axis. Result is not reduced mod 360 -- callers compare with % 360
    if they need a canonical range."""
    return 2 * mirror_deg - incoming_deg


def two_stage_deflection(
    incoming_deg_xy: float, tilt_xy_deg: float, incoming_deg_xz: float, tilt_xz_deg: float
) -> tuple[float, float]:
    """Two independent reflecting stages in series, one steering in the
    XY plane and a separate one steering in the XZ plane -- each obeys
    reflect_angle_deg on its own plane, independently of the other,
    because they are physically separate mirrors. Returns
    (deflected_xy_deg, deflected_xz_deg)."""
    return (
        reflect_angle_deg(incoming_deg_xy, tilt_xy_deg),
        reflect_angle_deg(incoming_deg_xz, tilt_xz_deg),
    )


def _rotation_x(theta_rad: float) -> Matrix3:
    c, s = math.cos(theta_rad), math.sin(theta_rad)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _rotation_y(theta_rad: float) -> Matrix3:
    c, s = math.cos(theta_rad), math.sin(theta_rad)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _matmul(a: Matrix3, b: Matrix3) -> Matrix3:
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3)
    )


def rotations_about_different_axes_do_not_commute(
    tilt_xy_deg: float, tilt_xz_deg: float
) -> tuple[Matrix3, Matrix3]:
    """Composes the same two single-axis tilts in both orders and returns
    both results, so the difference (when non-trivial) is visible rather
    than only asserted. This is the reason a single mirror simultaneously
    tilted about two axes does not reduce to two decoupled 2*angle rules
    -- the two-stage gimbal avoids this by never composing the tilts into
    one rotation in the first place."""
    a = math.radians(tilt_xy_deg)
    b = math.radians(tilt_xz_deg)
    order_1 = _matmul(_rotation_y(a), _rotation_x(b))
    order_2 = _matmul(_rotation_x(b), _rotation_y(a))
    return order_1, order_2
