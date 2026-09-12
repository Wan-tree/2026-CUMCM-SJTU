"""Replace fixed discovery visits using complete geometric responsibility cells."""
from __future__ import annotations

import math
import time
from collections import OrderedDict

from q3_discovery_regions import (build_regions, residual_vertices,
    closest_cover_point, verify_region_certificate, DISTANCE_MARGIN, RECEPTION_LOWER)
from q3_geometry import finite_point


class RegionDiscoveryMixin:
    def __init__(self, *args, region_search=False, region_route="joint",
                 region_free=True, region_smooth=False, region_split=False,
                 region_initial_fixed=False, region_cover_route=False,
                 shared_value=False, shared_limit=2, **kwargs):
        # Keep the rejected research options in the constructor for compatibility.
        if region_split or region_smooth or region_cover_route or shared_value:
            raise ValueError('This candidate supports only basic certified region search; optional research modules are not included')
        super().__init__(*args, **kwargs)
        if region_route not in {"joint", "defer"}:
            raise ValueError("Invalid region_route")
        if region_search and not self.use_shrink:
            raise ValueError("region_search and shared_value require the circle-shrink policy")
        if region_search and getattr(self, "rotate_ring", False):
            raise ValueError("region_search and rotate_ring cannot change the responsibility layout together")
        if region_search and getattr(self, "station_sweep", False):
            raise ValueError("region_search and station_sweep select incompatible search routes")
        if isinstance(shared_limit, bool) or not isinstance(shared_limit, int) or shared_limit < 0:
            raise ValueError("shared_limit must be a nonnegative integer")
        self.region_search, self.region_route, self.region_free = region_search, region_route, region_free
        self.region_initial_fixed = bool(region_initial_fixed)
        self.discovery_regions = build_regions(self.stations) if region_search else []
        self.region_done = {j: set() for j in self.states}
        self._region_cache = {}
        self._shared_region_cache = OrderedDict()

    def _remaining_regions(self, channel):
        return set(range(len(self.discovery_regions))) - self.region_done[channel]

    def remaining_request_bound(self):
        bound = super().remaining_request_bound()
        if getattr(self, "region_search", False):
            extra_regions = max(0, len(getattr(self, "discovery_regions", ())) - 7)
            bound += extra_regions * sum(state.status == "UNKNOWN"
                                         for state in getattr(self, "states", {}).values())
        return bound

    def _region_vertices(self, state, index):
        # ChannelState replaces cells whenever it clips/excludes geometry.
        # Identity plus observation count therefore names the current version;
        # retaining the reference also prevents accidental object-id reuse.
        cached = self._region_cache.get(state.channel)
        count = len(state.observations)
        if (cached is None or cached['cells'] is not state.cells
                or cached['observation_count'] != count):
            # Different UNKNOWN channels often have identical complete
            # geometry. Reuse only a key containing EVERY cell coordinate;
            # observation counts or locations alone cannot establish equality.
            geometry_key = tuple(tuple(finite_point(vertex) for vertex in cell)
                                 for cell in state.cells)
            shared = self._shared_region_cache.get(geometry_key)
            if shared is None:
                shared = {}
                self._shared_region_cache[geometry_key] = shared
                if len(self._shared_region_cache) > 64:
                    self._shared_region_cache.popitem(last=False)
            else:
                self._shared_region_cache.move_to_end(geometry_key)
            cached = {'cells': state.cells, 'observation_count': count,
                      'geometry_key': geometry_key, 'regions': shared}
            self._region_cache[state.channel] = cached
        if index not in cached['regions']:
            cached['regions'][index] = tuple(residual_vertices(state.cells, self.discovery_regions[index]))
        return cached['regions'][index]

    def _covered_regions(self, state, position):
        # Match the geometry module's certificate, reusing only its residual
        # vertices. _measure independently reconstructs every accepted region.
        position = finite_point(position)
        covered = {}
        for index in sorted(self._remaining_regions(state.channel)):
            vertices = self._region_vertices(state, index)
            upper = max((math.dist(vertex, position) for vertex in vertices), default=0.)
            upper = upper + DISTANCE_MARGIN if vertices else 0.
            if upper < RECEPTION_LOWER:
                covered[index] = {
                    'kind': 'whole_discovery_region' if vertices else 'empty_discovery_region',
                    'region_index': index, 'point': list(position),
                    'requires_measurement': bool(vertices),
                    'vertices': [list(vertex) for vertex in vertices],
                    'distance_upper': upper, 'reception_radius_lower_m': RECEPTION_LOWER,
                }
        return covered

    def _empty_regions(self, state):
        for k in sorted(self._remaining_regions(state.channel)):
            if not self._region_vertices(state, k):
                self.region_done[state.channel].add(k)
                self.decisions.append({"kind": "discovery_region_empty", "channel": state.channel,
                    "region": k, "observation_count": len(state.observations)})

    def _resolve_absences(self):
        super()._resolve_absences()
        if not getattr(self, "region_search", False):
            return
        for channel, state in self.states.items():
            count = len(self.discovery_regions)
            if state.status == "UNKNOWN" and count and len(self.region_done[channel]) == count:
                state.status = "ABSENT"
                self.absence_reasons[channel] = ("seven_responsibility_regions_certified_negative" if count == 7
                                                else "responsibility_regions_certified_negative")

    def _measure(self, channel, position, station_index=None):
        state = self.states[channel]
        certificates = {}
        if self.region_search and state.status == "UNKNOWN":
            certificates = self._covered_regions(state, position)
            for k, certificate in certificates.items():
                if not verify_region_certificate(certificate, state.cells, self.discovery_regions, position):
                    raise ValueError("Unverified responsibility region")
        try:
            response = super()._measure(channel, position, station_index)
        finally:
            self._region_cache.pop(channel, None)
        if response and response['measure_result'] == 'no_signal' and certificates:
            for k, certificate in certificates.items():
                self.region_done[channel].add(k)
                self.decisions.append({"kind": "discovery_region_negative", "channel": channel,
                    "region": k, "position": list(position), "certificate": certificate,
                    "observation_count": len(state.observations)})
            self._resolve_absences()
        return response

    def _scan_replacement_here(self, position):
        if math.dist(position, self.client.position) > 1e-6:
            return
        choices = []
        for state in self.states.values():
            if state.status != 'UNKNOWN':
                continue
            self._empty_regions(state)
            covered = self._covered_regions(state, position)
            count = sum(bool(c['requires_measurement']) for c in covered.values())
            if count:
                choices.append((state.channel != self.client.current_channel, -count, state.channel))
        self._resolve_absences()
        for _, _, channel in sorted(choices):
            if self.states[channel].status != 'UNKNOWN':
                continue
            if math.dist(position, self.client.position) > 1e-6:
                break
            response = self._measure(channel, position)
            if response is None:
                return
            if response['measure_result'] == 'near':
                self._process_source(channel)
                if self.stop_reason:
                    return

    def _after_scan_batch(self, position):
        if self.region_search:
            self._scan_replacement_here(position)
        if self.stop_reason is None:
            super()._after_scan_batch(position)

    def _after_service(self):
        if self.region_search and not self.share_anywhere:
            self._scan_replacement_here(self.client.position)
        super()._after_service()

    def _initial_station_work(self, unknown, deadline):
        # The partition stays fixed. Before the first positive observation,
        # merge pending child obligations by their ORIGINAL receiver station.
        # An actual negative there still retires each child via its independent
        # region certificate; neither the region ledger nor station visits are
        # inferred from this scheduling proposal.
        station_channels, station_regions = {}, {}
        for index, region in enumerate(self.discovery_regions):
            channels = {state.channel for state in unknown if index not in self.region_done[state.channel]}
            if not channels:
                continue
            station = region.get('station_index', index)
            station_channels.setdefault(station, set()).update(channels)
            station_regions.setdefault(station, []).append(index)
        points = {('station', index): tuple(self.stations[index]) for index in station_channels}
        if not points:
            return None, None
        route, length = self._open_route(points, self.client.position, deadline)
        station = route[0][1]
        point = points[route[0]]
        self._exit_hint = points[route[1]] if len(route) > 1 else None
        channels = sorted(station_channels[station], key=lambda j: (j != self.client.current_channel, j))
        return {'station': station, 'regions': station_regions[station],
                'position': point, 'channels': channels,
                'method': 'original_stations_until_first_source', 'initial_fixed_phase': True,
                'proxy_route': route, 'proxy_movement_m': length, 'global_optimality_claim': False,
                'gain': 0., 'score': 0.,
                'virtual_cost_s': math.dist(point, self.client.position) / 5 + 6 * len(channels),
                'prefix_length': len(channels)}, None

    def _select_work(self, active, unknown, deadline):
        if not self.region_search:
            return super()._select_work(active, unknown, deadline)
        for state in unknown:
            self._empty_regions(state)
        self._resolve_absences()
        unknown = [s for s in unknown if s.status == 'UNKNOWN']
        if (self.region_initial_fixed and
                not any(state.status in {'ACTIVE', 'CLEARED'} for state in self.states.values())):
            return self._initial_station_work(unknown, deadline)
        points = {('source', s.channel): self._source_point(s) for s in active}
        region_channels = {}
        if unknown and (not active or self.region_route == 'joint'):
            for k, region in enumerate(self.discovery_regions):
                channels = [s.channel for s in unknown if k not in self.region_done[s.channel]]
                if not channels:
                    continue
                vertices = [p for j in channels for p in self._region_vertices(self.states[j], k)]
                point = tuple(region['station'])
                if self.region_free and time.monotonic() < deadline:
                    candidate = closest_cover_point(vertices, self.client.position, deadline=deadline)
                    if candidate is not None:
                        point = candidate
                points['region', k] = point
                region_channels[k] = channels
        if not points:
            return None, None
        route, length = self._open_route(points, self.client.position, deadline)
        self._exit_hint = points[route[1]] if len(route) > 1 else None
        kind, index = route[0]
        record = {'method': 'responsibility_region_route', 'proxy_route': route,
                  'proxy_movement_m': length, 'global_optimality_claim': False}
        if kind == 'source':
            return None, (index, {'kind': 'source_schedule', 'first': index, **record})
        point = points['region', index]
        channels = region_channels[index]
        channels.sort(key=lambda j: (j != self.client.current_channel, j))
        # A replacement position is deliberately NOT marked as a station visit.
        region = self.discovery_regions[index]
        original_station = region.get('station_index', index)
        station = original_station if math.dist(point, self.stations[original_station]) < 1e-7 else None
        return {'station': station, 'region': index, 'position': point, 'channels': channels,
                'gain': 0., 'score': 0., 'virtual_cost_s': math.dist(point, self.client.position) / 5 + 6 * len(channels),
                'prefix_length': len(channels), **record}, None
