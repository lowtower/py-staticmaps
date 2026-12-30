# py-staticmaps

import hashlib
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import staticmaps
from staticmaps.tile_downloader import TileDownloader


@pytest.mark.parametrize("name", ["", "..", "../tiles", "/tmp/tiles", "München", "a/b", "a b", "A B"])
def test_cache_key_is_safe_and_deterministic(name: str) -> None:
    expected = hashlib.sha256(name.encode("utf-8")).hexdigest()
    assert TileDownloader().sanitized_name(name) == expected


def test_cache_does_not_mix_similar_names(tmp_path: Path) -> None:
    downloader = TileDownloader()
    a = staticmaps.TileProvider("a/b", "https://example.test/$z/$x/$y")
    b = staticmaps.TileProvider("a b", "https://example.test/$z/$x/$y")
    with patch("staticmaps.tile_downloader.requests.get") as get:
        get.side_effect = [Mock(status_code=200, content=b"a"), Mock(status_code=200, content=b"b")]
        assert downloader.get(a, str(tmp_path), 1, 0, 0) == b"a"
        assert downloader.get(b, str(tmp_path), 1, 0, 0) == b"b"
        assert TileDownloader().get(a, str(tmp_path), 1, 0, 0) == b"a"
        assert TileDownloader().get(b, str(tmp_path), 1, 0, 0) == b"b"
        assert get.call_count == 2
