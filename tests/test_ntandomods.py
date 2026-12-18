from app import ntandomods as n


def test_quotes_dataset():
    assert len(n.QUOTES) == 1000
    assert [q["id"] for q in n.QUOTES] == list(range(1, 1001))
    assert len({q["quote"].lower() for q in n.QUOTES}) == 1000
    assert all(q["quote"] and q["author"] for q in n.QUOTES)


def test_filter():
    assert n._filter("zzzzqqq", None) == []
    assert all("rumi" in q["author"].lower() for q in n._filter(None, "Rumi"))
