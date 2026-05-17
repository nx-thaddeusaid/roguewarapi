"""Unit tests for data model classes — no network access required."""
import json

from roguewarapi.data import StarMap, StarSystem, FactionControl


STAR_SYSTEM_JSON = {
    "name": "Terra",
    "owner": "ComStar",
    "immuneFromWar": True,
    "markerType": 0,
    "Players": 3,
    "factions": [
        {"Name": "ComStar", "ActivePlayers": 3, "control": "100"},
    ],
}

STAR_MAP_JSON = {
    "starsystems": [
        {**STAR_SYSTEM_JSON},
        {
            "name": "Sian",
            "owner": "Liao",
            "immuneFromWar": False,
            "markerType": 0,
            "Players": 0,
            "factions": [],
        },
    ]
}


class TestStarSystem:
    def test_from_json(self):
        sys = StarSystem()
        assert sys.fromJson(STAR_SYSTEM_JSON) is True
        assert sys.name == "Terra"
        assert sys.owner == "ComStar"
        assert sys.immuneFromWar is True

    def test_factions_deserialized(self):
        sys = StarSystem()
        sys.fromJson(STAR_SYSTEM_JSON)
        assert len(sys.availableFactions) == 1
        assert sys.availableFactions[0].Name == "ComStar"

    def test_to_json_round_trip(self):
        sys = StarSystem()
        sys.fromJson(STAR_SYSTEM_JSON)
        raw = sys.toRawJson()
        sys2 = StarSystem()
        sys2.fromJson(raw)
        assert sys2.name == sys.name
        assert sys2.owner == sys.owner

    def test_equality(self):
        s1, s2 = StarSystem(), StarSystem()
        s1.fromJson(STAR_SYSTEM_JSON)
        s2.fromJson(STAR_SYSTEM_JSON)
        assert s1 == s2

    def test_inequality_different_owner(self):
        s1, s2 = StarSystem(), StarSystem()
        s1.fromJson(STAR_SYSTEM_JSON)
        s2.fromJson({**STAR_SYSTEM_JSON, "owner": "Davion"})
        assert s1 != s2


class TestStarMap:
    def test_from_json(self):
        sm = StarMap()
        assert sm.fromJson(json.dumps(STAR_MAP_JSON)) is True
        assert len(sm.systems) == 2

    def test_find_systems_by_owner(self):
        sm = StarMap()
        sm.fromJson(json.dumps(STAR_MAP_JSON))
        comstar = sm.findSystemsByOwner("ComStar")
        assert len(comstar) == 1
        assert comstar[0].name == "Terra"

    def test_find_systems_by_owner_no_match(self):
        sm = StarMap()
        sm.fromJson(json.dumps(STAR_MAP_JSON))
        assert sm.findSystemsByOwner("Davion") == []

    def test_empty_map(self):
        sm = StarMap()
        sm.fromJson(json.dumps({"starsystems": []}))
        assert sm.systems == []


class TestFactionControl:
    def test_fields(self):
        fc = FactionControl()
        fc.fromJson({"Name": "Kurita", "ActivePlayers": 2, "control": "75"})
        assert fc.Name == "Kurita"
        assert fc.ActivePlayers == 2
        assert fc.control == "75"

    def test_pretty_name(self):
        fc = FactionControl()
        fc.fromJson({"Name": "JadeFalcon", "ActivePlayers": 0, "control": "0"})
        assert fc.prettyName == "Jade Falcon"
