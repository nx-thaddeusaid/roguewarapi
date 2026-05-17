"""Tests for RogueWarApi HTTP client methods — all requests mocked."""
import json
import pytest
from unittest.mock import MagicMock, patch, call
from roguewarapi.roguewarapi import RogueWarApi
from roguewarapi.data import StarMap


def make_api(url=None):
    return RogueWarApi('testapp', 'testsecret', url=url)


def make_response(ok=True, status_code=200, json_data=None):
    r = MagicMock()
    r.ok = ok
    r.status_code = status_code
    r.json.return_value = json_data or {}
    return r


STARMAP_JSON = {
    'systems': [
        {'name': 'Terra', 'owner': 'ComStar', 'factions': []}
    ]
}


class TestInit:
    def test_default_url(self):
        api = make_api()
        assert 'roguewar.org' in api.BaseUri

    def test_custom_url(self):
        api = make_api(url='http://custom.host')
        assert 'custom.host' in api.BaseUri

    def test_with_logger_handler(self):
        import logging
        handler = logging.StreamHandler()
        api = RogueWarApi('app', 'secret', loggerhandler=handler)
        assert api.Logger is not None


class TestGetHeaders:
    def test_no_token_no_auth_header(self):
        api = make_api()
        headers = api._getHeaders(None)
        assert 'Authorization' not in headers
        assert 'User-Agent' in headers

    def test_with_token_includes_auth(self):
        api = make_api()
        api.appToken = 'mytoken'
        headers = api._getHeaders(None)
        assert 'Bearer mytoken' in headers['Authorization']

    def test_custom_headers_merged(self):
        api = make_api()
        headers = api._getHeaders({'X-Custom': 'value'})
        assert headers['X-Custom'] == 'value'

    def test_empty_custom_header_removed(self):
        api = make_api()
        headers = api._getHeaders({'X-Remove': ''})
        assert 'X-Remove' not in headers


class TestSendGetRequest:
    def test_success_stores_last_result(self):
        api = make_api()
        with patch('requests.get', return_value=make_response(json_data={'key': 'val'})):
            result = api._sendGetRequest('endpoint')
        assert result is True
        assert api.lastResult == {'key': 'val'}

    def test_success_with_callback(self):
        api = make_api()
        captured = {}
        def cb(data): captured['data'] = data
        with patch('requests.get', return_value=make_response(json_data={'x': 1})):
            result = api._sendGetRequest('endpoint', callback=cb)
        assert result is True
        assert captured['data'] == {'x': 1}

    def test_success_with_kwargs_builds_url(self):
        api = make_api()
        with patch('requests.get', return_value=make_response()) as mock_get:
            api._sendGetRequest('endpoint', foo='bar', baz='qux')
        url = mock_get.call_args[0][0]
        assert 'foo=bar' in url
        assert 'baz=qux' in url

    def test_401_triggers_reauth_then_retries(self):
        api = make_api()
        unauth = make_response(ok=False, status_code=401)
        ok = make_response(json_data={'result': 'ok'})
        with patch('requests.get', side_effect=[unauth, ok]) as mock_get, \
             patch.object(api, '_getAuthToken', return_value=True):
            result = api._sendGetRequest('endpoint')
        assert result is True

    def test_non_401_failure_returns_false(self):
        api = make_api()
        with patch('requests.get', return_value=make_response(ok=False, status_code=500)):
            result = api._sendGetRequest('endpoint')
        assert result is False

    def test_exception_returns_false(self):
        api = make_api()
        with patch('requests.get', side_effect=Exception('network error')):
            result = api._sendGetRequest('endpoint')
        assert result is False


class TestSendPostRequest:
    def test_success_with_json_data(self):
        api = make_api()
        with patch('requests.post', return_value=make_response(json_data={'ok': True})):
            result = api._sendPostRequest('endpoint', jData='{"key":"val"}')
        assert result is True
        assert api.lastResult == {'ok': True}

    def test_success_without_json_data(self):
        api = make_api()
        with patch('requests.post', return_value=make_response(json_data={'ok': True})):
            result = api._sendPostRequest('endpoint')
        assert result is True

    def test_success_with_callback(self):
        api = make_api()
        captured = {}
        def cb(data): captured['d'] = data
        with patch('requests.post', return_value=make_response(json_data={'x': 2})):
            result = api._sendPostRequest('endpoint', callback=cb)
        assert captured['d'] == {'x': 2}

    def test_401_triggers_reauth(self):
        api = make_api()
        unauth = make_response(ok=False, status_code=401)
        ok = make_response(json_data={})
        with patch('requests.post', side_effect=[unauth, ok]), \
             patch.object(api, '_getAuthToken', return_value=True):
            result = api._sendPostRequest('endpoint')
        assert result is True

    def test_exception_returns_false(self):
        api = make_api()
        with patch('requests.post', side_effect=RuntimeError('fail')):
            result = api._sendPostRequest('endpoint')
        assert result is False

    def test_401_reauth_fails_returns_false(self):
        api = make_api()
        unauth = make_response(ok=False, status_code=401)
        with patch('requests.post', return_value=unauth), \
             patch.object(api, '_getAuthToken', return_value=False):
            result = api._sendPostRequest('endpoint')
        assert result is False

    def test_kwargs_appended_to_url(self):
        api = make_api()
        with patch('requests.post', return_value=make_response()) as mock_post:
            api._sendPostRequest('endpoint', p1='v1', p2='v2')
        url = mock_post.call_args[0][0]
        assert 'p1=v1' in url


class TestAuthCallback:
    def test_sets_app_token(self):
        api = make_api()
        api._authCallback({'access_token': 'tok123'})
        assert api.appToken == 'tok123'


class TestGetAuthToken:
    def test_calls_post_botauth(self):
        api = make_api()
        with patch.object(api, '_sendPostRequest', return_value=True) as mock_post:
            result = api._getAuthToken()
        assert result is True
        assert mock_post.call_args[0][0] == 'botauth'


class TestGetStarMap:
    def test_returns_cached_map(self):
        api = make_api()
        fake_map = StarMap()
        api.cache.placeCacheItem(api._kStarMapCacheKey, fake_map)
        result = api.getStarMap()
        assert result is fake_map

    def test_fetches_and_caches_on_miss(self):
        api = make_api()
        api.lastResult = STARMAP_JSON
        with patch.object(api, '_sendGetRequest', return_value=True):
            result = api.getStarMap()
        assert result is not None
        cached = api.cache.getCacheItem(api._kStarMapCacheKey)
        assert cached is result

    def test_returns_none_on_request_failure(self):
        api = make_api()
        with patch.object(api, '_sendGetRequest', return_value=False):
            result = api.getStarMap()
        assert result is None


class TestGetSystemConstants:
    def test_first_call_fetches_and_maps(self):
        api = make_api()
        static_data = {'Coordinates': []}
        api.lastResult = static_data
        with patch.object(api, '_sendGetRequest', return_value=True):
            result = api.getSystemConstants()
        assert result is not None
        assert api.starMapConstants is result

    def test_second_call_returns_cached(self):
        api = make_api()
        static_data = {'Coordinates': []}
        api.lastResult = static_data
        with patch.object(api, '_sendGetRequest', return_value=True) as mock_req:
            api.getSystemConstants()
            api.getSystemConstants()
        assert mock_req.call_count == 1

    def test_force_refresh_re_fetches(self):
        api = make_api()
        static_data = {'Coordinates': []}
        api.lastResult = static_data
        with patch.object(api, '_sendGetRequest', return_value=True) as mock_req:
            api.getSystemConstants()
            api.getSystemConstants(bForce=True)
        assert mock_req.call_count == 2

    def test_returns_none_on_request_failure(self):
        api = make_api()
        with patch.object(api, '_sendGetRequest', return_value=False):
            result = api.getSystemConstants()
        assert result is None
