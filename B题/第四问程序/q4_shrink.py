"""Certified paired contraction for mixed omnidirectional/directional sources.

A positive-bearing anchor encloses the source in 0 <= r <= d,
|theta| <= delta. Standard probes use (a,b)=(0.5,0.08). Adaptive
probes P+/-=(a*d,+/-b*d) require b > a*tan(delta). The entire sector
is within beta*d of either probe, where
beta=max(hypot(a,b),hypot(cos(delta)-a,sin(delta)+b)). A positive
probe yields that new distance bound. Two accepted negative responses
from the SAME current pair yield alpha*d, alpha=a/cos(delta), by the
fixed closed radiation half-plane segment argument. One negative alone
does not contract distance.

configure admits adaptive pairs only when beta*d < 1000 m and either
feedback branch can recover to standard probes within the remaining
six-round budget. Standard probes have factor below 0.510; this recovery
condition, rather than a fixed adaptive contraction factor, certifies a
terminal circle radius below 20 m with at most twelve RF probes.

The sector covering circle has center offset and radius d/(2*cos(delta)).
Distance bounds round outward. The controller records actual responses
and only applies certificates justified by those accepted observations.
"""
from __future__ import annotations

import math

from q4_geometry import ANGLE_ERROR, MAX_RECEPTION_RADIUS, TOL, finite_point

DELTA = math.radians(ANGLE_ERROR)
PROBE_X = 0.5
PROBE_Y = 0.08
POSITIVE_FACTOR = max(math.hypot(PROBE_X, PROBE_Y),
                      math.hypot(math.cos(DELTA) - PROBE_X,
                                 math.sin(DELTA) + PROBE_Y))
NEGATIVE_FACTOR = PROBE_X / math.cos(DELTA)


def _outward(value):
    return math.nextafter(value + TOL, math.inf)


class ShrinkCertificate:
    """A positive-bearing sector; no hidden position or antenna heading."""

    def __init__(self, anchor, bearing):
        self.anchor = finite_point(anchor)
        self.bearing = self._bearing(bearing)
        self.distance = MAX_RECEPTION_RADIUS
        self.rounds = 0
        self.probe_x, self.probe_y = PROBE_X, PROBE_Y
        self.positive_factor, self.negative_factor = POSITIVE_FACTOR, NEGATIVE_FACTOR

    def configure(self, a, b, remaining_rounds):
        """Admit a pair only if every result can fall back within the budget."""
        beta = max(math.hypot(a, b), math.hypot(math.cos(DELTA)-a, math.sin(DELTA)+b))
        alpha = a / math.cos(DELTA)
        if not (0 < a < 1 and b >= a*math.tan(DELTA)+1e-10
                and remaining_rounds >= 1 and beta*self.distance <= 1000-1e-5
                and self.distance*max(alpha,beta)*.510**(remaining_rounds-1)
                    /(2*math.cos(DELTA)) < 20-1e-4):
            return False
        self.probe_x, self.probe_y = a, b
        self.positive_factor, self.negative_factor = beta, alpha
        return True

    @staticmethod
    def _bearing(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("A certificate needs a finite bearing in degrees")
        return float(value) % 360.0

    def _world(self, x, y):
        theta = math.radians(self.bearing)
        cosine, sine = math.cos(theta), math.sin(theta)
        return (self.anchor[0] + x * cosine - y * sine,
                self.anchor[1] + x * sine + y * cosine)

    def circle(self):
        offset = self.distance / (2.0 * math.cos(DELTA))
        return self._world(offset, 0.0), _outward(offset)

    def tighten_distance(self, upper_bound):
        """Accept a caller-proved outer bound without spending a probe round.

        The controller obtains this bound from ALL vertices of the retained
        convex position enclosure. Finite hypothesis samples are not valid.
        """
        if (isinstance(upper_bound, bool) or not isinstance(upper_bound, (int, float))
                or not math.isfinite(upper_bound) or upper_bound < 0):
            raise ValueError("A tightened distance needs a finite nonnegative upper bound")
        self.distance = min(self.distance, _outward(upper_bound))

    def probe_points(self):
        return [self._world(self.probe_x * self.distance, sign * self.probe_y * self.distance)
                for sign in (-1, 1)]

    def positive(self, point, bearing):
        point = finite_point(point)
        bearing = self._bearing(bearing)
        if not any(math.dist(point, probe) <= 10 * TOL for probe in self.probe_points()):
            raise ValueError("Positive contraction requires one of the current certified probes")
        self.distance = _outward(self.distance * self.positive_factor)
        self.anchor, self.bearing = point, bearing
        self.rounds += 1

    def both_negative(self):
        """Call only after BOTH current probes returned accepted no_signal."""
        self.distance = _outward(self.distance * self.negative_factor)
        self.rounds += 1

    def snapshot(self):
        return {"anchor": self.anchor, "bearing_deg": self.bearing,
                "distance_bound_m": self.distance, "half_angle_deg": ANGLE_ERROR,
                "rounds": self.rounds, "positive_factor": self.positive_factor,
                "negative_factor": self.negative_factor,
                "probe_x": self.probe_x, "probe_y": self.probe_y}

