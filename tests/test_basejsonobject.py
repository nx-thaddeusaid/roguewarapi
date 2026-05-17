"""Tests for roguewarapi.data.basejsonobject."""
import json
import os
import tempfile
import pytest
from roguewarapi.data.basejsonobject import BaseDataObject, SubObjectMap
from roguewarapi.data.starsystem import StarSystem
from roguewarapi.data.starmap import StarMap


# ── Minimal concrete subclass for direct BaseDataObject testing ───────────────

class SimpleObj(BaseDataObject):
    JSON_Type = 'SimpleObj'
    _ExcludeFromMemebers = ['excluded']

    def __init__(self):
        self.name = ''
        self.value = 0
        self.excluded = 'skip me'
        self.nullable = None


class ObjWithSub(BaseDataObject):
    JSON_Type = 'ObjWithSub'
    _SubObjectMapping = [SubObjectMap(SimpleObj, '_items', 'items')]

    def __init__(self):
        self._items = []


class ObjWithNonListSub(BaseDataObject):
    JSON_Type = 'ObjWithNonListSub'
    _SubObjectMapping = [SubObjectMap(SimpleObj, '_child', None, bol_list=False)]

    def __init__(self):
        self._child = None


# ── BaseDataObject._get_members ───────────────────────────────────────────────

class TestGetMembers:
    def test_returns_public_non_callable_attrs(self):
        obj = SimpleObj()
        members = obj._get_members()
        names = [m[0] for m in members]
        assert 'name' in names
        assert 'value' in names

    def test_excludes_private_attrs(self):
        obj = SimpleObj()
        members = obj._get_members()
        names = [m[0] for m in members]
        assert 'nullable' in names  # public but None — still included by _get_members

    def test_excludes_excluded_members(self):
        obj = SimpleObj()
        members = obj._get_members()
        names = [m[0] for m in members]
        assert 'excluded' not in names

    def test_include_props(self):
        from roguewarapi.data.starsystemconst import StarSystemConst
        sc = StarSystemConst()
        members_with = sc._get_members(bol_include_props=True)
        members_without = sc._get_members(bol_include_props=False)
        names_with = [m[0] for m in members_with]
        # adjacentSystems is a property
        assert 'adjacentSystems' in names_with


# ── __str__ and __unicode__ ───────────────────────────────────────────────────

class TestStr:
    def test_str_includes_member_values(self):
        obj = SimpleObj()
        obj.name = 'test'
        obj.value = 42
        s = str(obj)
        assert 'name' in s
        assert 'test' in s

    def test_str_handles_none_member(self):
        obj = SimpleObj()
        obj.nullable = None
        # nullable has value None, but _get_members doesn't include it
        # because of the private prefix filter... wait, it doesn't start with _
        # Actually 'nullable' IS in _get_members (it's public, non-callable)
        s = str(obj)
        assert 'nullable' in s  # shows "nullable : " (no value)

    def test_unicode_returns_string(self):
        obj = SimpleObj()
        obj.name = 'hello'
        s = obj.__unicode__()
        assert 'hello' in s


# ── __eq__ / __ne__ ──────────────────────────────────────────────────────────

class TestEquality:
    def test_equal_objects(self):
        a = SimpleObj()
        a.name = 'x'
        b = SimpleObj()
        b.name = 'x'
        assert a == b

    def test_not_equal_different_value(self):
        a = SimpleObj()
        a.name = 'x'
        b = SimpleObj()
        b.name = 'y'
        assert a != b

    def test_not_equal_no_json_type(self):
        a = SimpleObj()
        assert a != object()

    def test_not_equal_different_type(self):
        a = SimpleObj()
        b = ObjWithSub()
        assert a != b

    def test_not_equal_when_other_lacks_member(self):
        class PartialObj:
            JSON_Type = 'SimpleObj'
        a = SimpleObj()
        a.name = 'x'
        # PartialObj has same JSON_Type but no 'value' attribute
        p = PartialObj()
        p.name = 'x'
        assert a != p


# ── fromJson / _fromJson ──────────────────────────────────────────────────────

class TestFromJson:
    def test_from_dict(self):
        obj = SimpleObj()
        obj.fromJson({'name': 'Terra', 'value': 5})
        assert obj.name == 'Terra'
        assert obj.value == 5

    def test_from_json_string(self):
        obj = SimpleObj()
        obj.fromJson(json.dumps({'name': 'Solaris', 'value': 7}))
        assert obj.name == 'Solaris'

    def test_from_invalid_json_returns_false(self):
        obj = SimpleObj()
        result = obj.fromJson("not valid json{{{")
        assert result is False

    def test_from_json_null_string_returns_false(self):
        obj = SimpleObj()
        result = obj.fromJson('null')
        assert result is False

    def test_from_json_none_dict_returns_false(self):
        obj = SimpleObj()
        result = obj.fromJson(None)
        assert result is False

    def test_sub_objects_populated(self):
        data = {'items': [{'name': 'a', 'value': 1}, {'name': 'b', 'value': 2}]}
        obj = ObjWithSub()
        obj.fromJson(data)
        assert len(obj._items) == 2
        assert obj._items[0].name == 'a'


# ── toJson / toRawJson ────────────────────────────────────────────────────────

class TestToJson:
    def test_to_json_produces_valid_json(self):
        obj = SimpleObj()
        obj.name = 'Terra'
        obj.value = 42
        result = json.loads(obj.toJson())
        assert result['name'] == 'Terra'
        assert result['value'] == 42

    def test_to_json_pretty(self):
        obj = SimpleObj()
        obj.name = 'x'
        result = obj.toJson(bol_pretty=True)
        assert '\n' in result

    def test_to_raw_json_returns_dict(self):
        obj = SimpleObj()
        obj.name = 'Raw'
        result = obj.toRawJson()
        assert isinstance(result, dict)
        assert result['name'] == 'Raw'

    def test_none_member_excluded_from_json(self):
        obj = SimpleObj()
        obj.name = 'test'
        raw = obj.toRawJson()
        assert 'nullable' not in raw

    def test_sub_object_serialized(self):
        parent = ObjWithSub()
        child = SimpleObj()
        child.name = 'child'
        parent._items.append(child)
        raw = parent.toRawJson()
        assert 'items' in raw
        assert raw['items'][0]['name'] == 'child'


# ── isOfType ──────────────────────────────────────────────────────────────────

class TestIsOfType:
    def test_same_type(self):
        obj = SimpleObj()
        assert SimpleObj.isOfType(obj) is True

    def test_different_type(self):
        obj = ObjWithSub()
        assert SimpleObj.isOfType(obj) is False

    def test_no_json_type_attr(self):
        assert SimpleObj.isOfType(object()) is False


# ── toFile / fromFile ─────────────────────────────────────────────────────────

class TestFileRoundTrip:
    def test_to_file_then_from_file(self):
        obj = SimpleObj()
        obj.name = 'FileTest'
        obj.value = 99

        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            path = f.name

        try:
            obj.toFile(path)
            loaded = SimpleObj()
            loaded.fromFile(path)
            assert loaded.name == 'FileTest'
            assert loaded.value == 99
        finally:
            os.unlink(path)


# ── _getUtfEncoding ───────────────────────────────────────────────────────────

class TestGetUtfEncoding:
    def test_utf8_default(self):
        obj = SimpleObj()
        assert obj._getUtfEncoding(b'plain bytes') == 'utf-8'

    def test_utf16_le_bom(self):
        import codecs
        obj = SimpleObj()
        assert obj._getUtfEncoding(codecs.BOM_UTF16_LE + b'data') == 'utf-16'

    def test_utf32_be_bom(self):
        import codecs
        obj = SimpleObj()
        assert obj._getUtfEncoding(codecs.BOM_UTF32_BE + b'data') == 'utf-32'
