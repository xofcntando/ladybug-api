from app import testvideo as t


def test_clip_exists_and_is_small():
    assert t.CLIP.exists() and 1_000 < t.CLIP.stat().st_size < 500_000
    assert t.CLIP.read_bytes()[4:8] == b"ftyp"  # valid mp4


def test_receipt():
    r = t._receipt()
    assert r["ok"] and r["video"]["path"] == "/v1/test/video"
