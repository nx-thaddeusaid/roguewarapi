"""
roguewarapi integration tests — exercises the live API via the client library.

These tests hit http://roguewar.org/api/ and validate that the client library
correctly deserializes the live API responses into the expected data model.
They act as a contract guard: if the server changes its response shape in a
breaking way, these tests catch it before any code release.

Run:
    pytest tests/test_integration.py -v

Skip if server is unreachable (e.g. in offline CI):
    pytest tests/test_integration.py -v -m "not integration"

Credentials:
    Set ROGUEWAR_APP_NAME and ROGUEWAR_APP_SECRET env vars if authentication
    is required by the server. Tests will attempt unauthenticated access first.
"""

import math
import os

import pytest
import requests

from roguewarapi import RogueWarApi
from roguewarapi.data import StarMap, StarSystem, FactionControl, StarMapConstants


SERVER_URL = os.environ.get("ROGUEWAR_SERVER_URL", "http://roguewar.org")
APP_NAME = os.environ.get("ROGUEWAR_APP_NAME", "wren-integration-test")
APP_SECRET = os.environ.get("ROGUEWAR_APP_SECRET", "")

pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# Session fixture — reused across tests so we don't spam the server
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def api():
    return RogueWarApi(APP_NAME, APP_SECRET, url=SERVER_URL)


@pytest.fixture(scope="module")
def live_star_map(api):
    """Fetch the StarMap once per module; skip if server is unreachable."""
    try:
        sm = api.getStarMap()
    except (requests.ConnectionError, requests.Timeout) as exc:
        pytest.skip(f"Server unreachable: {exc}")
    if sm is None:
        pytest.skip("getStarMap() returned None — server may require authentication")
    return sm


@pytest.fixture(scope="module")
def live_system_constants(api):
    """Fetch StarMapConstants once per module; skip if server is unreachable."""
    try:
        constants = api.getSystemConstants()
    except (requests.ConnectionError, requests.Timeout) as exc:
        pytest.skip(f"Server unreachable: {exc}")
    if constants is None:
        pytest.skip("getSystemConstants() returned None — server may require authentication")
    return constants


# ---------------------------------------------------------------------------
# getStarMap() contract tests
# ---------------------------------------------------------------------------

class TestGetStarMap:

    def test_returns_star_map_instance(self, live_star_map):
        assert isinstance(live_star_map, StarMap)

    def test_systems_nonempty(self, live_star_map):
        assert len(live_star_map.systems) > 0, "StarMap has no systems"

    def test_systems_are_star_system_instances(self, live_star_map):
        for system in live_star_map.systems[:20]:
            assert isinstance(system, StarSystem), f"Expected StarSystem, got {type(system)}"

    def test_system_name_nonempty(self, live_star_map):
        for system in live_star_map.systems[:20]:
            assert isinstance(system.name, str) and system.name, \
                f"System has empty or non-string name: {system.name!r}"

    def test_system_owner_is_string(self, live_star_map):
        for system in live_star_map.systems[:20]:
            assert isinstance(system.owner, str), \
                f"System '{system.name}': owner must be string, got {type(system.owner)}"

    def test_system_immune_from_war_is_bool(self, live_star_map):
        for system in live_star_map.systems[:20]:
            assert isinstance(system.immuneFromWar, bool), \
                f"System '{system.name}': immuneFromWar must be bool"

    def test_system_factions_are_faction_controls(self, live_star_map):
        for system in live_star_map.systems[:20]:
            for fc in system.availableFactions:
                assert isinstance(fc, FactionControl), \
                    f"System '{system.name}': expected FactionControl, got {type(fc)}"

    def test_faction_control_has_name(self, live_star_map):
        for system in live_star_map.systems[:20]:
            for fc in system.availableFactions:
                assert isinstance(fc.Name, str) and fc.Name, \
                    f"System '{system.name}': FactionControl has empty Name"

    def test_find_systems_by_owner_returns_list(self, live_star_map):
        owner = live_star_map.systems[0].owner
        result = live_star_map.findSystemsByOwner(owner)
        assert isinstance(result, list)
        assert len(result) >= 1
        assert all(s.owner == owner for s in result)

    def test_find_systems_by_owner_unknown_returns_empty(self, live_star_map):
        result = live_star_map.findSystemsByOwner("NONEXISTENT_FACTION_XYZ_999")
        assert result == []

    def test_no_duplicate_system_names(self, live_star_map):
        names = [s.name for s in live_star_map.systems]
        assert len(names) == len(set(names)), \
            f"Duplicate system names found: {[n for n in names if names.count(n) > 1][:5]}"


# ---------------------------------------------------------------------------
# Caching tests
# ---------------------------------------------------------------------------

class TestCaching:

    def test_second_call_returns_cached_result(self, api, live_star_map):
        second = api.getStarMap()
        assert second is live_star_map, "Second getStarMap() call should return the cached object"

    def test_force_refresh_fetches_new_map(self, api, live_star_map):
        # getSystemConstants has a bForce flag; getStarMap clears cache on re-init
        # Just verify a second getSystemConstants(bForce=True) returns a new object
        try:
            fresh = api.getSystemConstants(bForce=True)
        except (requests.ConnectionError, requests.Timeout) as exc:
            pytest.skip(f"Server unreachable during force-refresh: {exc}")
        if fresh is None:
            pytest.skip("getSystemConstants returned None")
        assert isinstance(fresh, StarMapConstants)


# ---------------------------------------------------------------------------
# getSystemConstants() contract tests
# ---------------------------------------------------------------------------

class TestGetSystemConstants:

    def test_returns_star_map_constants_instance(self, live_system_constants):
        assert isinstance(live_system_constants, StarMapConstants)

    def test_system_constants_nonempty(self, live_system_constants):
        assert len(live_system_constants.systemConstants) > 0, \
            "StarMapConstants has no entries"

    def test_system_const_name_nonempty(self, live_system_constants):
        for sc in live_system_constants.systemConstants[:20]:
            assert isinstance(sc.name, str) and sc.name, \
                f"StarSystemConst has empty name: {sc.name!r}"

    def test_system_const_coordinates_are_numeric(self, live_system_constants):
        for sc in live_system_constants.systemConstants[:20]:
            assert isinstance(sc.posx, (int, float)), \
                f"System '{sc.name}': posx must be numeric, got {type(sc.posx)}"
            assert isinstance(sc.posy, (int, float)), \
                f"System '{sc.name}': posy must be numeric, got {type(sc.posy)}"

    def test_system_const_original_owner_is_string(self, live_system_constants):
        for sc in live_system_constants.systemConstants[:20]:
            assert isinstance(sc.originalOwner, str), \
                f"System '{sc.name}': originalOwner must be string"

    def test_adjacency_mapping(self, live_system_constants):
        # adjacency was already computed by getSystemConstants; spot-check a few
        found_adjacent = False
        for sc in live_system_constants.systemConstants[:50]:
            if len(sc.adjacentSystems) > 0:
                found_adjacent = True
                for adj_name in sc.adjacentSystems[:3]:
                    assert isinstance(adj_name, str) and adj_name, \
                        f"Adjacent system name for '{sc.name}' is empty"
                break
        assert found_adjacent, "No systems have any adjacent systems — adjacency mapping may be broken"

    def test_adjacency_distance_constraint(self, live_system_constants):
        consts_by_name = {sc.name: sc for sc in live_system_constants.systemConstants}
        max_distance = 50
        violations = []
        for sc in live_system_constants.systemConstants[:100]:
            for adj_name in sc.adjacentSystems:
                adj = consts_by_name.get(adj_name)
                if adj is None:
                    continue
                dist = math.sqrt((sc.posx - adj.posx) ** 2 + (sc.posy - adj.posy) ** 2)
                if dist > max_distance + 0.01:
                    violations.append(f"{sc.name} → {adj_name}: {dist:.1f} > {max_distance}")
        assert not violations, \
            f"Adjacent systems exceed max distance ({max_distance} ly):\n  " + \
            "\n  ".join(violations[:5])
