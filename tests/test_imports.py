"""Smoke tests — verify the package and all submodules import cleanly."""


def test_package_import():
    import roguewarapi
    assert roguewarapi is not None


def test_api_class_import():
    from roguewarapi import RogueWarApi
    assert RogueWarApi is not None


def test_data_submodule_imports():
    from roguewarapi.data import (
        StarMap,
        StarSystem,
        CacheManager,
        StarSystemConst,
        StarMapConstants,
        FactionControl,
        kFactions,
        GlobalData,
    )
    for cls in (StarMap, StarSystem, CacheManager, StarSystemConst,
                StarMapConstants, FactionControl, kFactions, GlobalData):
        assert cls is not None
