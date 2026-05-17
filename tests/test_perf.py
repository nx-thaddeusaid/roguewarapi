"""
Performance benchmarks for roguewarapi data model hot paths.

Run:  pytest tests/test_perf.py --benchmark-only
Compare: pytest tests/test_perf.py --benchmark-compare

These tests do not hit the network — all data comes from in-memory fixtures.
"""
import pytest

from roguewarapi.data import StarMap, StarSystem, FactionControl

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FACTION_JSON = {"Name": "Liao", "ActivePlayers": 2, "control": "75"}

SYSTEM_JSON = {
    "name": "Sian",
    "owner": "Liao",
    "immuneFromWar": False,
    "markerType": 0,
    "Players": 2,
    "factions": [FACTION_JSON],
}


def make_starmap_json(n: int) -> dict:
    systems = []
    owners = ["Liao", "Steiner", "Davion", "Kurita", "ComStar"]
    for i in range(n):
        systems.append(
            {
                "name": f"System_{i:04d}",
                "owner": owners[i % len(owners)],
                "immuneFromWar": i == 0,
                "markerType": 0,
                "Players": i % 5,
                "factions": [{"Name": owners[i % len(owners)], "ActivePlayers": i % 5, "control": "100"}],
            }
        )
    return {"starsystems": systems}


STARMAP_100 = make_starmap_json(100)
STARMAP_1000 = make_starmap_json(1000)
STARMAP_3000 = make_starmap_json(3000)


# ---------------------------------------------------------------------------
# Benchmarks
# ---------------------------------------------------------------------------


def test_starsystem_from_json(benchmark):
    """Deserialization of a single StarSystem from a raw dict."""
    benchmark(lambda: StarSystem().fromJson(SYSTEM_JSON))


def test_factioncontrol_from_json(benchmark):
    """Deserialization of a single FactionControl entry."""
    fc = FactionControl()
    benchmark(lambda: fc.fromJson(FACTION_JSON))


def test_starmap_from_json_100(benchmark):
    """StarMap construction from 100 systems."""
    benchmark(lambda: StarMap().fromJson(STARMAP_100))


def test_starmap_from_json_1000(benchmark):
    """StarMap construction from 1000 systems."""
    benchmark(lambda: StarMap().fromJson(STARMAP_1000))


def test_starmap_from_json_3000(benchmark):
    """StarMap construction from 3000 systems (realistic live-map size)."""
    benchmark(lambda: StarMap().fromJson(STARMAP_3000))


def test_starmap_find_by_owner(benchmark):
    """findSystemsByOwner on a 1000-system map."""
    sm = StarMap()
    sm.fromJson(STARMAP_1000)
    benchmark(lambda: sm.findSystemsByOwner("Liao"))


def test_starsystem_serialise(benchmark):
    """Serialise a StarSystem back to a raw dict (toRawJson)."""
    sys = StarSystem()
    sys.fromJson(SYSTEM_JSON)
    benchmark(sys.toRawJson)
