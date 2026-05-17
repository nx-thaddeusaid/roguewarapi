"""Tests for roguewarapi.data.baseenum.BaseEnum."""
import pytest
from roguewarapi.data.baseenum import BaseEnum


class SampleEnum(BaseEnum):
    ALPHA = 1
    BETA = 2
    GAMMA = 3


class EmptyEnum(BaseEnum):
    pass


class TestGetMembers:
    def test_returns_public_attributes(self):
        members = SampleEnum._getMembers()
        names = [m[0] for m in members]
        assert 'ALPHA' in names
        assert 'BETA' in names
        assert 'GAMMA' in names

    def test_excludes_methods(self):
        members = SampleEnum._getMembers()
        names = [m[0] for m in members]
        assert 'findByName' not in names
        assert 'isAnItem' not in names

    def test_empty_enum(self):
        assert EmptyEnum._getMembers() == []


class TestFindByName:
    def test_found(self):
        assert SampleEnum.findByName('ALPHA') == 1
        assert SampleEnum.findByName('GAMMA') == 3

    def test_not_found_returns_minus_one(self):
        assert SampleEnum.findByName('NOSUCHITEM') == -1


class TestIsAnItem:
    def test_item_exists(self):
        assert SampleEnum.isAnItem(1) is True
        assert SampleEnum.isAnItem(2) is True

    def test_item_missing(self):
        assert SampleEnum.isAnItem(99) is False


class TestGetItemName:
    def test_found(self):
        assert SampleEnum.getItemName(1) == 'ALPHA'
        assert SampleEnum.getItemName(3) == 'GAMMA'

    def test_not_found_returns_empty_string(self):
        assert SampleEnum.getItemName(99) == ''


class TestListItemNames:
    def test_returns_all_names(self):
        names = SampleEnum.listItemNames()
        assert 'ALPHA' in names
        assert 'BETA' in names
        assert 'GAMMA' in names

    def test_empty_enum(self):
        assert EmptyEnum.listItemNames() == []


class TestGetMembersSorted:
    def test_sorted_by_value(self):
        members = SampleEnum._getMembersSorted()
        values = [m[1] for m in members]
        assert values == sorted(values)


class TestSortKey:
    def test_sort_key_returns_value(self):
        member = ('ALPHA', 1)
        assert SampleEnum._sortKey(member) == 1


class TestDocMember:
    def test_doc_member_format(self):
        member = ('ALPHA', 1)
        result = SampleEnum._docMember(member)
        assert result == ['ALPHA', '1']
