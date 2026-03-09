# tests/test_cache.py
import json
import time
from deep_lens.data.cache import Cache


def test_cache_set_and_get(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db")
    cache.set("AAPL:info", {"name": "Apple"})
    result = cache.get("AAPL:info")
    assert result == {"name": "Apple"}


def test_cache_miss(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db")
    result = cache.get("MISSING")
    assert result is None


def test_cache_expiry(tmp_path):
    cache = Cache(db_path=tmp_path / "test.db", ttl_seconds=1)
    cache.set("AAPL:info", {"name": "Apple"})
    time.sleep(1.1)
    result = cache.get("AAPL:info")
    assert result is None
