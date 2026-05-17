"""Tests for roguewarapi.data.objectcache.CacheManager."""
import time
import pytest
from roguewarapi.data.objectcache import CacheManager, CacheObject


class TestCacheObject:
    def test_stores_data_and_expiry(self):
        before = time.time()
        obj = CacheObject('value', 60)
        assert obj.data == 'value'
        assert obj.expireTime >= before + 60


class TestCacheManager:
    def test_miss_returns_none_when_key_absent(self):
        cm = CacheManager()
        assert cm.getCacheItem('missing') is None

    def test_hit_returns_data_before_expiry(self):
        cm = CacheManager()
        cm.placeCacheItem('k', 'hello', expire=60)
        assert cm.getCacheItem('k') == 'hello'

    def test_miss_returns_none_after_expiry(self):
        cm = CacheManager()
        # Place item with negative expiry so it's already expired
        cm.cache['k'] = CacheObject('stale', -1)
        assert cm.getCacheItem('k') is None

    def test_place_overwrites_existing_key(self):
        cm = CacheManager()
        cm.placeCacheItem('k', 'first', expire=60)
        cm.placeCacheItem('k', 'second', expire=60)
        assert cm.getCacheItem('k') == 'second'
