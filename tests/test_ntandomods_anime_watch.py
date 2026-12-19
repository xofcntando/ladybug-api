from app import ntandomods_anime as a, ntandomods_watch as w


def test_gif_actions_valid():
    assert len(a._ACTIONS) == 40
    assert a._check("HUG") == "hug"


def test_moods_complete():
    assert all(len(v["titles"]) == 8 for v in a.MOODS.values())
    assert all(m in a.MOODS for m in ["hype", "chill", "sports"])


def test_harare_offset():
    assert a.HARARE.utcoffset(None).total_seconds() == 7200


def test_watch_helpers():
    assert w._date("2026-12-19") == "2026-12-19"
    assert w._text("<p>Hi <b>there</b></p>") == "Hi there"
