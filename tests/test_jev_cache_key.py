from jev_score import jev


def test_cache_key_differs_between_model_versions(monkeypatch):
    before = jev.text_hash("post text")
    monkeypatch.setattr(jev, "MODEL", "jev-9.9.9")
    assert jev.text_hash("post text") != before
