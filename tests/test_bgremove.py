from app import bgremove


def test_operations_map_to_upstream_paths():
    assert bgremove.OPS["remove"][0] == "/image/matte/v1"
    assert set(bgremove.OPS) == {"remove", "mask", "color", "gradient", "blur", "shadow", "generate"}
