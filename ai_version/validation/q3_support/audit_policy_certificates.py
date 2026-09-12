"""Independent numerical audits of v5 logs; no production geometry imports."""
import math

TOL = 2e-6


def _point(point):
    return len(point) == 2 and all(math.isfinite(v) and abs(v) <= 2_000_000 for v in point)


def _clip(polygon, axis, bound):
    """Sutherland-Hodgman clipping against axis dot p <= bound."""
    if not polygon:
        return []
    output = []
    for before, after in zip(polygon[-1:] + polygon[:-1], polygon):
        first = sum(a * b for a, b in zip(axis, before)) - bound
        second = sum(a * b for a, b in zip(axis, after)) - bound
        first_inside, second_inside = first <= 1e-9, second <= 1e-9
        if first_inside != second_inside:
            fraction = first / (first - second)
            output.append(tuple(before[k] + fraction * (after[k] - before[k]) for k in (0, 1)))
        if second_inside:
            output.append(tuple(after))
    return output


def _inside_convex(point, hull):
    if len(hull) == 1:
        return math.dist(point, hull[0]) <= TOL
    if len(hull) == 2:
        return math.dist(point, hull[0]) + math.dist(point, hull[1]) <= math.dist(*hull) + TOL
    crosses = [((b[0] - a[0]) * (point[1] - a[1]) -
                (b[1] - a[1]) * (point[0] - a[0])) / max(math.dist(a, b), 1e-15)
               for a, b in zip(hull, hull[1:] + hull[:1])]
    return min(crosses) >= -TOL or max(crosses) <= TOL


def audit_optical_covers(decisions, case):
    truths = {source['channel']: source['position'] for source in case['sources']}
    checks, errors = [], []
    for index, row in enumerate(decisions):
        if row.get('kind') != 'optical_cover':
            continue
        item = {'decision_index': index, 'channel': row['channel']}
        try:
            plan = row['plan']
            certificate = plan['coverage_certificate']
            if certificate['kind'] != 'whole_convex_grid_partition':
                raise ValueError('Unsupported whole-region covering certificate')
            hull = certificate['source_hull']
            points = plan['clear_points']
            axis = certificate['axis']
            if not hull or not points or not all(_point(p) for p in hull + points):
                raise ValueError('Invalid hull or clear coordinates')
            if abs(math.hypot(*axis) - 1) > 1e-9:
                raise ValueError('Invalid partition axis')
            nx, ny = certificate['grid_shape']
            if any(isinstance(n, bool) or not isinstance(n, int) or n < 1 for n in (nx, ny)) or nx * ny > 6:
                raise ValueError('Invalid partition size')
            ux, uy = axis
            rotated = [(ux * x + uy * y, -uy * x + ux * y) for x, y in hull]
            expected = (min(p[0] for p in rotated), max(p[0] for p in rotated),
                        min(p[1] for p in rotated), max(p[1] for p in rotated))
            bounds = certificate['bounds']
            if len(bounds) != 4 or any(abs(a - b) > TOL for a, b in zip(expected, bounds)):
                raise ValueError('Grid bounds do not span the complete supplied hull')
            xlo, xhi, ylo, yhi = expected
            cells = {}
            for ix in range(nx):
                for iy in range(ny):
                    poly = rotated
                    left, right = xlo + (xhi - xlo) * ix / nx, xlo + (xhi - xlo) * (ix + 1) / nx
                    low, high = ylo + (yhi - ylo) * iy / ny, ylo + (yhi - ylo) * (iy + 1) / ny
                    for normal, limit in (((-1., 0.), -left), ((1., 0.), right),
                                          ((0., -1.), -low), ((0., 1.), high)):
                        poly = _clip(poly, normal, limit)
                    if poly:
                        cells[ix, iy] = poly
            indices = [tuple(p) for p in certificate['route_cell_indices']]
            if len(indices) != len(points) or len(set(indices)) != len(indices) or set(indices) != set(cells):
                raise ValueError('Incomplete or duplicate whole-cell assignment')
            radius = certificate['clearance_radius_m']
            if not math.isfinite(radius) or not 0 < radius <= 20 - 1e-6:
                raise ValueError('Invalid covering radius')
            maximum = 0.
            outside = certificate.get('allow_outside', False)
            domain = certificate.get('domain_radius_m', 1800.)
            if not isinstance(outside, bool):
                raise ValueError('allow_outside must be a boolean')
            if not outside and (domain is None or not math.isfinite(domain) or domain <= 0):
                raise ValueError('Missing finite candidate-domain restriction')
            for point, cell_id in zip(points, indices):
                if not outside and math.hypot(*point) > domain + TOL:
                    raise ValueError('Clear point violates its declared candidate-domain restriction')
                rotated_point = (ux * point[0] + uy * point[1], -uy * point[0] + ux * point[1])
                maximum = max(maximum, max(math.dist(rotated_point, vertex) for vertex in cells[cell_id]))
            if maximum > radius + TOL:
                raise ValueError('A whole convex partition cell is not covered by its assigned disk')
            truth = truths[row['channel']]
            if not _inside_convex(truth, hull) or min(math.dist(truth, p) for p in points) > 20 + TOL:
                raise ValueError('Logged conservative hull or route excludes the actual live source')
            start = plan['start_position']
            if not _point(start) or plan['clear_count_upper'] != len(points):
                raise ValueError('Invalid route start or clear count')
            cost = (math.dist(start, points[0]) + sum(math.dist(a, b) for a, b in zip(points, points[1:]))) / 5
            cost += 3 * (len(points) - 1) + 5
            if abs(cost - plan['worst_remaining_time_upper_s']) > TOL:
                raise ValueError('Whole-route cost mismatch')
            item.update(passed=True, partition_cells=len(cells), clear_points=len(points),
                        max_cell_vertex_distance_m=maximum, independently_recomputed_cost_s=cost)
            if 'exit_hint' in plan or 'route_with_exit_upper_s' in plan:
                exit_hint = plan['exit_hint']
                if not _point(exit_hint):
                    raise ValueError('Invalid exit-hint coordinates')
                prefix_distance, previous, branch_costs = 0., start, []
                for clear_index, point in enumerate(points):
                    prefix_distance += math.dist(previous, point)
                    branch_costs.append(prefix_distance / 5 + 3 * clear_index + 5 +
                                        math.dist(point, exit_hint) / 5)
                    previous = point
                expected_exit = max(branch_costs)
                reported_exit = plan['route_with_exit_upper_s']
                if not math.isfinite(reported_exit) or abs(expected_exit - reported_exit) > TOL:
                    raise ValueError('Clear-success prefix plus exit travel bound mismatch')
                item.update(independently_recomputed_route_with_exit_s=expected_exit,
                            all_possible_success_exit_costs_s=branch_costs)
        except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as error:
            item.update(passed=False, error=str(error))
            errors.append(item)
        checks.append(item)
    return {'passed': not errors, 'certificate_count': len(checks), 'checks': checks, 'errors': errors,
            'scope': 'Independent whole-cell partition and route cost audit; sampled true point in supplied hull',
            'candidate_hull_conservativeness_for_all_possible_sources_not_independently_proved': True}


def _contraction(circle, position, tuner, channel):
    radius = circle['radius']
    if not math.isfinite(radius) or not 0 <= radius <= 1000:
        raise ValueError('Invalid fallback circle radius')
    distance = math.dist(position, circle['center'])
    steps = 0
    while radius > 19.5:
        radius = min(1500., radius + 1e-7) / (2 * math.cos(math.radians(1.005))) + 1e-7
        distance += radius
        steps += 1
    return steps, distance / 5 + 5 * steps + 5 + int(steps > 0 and tuner != channel)


def _audit_reception(row, prior_observations):
    """Reconstruct minimum-radius or positive-radius-dominance reception.

    The complement of the union of old-positive dominance halfplanes is a
    convex intersection. Every point in that remainder must be within 1000 m.
    The published R <= 1500 then bounds all actually receivable locations.
    """
    point, circle, reported = row['point'], row['certificate_circle'], row['distance_upper']
    if not _point(point) or not math.isfinite(reported) or not 0 <= reported <= 1500:
        raise ValueError('Invalid declared total reception distance bound')
    hull = row.get('source_hull')
    positive = [tuple(action['payload']['position'][k] for k in ('x', 'y'))
                for action in prior_observations
                if action['response']['measure_result'] in {'direction', 'near'}]
    certificate = row.get('reception_certificate')
    if hull is None:
        if reported > 1000:
            raise ValueError('Reception beyond 1000 m requires a logged conservative source_hull')
        return {'method': 'legacy_1000_bound_true_point_check',
                'positive_count': len(positive), 'full_hull_reception_checked': False}
    if not hull or not all(_point(v) for v in hull):
        raise ValueError('Invalid reception source_hull')
    polygon_bound = max(math.dist(v, point) for v in hull) + 1e-7
    circle_bound = math.dist(circle['center'], point) + circle['radius'] + 1e-7
    geometric_bound = min(polygon_bound, circle_bound)
    minimum_radius_proves = geometric_bound <= 1000 + 1e-9
    old_location = any(p == tuple(point) for p in positive)
    residual = [tuple(p) for p in hull]
    for old in positive:
        if old == tuple(point):
            residual = []
            break
        a, b = 2 * (old[0] - point[0]), 2 * (old[1] - point[1])
        c = old[0] ** 2 + old[1] ** 2 - point[0] ** 2 - point[1] ** 2
        norm = math.hypot(a, b)
        # Keep a conservative numerical enlargement of the closed complement.
        residual = _clip(residual, (-a / norm, -b / norm), -c / norm + 1e-8)
        if not residual:
            break
    residual_bound = max((math.dist(v, point) for v in residual), default=0.) + 1e-7
    dominance_proves = bool(positive) and residual_bound <= 1000 + 1e-9
    if not minimum_radius_proves and not old_location and not dominance_proves:
        raise ValueError('Independent dominance remainder does not guarantee reception')
    expected_bound = min(geometric_bound, 1500.)
    if reported + TOL < expected_bound:
        raise ValueError('Reported total reception bound understates independent geometric bound')
    if certificate is not None:
        if certificate.get('guaranteed') is not True or math.dist(certificate['point'], point) > 1e-7:
            raise ValueError('Reception certificate is not bound to this point')
        method = certificate['method']
        if method in {'minimum_reception_radius', 'circle_or_hull_radius'} and not minimum_radius_proves:
            raise ValueError('Minimum-radius certificate used outside its guarantee')
        if method == 'previous_positive_location' and not old_location:
            raise ValueError('Claimed old positive location was not observed')
        if method == 'positive_radius_dominance' and not dominance_proves:
            raise ValueError('Positive-radius dominance certificate did not pass independent clipping')
        if method not in {'minimum_reception_radius', 'circle_or_hull_radius',
                          'previous_positive_location', 'positive_radius_dominance'}:
            raise ValueError('Unsupported reception proof method')
        if 'positive_count' in certificate and certificate['positive_count'] != len(positive):
            raise ValueError('Reception certificate positive observations differ from public actions')
        certificate_upper = certificate['distance_upper']
        if not math.isfinite(certificate_upper) or not 0 <= certificate_upper <= 1500 + TOL:
            raise ValueError('Reception certificate violates the 1500 m maximum reception radius')
        if 'residual_distance_upper' in certificate and method == 'positive_radius_dominance':
            if abs(certificate['residual_distance_upper'] - residual_bound) > TOL:
                raise ValueError('Independent dominance-remainder distance differs from certificate')
    return {'method': 'minimum_radius' if minimum_radius_proves else 'positive_radius_dominance',
            'positive_count': len(positive), 'full_hull_reception_checked': True,
            'independent_residual_distance_upper_m': residual_bound,
            'independent_total_distance_upper_m': expected_bound}


def audit_active_measurements(decisions, case, actions, policy):
    truths = {source['channel']: source for source in case['sources']}
    observations = {}
    for action in actions:
        if action['path'] == '/measure':
            observations.setdefault(action['payload']['channel'], []).append(action)
    cap = policy.get('_audit', {}).get('measurement_cap', policy.get('max_refinements', 8))
    checks, errors = [], []
    for index, row in enumerate(decisions):
        if row.get('kind') != 'active_measure_choice' and not (
                row.get('kind') in {'active', 'center'} and 'certificate_circle' in row):
            continue
        channel = row['channel']
        item = {'decision_index': index, 'channel': channel}
        try:
            point, circle = row['point'], row['certificate_circle']
            source = truths[channel]
            bound = row['distance_upper']
            if row['certified_reception'] is not True:
                raise ValueError('Missing guaranteed reception declaration')
            ordinal, used = row['observation_count'], row['measurements_used']
            rows = observations[channel]
            if not isinstance(ordinal, int) or not 1 <= ordinal < len(rows):
                raise ValueError('Invalid observation ordinal for reception proof')
            reception_audit = _audit_reception(row, rows[:ordinal])
            true_distance = math.dist(point, source['position'])
            if true_distance > bound + TOL or true_distance > source['reception_radius_m'] + TOL:
                raise ValueError('True point violates the declared guaranteed reception bound')
            if math.dist(circle['center'], source['position']) > circle['radius'] + TOL:
                raise ValueError('Fallback circle excludes true source')
            if row.get('source_hull') is not None and not _inside_convex(source['position'], row['source_hull']):
                raise ValueError('Reception source hull excludes the actual source')
            centered = math.dist(point, circle['center']) <= 1e-7
            steps, fallback = _contraction(circle, point, channel, channel)
            required = steps if centered else steps + 1
            if centered:
                _, cost = _contraction(circle, row['start_position'], row['start_channel'], channel)
            else:
                cost = math.dist(row['start_position'], point) / 5 + 5 + int(row['start_channel'] != channel) + fallback
            if required != row['required_measure_budget'] or abs(cost - row['certified_upper_cost']) > TOL:
                raise ValueError('Independent fallback quota or cost mismatch')
            first = next(i for i, action in enumerate(rows, 1)
                         if action['response']['measure_result'] in {'direction', 'near'})
            if ordinal - first != used or (cap is not None and used + required > cap):
                raise ValueError('Observation-based measurement allowance mismatch')
            following = rows[ordinal]
            executed = following['payload']['position']
            if math.dist(point, (executed['x'], executed['y'])) > 1e-7:
                raise ValueError('Chosen measurement was not the next actual observation')
            if following['response']['measure_result'] == 'no_signal':
                raise ValueError('Guaranteed reception returned no signal')
            item.update(passed=True, true_distance_m=true_distance,
                        independently_recomputed_cost_s=cost, independently_required_measure_budget=required,
                        reception_proof_audit=reception_audit)
        except (ValueError, KeyError, TypeError, IndexError, StopIteration) as error:
            item.update(passed=False, error=str(error))
            errors.append(item)
        checks.append(item)
    return {'passed': not errors, 'certificate_count': len(checks), 'checks': checks, 'errors': errors,
            'scope': 'Independent old-circle fallback cost/quota, public positive-radius dominance, and true reception witness',
            'logged_hull_conservativeness_for_all_possible_sources_not_independently_proved': True}
