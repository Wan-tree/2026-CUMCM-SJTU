"""Uncalibrated area/range-weighted position proxy for source VISIT ORDER only.

Auxiliary assumptions: the source has uniform area density on the supplied
feasible cells, its ONE fixed reception radius has a uniform prior on
[1000,1500], and the angular constraints are used as support only. No angular
error likelihood, spatial source prior, or posterior calibration is inferred
from the problem statement. Cells must have disjoint interiors, as produced by
ChannelState; overlapping input cells would count overlapping area repeatedly.

For each position q, ALL positive and negative observations constrain the SAME
radius: L=max(1000,max_positive |q-p|), U=min(1500,min_negative |q-n|).
Integrating that one radius gives max(0,U-L)/500, not a product of independent
per-observation reception probabilities. Strict negative endpoints have zero
measure under this continuous auxiliary radius prior. Repeated feedback at a
location changes neither bound and is explicitly deduplicated.

The weighted mean is approximated by three positive-weight barycentric nodes
per triangle of a convex-cell fan. Nodes outside the radius-1800 source disk
are discarded. This is deterministic quadrature, not random target sampling
or an exact integral. It never removes geometric possibilities or supplies a
reception, clearance, absence, or cost certificate. On degeneracy, zero weight
or deadline expiration, return the unchanged old-circle center supplied as
fallback; a partial integral is never used to steer the route.
"""
from __future__ import annotations

import math
import time

from q3_geometry import convex_hull, finite_point

SOURCE_RADIUS = 1800.
RADIUS_MIN, RADIUS_MAX = 1000., 1500.
MIN_TRIANGLE_AREA = 1e-12
QUADRATURE = ((2. / 3., 1. / 6., 1. / 6.),
              (1. / 6., 2. / 3., 1. / 6.),
              (1. / 6., 1. / 6., 2. / 3.))


def fixed_radius_interval(point, positive=(), negative=()):
    """Return (lower, upper, nonnegative width) for one shared, fixed radius."""
    point = finite_point(point)
    lower = max(RADIUS_MIN, max((math.dist(point, finite_point(p)) for p in positive), default=0.))
    upper = min(RADIUS_MAX, min((math.dist(point, finite_point(n)) for n in negative), default=math.inf))
    return lower, upper, max(0., upper - lower)


def range_posterior_point(cells, positive, negative, fallback, deadline=None):
    """Return {'point': tuple, ...diagnostics} for an optional route proxy.

    The fallback is used verbatim on an incomplete/empty numerical integral.
    Input geometry and history are never mutated. A nonfallback point is an
    area-quadrature estimate under the stated auxiliary model, not a certified
    source position or a calibrated posterior expectation.
    """
    fallback = finite_point(fallback)
    if deadline is not None and not math.isfinite(deadline):
        raise ValueError("deadline must be a finite monotonic timestamp")
    result = {'point': fallback, 'used_fallback': True, 'fallback_reason': None,
              'method': 'uniform_area_single_fixed_radius_quadrature',
              'calibrated_posterior_claim': False, 'geometric_exclusion_claim': False,
              'quadrature_complete': False, 'triangle_count': 0, 'sample_count': 0,
              'inside_domain_sample_count': 0, 'positive_weight_sample_count': 0,
              'positive_count': 0, 'negative_count': 0,
              'geometry_area_m2': 0., 'domain_area_quadrature_m2': 0.,
              'weighted_area_quadrature_m2': 0., 'source_domain_radius_m': SOURCE_RADIUS,
              'radius_prior_interval_m': [RADIUS_MIN, RADIUS_MAX],
              'purpose': 'auxiliary_source_visit_order_only'}

    def expired():
        return deadline is not None and time.monotonic() >= deadline

    def fail(reason):
        result['fallback_reason'] = reason
        return result

    if expired():
        return fail('deadline')
    positive = tuple(dict.fromkeys(finite_point(p) for p in positive))
    negative = tuple(dict.fromkeys(finite_point(n) for n in negative))
    result['positive_count'], result['negative_count'] = len(positive), len(negative)
    areas, inside_areas, weights, weighted_x, weighted_y = [], [], [], [], []
    for cell in cells:
        if expired():
            return fail('deadline')
        if not cell:
            continue
        hull = convex_hull(cell)
        if len(hull) < 3:
            continue
        origin = hull[0]
        for first, second in zip(hull[1:], hull[2:]):
            if expired():
                return fail('deadline')
            area = abs((first[0] - origin[0]) * (second[1] - origin[1]) -
                       (first[1] - origin[1]) * (second[0] - origin[0])) / 2.
            if not math.isfinite(area):
                return fail('nonfinite_numerical_area')
            if area <= MIN_TRIANGLE_AREA:
                continue
            result['triangle_count'] += 1
            areas.append(area)
            for a, b, c in QUADRATURE:
                if expired():
                    return fail('deadline')
                point = (a * origin[0] + b * first[0] + c * second[0],
                         a * origin[1] + b * first[1] + c * second[1])
                result['sample_count'] += 1
                if math.hypot(*point) > SOURCE_RADIUS:
                    continue
                result['inside_domain_sample_count'] += 1
                sample_area = area / 3.
                inside_areas.append(sample_area)
                # Positions were validated/deduplicated once above. The max
                # and min couple the entire history through a single radius.
                lower = max(RADIUS_MIN, max((math.dist(point, p) for p in positive), default=0.))
                upper = min(RADIUS_MAX, min((math.dist(point, n) for n in negative), default=math.inf))
                width = max(0., upper - lower)
                if width <= 0.:
                    continue
                result['positive_weight_sample_count'] += 1
                weight = sample_area * width / (RADIUS_MAX - RADIUS_MIN)
                weights.append(weight)
                weighted_x.append(weight * point[0])
                weighted_y.append(weight * point[1])
    if expired():
        return fail('deadline')
    result['quadrature_complete'] = True
    result['geometry_area_m2'] = math.fsum(areas)
    result['domain_area_quadrature_m2'] = math.fsum(inside_areas)
    result['weighted_area_quadrature_m2'] = mass = math.fsum(weights)
    if not areas:
        return fail('degenerate_area')
    if not inside_areas:
        return fail('no_quadrature_nodes_inside_source_disk')
    if not math.isfinite(mass) or mass <= 0.:
        return fail('zero_radius_interval_weight')
    point = math.fsum(weighted_x) / mass, math.fsum(weighted_y) / mass
    if not all(math.isfinite(value) for value in point):
        return fail('nonfinite_numerical_mean')
    # A positive weighted mean of points inside a convex disk stays inside it;
    # only a floating-point overshoot can require this negligible correction.
    distance = math.hypot(*point)
    if distance > SOURCE_RADIUS:
        point = tuple(value * SOURCE_RADIUS / distance for value in point)
    result.update(point=point, used_fallback=False, fallback_reason=None,
                  mean_radius_interval_width_m=mass * (RADIUS_MAX - RADIUS_MIN)
                                                / result['domain_area_quadrature_m2'])
    return result
