from collections import defaultdict
from .basejsonobject import BaseDataObject, SubObjectMap
from .starsystem import StarSystem


class StarMap(BaseDataObject):

    JSON_Type = "StarMap"

    _SubObjectMapping = [
        SubObjectMap(StarSystem, "_systems", "starsystems")
    ]

    def __init__(self):
        self._systems = [] # type: list[StarSystem]
        self._by_owner = None  # built lazily after deserialization populates _systems

    def _ensure_index(self):
        if self._by_owner is None:
            idx = defaultdict(list)
            for system in self._systems:
                idx[system.owner].append(system)
            self._by_owner = idx

    @property
    def systems(self):
        """
        :return: a list of :class:`StarSystem <roguewarapi.data.StarSystem>` objects that make up the map
        :rtype: list[StarSystem]
        """
        return self._systems

    def findSystemsByOwner(self, owner):
        self._ensure_index()
        return list(self._by_owner[owner])