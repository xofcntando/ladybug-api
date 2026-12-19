from app import dstv as d


def test_directory():
    nums = [c["number"] for c in d.DSTV_FREE if c["number"]]
    assert len(nums) == len(set(nums))
    assert {191, 192, 193, 194, 404, 405, 291} <= set(nums)
    assert any(c["name"] == "ZBC TV" and c["country"] == "ZW" for c in d.DSTV_FREE)


def test_find_and_filter():
    st = {"by_country": {"ZA": [{"id": "SABC1.za", "name": "SABC 1", "alt_names": [], "categories": ["general"]}]}}
    assert d._find_dstv(st, d.DSTV_FREE[0])["id"] == "SABC1.za"
    assert d._find_dstv(st, d.DSTV_FREE[1]) is None
    assert d._filter(st["by_country"]["ZA"], "general", "sabc1")
    assert not d._filter(st["by_country"]["ZA"], "news", None)
