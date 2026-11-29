import asyncio

import pytest
from fastapi import HTTPException

from app import aidetector


def test_normalise_flattens_provider_answer():
    raw = {"aiWords": 34, "fakePercentage": 100.0, "isHuman": 0, "otherFeedback": "more text",
           "sentences": ["One.", "Two."], "status": True, "textWords": 34}
    out = aidetector.normalise(raw, "x " * 34)
    assert out["ai_percent"] == 100.0 and out["human_percent"] == 0.0
    assert out["verdict"] == "likely AI" and out["words"] == 34 and out["sentences"] == ["One.", "Two."]
    assert out["note"] == "more text"


def test_verdict_bands():
    assert aidetector.verdict(5) == "likely human"
    assert aidetector.verdict(55) == "mixed"
    assert aidetector.verdict(95) == "likely AI"


def test_normalise_survives_garbage():
    out = aidetector.normalise({"fakePercentage": "n/a"}, "a b c")
    assert out["ai_percent"] == 0.0 and out["words"] == 3


def test_detect_rejects_empty_text():
    with pytest.raises(HTTPException) as err:
        asyncio.run(aidetector.detect("   "))
    assert err.value.status_code == 400
