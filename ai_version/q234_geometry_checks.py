"""Offline checks of proposed B-problem geometry, not simulator performance tests.

Run with Python 3; no third-party dependencies or network requests.
The accompanying modelling note supplies the continuous-domain proofs.
"""

import json
import math
import random
from pathlib import Path


DELTA = math.radians(1.005)  # Conservative allowance for 0.01-degree rounding.
RNG = random.Random(20260911)
TOL = 1e-7


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def disk_samples(count):
    for _ in range(count):
        radius = 1800 * math.sqrt(RNG.random())
        angle = 2 * math.pi * RNG.random()
        yield radius * math.cos(angle), radius * math.sin(angle)


def main():
    rho = 1000 - 3000 * math.sin(DELTA / 2)
    bound_q2 = math.hypot(750, 250) + 3000 * math.sin(DELTA / 2)
    max_q2 = 0.0
    for ir in range(601):
        radius = 1500 * ir / 600
        for ie in range(101):
            error = DELTA * (2 * ie / 100 - 1)
            p = radius * math.cos(error), radius * math.sin(error)
            max_q2 = max(max_q2, dist(p, (750, 250)))
    assert max_q2 <= bound_q2 + TOL < 1000

    ring = [(0.0, 0.0)] + [
        (1500 * math.cos(k * math.pi / 3), 1500 * math.sin(k * math.pi / 3))
        for k in range(6)
    ]
    points = list(disk_samples(20000)) + [
        (r * math.cos(k * math.pi / 360), r * math.sin(k * math.pi / 360))
        for r in (0, 1000, 1800) for k in range(720)
    ]
    max_q3 = max(min(dist(p, s) for s in ring) for p in points)
    outer_bound = max(
        math.sqrt(r * r + 1500**2 - 3000 * r * math.cos(math.pi / 6))
        for r in (1000, 1800)
    )
    assert outer_bound < 1000 and max_q3 <= 1000 + TOL

    a = 950.0

    def vertex(i, j):
        return a * (i + j / 2), a * math.sqrt(3) * j / 2

    nodes = {
        (i, j): vertex(i, j)
        for i in range(-4, 5) for j in range(-4, 5)
        if math.hypot(*vertex(i, j)) <= 1800 + a + TOL
    }
    assert len(nodes) == 31
    test_points = points + [p for p in nodes.values() if math.hypot(*p) <= 1800]
    max_triangle_distance = 0.0
    for p in test_points:
        t = 2 * p[1] / (a * math.sqrt(3))
        s = p[0] / a - t / 2
        i, j = math.floor(s), math.floor(t)
        if (s - i) + (t - j) <= 1:
            cell = [(i, j), (i + 1, j), (i, j + 1)]
        else:
            cell = [(i + 1, j + 1), (i + 1, j), (i, j + 1)]
        assert all(key in nodes for key in cell)
        max_triangle_distance = max(
            max_triangle_distance, max(dist(p, nodes[key]) for key in cell)
        )
    assert max_triangle_distance <= a + TOL

    # An independent check of visibility over sampled source orientations.
    normal_count = 72
    for p in test_points[::5]:
        close = [s for s in nodes.values() if TOL < dist(p, s) <= 1000]
        for k in range(normal_count):
            phi = 2 * math.pi * k / normal_count
            n = math.cos(phi), math.sin(phi)
            assert any(
                n[0] * (s[0] - p[0]) + n[1] * (s[1] - p[1]) >= -TOL
                for s in close
            )

    # The rectangle containing the first-bearing sector is covered by 110 disks.
    half_width = 1500 * math.sin(DELTA)
    row_offset = 13.2
    step = 28.0
    cover = [(step * k, row_offset * sign) for sign in (-1, 1) for k in range(55)]
    optical_bound = math.hypot(step / 2, max(row_offset, half_width - row_offset))
    assert optical_bound < 20
    max_optical = 0.0
    for ix in range(1001):
        x = 1500 * ix / 1000
        nearest_x = step * round(x / step)
        for iy in range(101):
            y = half_width * (2 * iy / 100 - 1)
            nearest_y = row_offset if y >= 0 else -row_offset
            max_optical = max(max_optical, dist((x, y), (nearest_x, nearest_y)))
    assert max_optical <= optical_bound + TOL
    snake_length = row_offset + 1512 + 2 * row_offset + 1512
    time_bound = snake_length / 5 + 109 * 3 + 5

    result = {
        "scope": "Offline geometric arithmetic and finite-sample regression checks only; no simulator calls or empirical policy-performance claims.",
        "seed": 20260911,
        "angle_bound_degrees_used": 1.005,
        "q2": {
            "safe_lens_radius_m": rho,
            "safe_lens_max_abs_transverse_m": math.sqrt(rho**2 - 750**2),
            "example_second_point_local_m": [750, 250],
            "analytic_reception_distance_upper_bound_m": bound_q2,
            "sample_max_reception_distance_m": max_q2,
            "sample_count": 601 * 101,
        },
        "q3": {
            "discovery_points": ring,
            "outer_annulus_analytic_distance_bound_m": outer_bound,
            "whole_disk_sample_max_nearest_distance_m": max_q3,
            "source_sample_count": len(points),
            "max_discovery_measurements": 7 * 20,
        },
        "q4": {
            "triangular_lattice_spacing_m": a,
            "discovery_point_count": len(nodes),
            "discovery_points": list(nodes.values()),
            "triangle_check_source_count": len(test_points),
            "triangle_sample_max_vertex_distance_m": max_triangle_distance,
            "orientation_samples_per_selected_source": normal_count,
            "visibility_source_sample_count": len(test_points[::5]),
            "max_discovery_measurements": len(nodes) * 20,
        },
        "optical_fallback": {
            "local_rectangle_m": [0, 1500, -half_width, half_width],
            "clear_point_count": len(cover),
            "analytic_cover_distance_bound_m": optical_bound,
            "sample_max_nearest_clear_distance_m": max_optical,
            "sample_count": 1001 * 101,
            "full_snake_route_length_m": snake_length,
            "worst_virtual_seconds_from_first_detection_position": time_bound,
            "exclusions": "Does not include the initial measurement, travel back from a later position, discovery travel, or HTTP/computation wall time.",
        },
        "all_assertions_passed": True,
    }
    output = Path(__file__).with_name("q234_geometry_checks.json")
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "all_assertions_passed": True,
                      "q2_bound_m": bound_q2, "q3_outer_bound_m": outer_bound,
                      "q4_points": len(nodes), "optical_bound_m": optical_bound,
                      "optical_worst_virtual_seconds": time_bound}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
