"""Tests for roguewarapi.data.starsystemconst."""
import pytest
from roguewarapi.data.starsystemconst import StarSystemConst, StarMapConstants


class TestStarSystemConst:
    def test_defaults(self):
        s = StarSystemConst()
        assert s.name == ""
        assert s.posx == 0
        assert s.posy == 0
        assert s.originalOwner == ""
        assert s.adjacentSystems == []

    def test_adjacent_systems_property(self):
        s = StarSystemConst()
        s._adjacent.append("Solaris")
        assert "Solaris" in s.adjacentSystems


class TestStarMapConstants:
    def test_defaults(self):
        smc = StarMapConstants()
        assert smc.systemConstants == []

    def test_system_constants_property(self):
        smc = StarMapConstants()
        sc = StarSystemConst()
        sc.name = "Terra"
        smc._consts.append(sc)
        assert smc.systemConstants[0].name == "Terra"

    def test_find_system_found(self):
        smc = StarMapConstants()
        sc = StarSystemConst()
        sc.name = "Terra"
        smc._consts.append(sc)
        result = smc.findSystem("Terra")
        assert result is sc

    def test_find_system_not_found_returns_none(self):
        smc = StarMapConstants()
        result = smc.findSystem("NoSystem")
        assert result is None

    def test_map_adjacents_finds_nearby_systems(self):
        smc = StarMapConstants()

        terra = StarSystemConst()
        terra.name = "Terra"
        terra.posx = 0.0
        terra.posy = 0.0

        nearby = StarSystemConst()
        nearby.name = "Nearby"
        nearby.posx = 10.0
        nearby.posy = 0.0

        far = StarSystemConst()
        far.name = "Far"
        far.posx = 200.0
        far.posy = 0.0

        smc._consts = [terra, nearby, far]
        smc.mapAdjacents(maxDistance=50)

        assert "Nearby" in terra.adjacentSystems
        assert "Terra" in nearby.adjacentSystems
        assert "Far" not in terra.adjacentSystems

    def test_from_json_round_trip(self):
        data = {
            "Coordinates": [
                {"name": "Terra", "posx": 0.0, "posy": 0.0, "originalOwner": "ComStar"}
            ]
        }
        smc = StarMapConstants()
        smc.fromJson(data)
        assert len(smc.systemConstants) == 1
        assert smc.systemConstants[0].name == "Terra"
