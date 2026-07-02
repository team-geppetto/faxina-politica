from __future__ import annotations

from poligrafo_politico.download_photos import download_all, fetch_bytes


class FakeResponse:
    def __init__(self, data: bytes) -> None:
        self.data = data

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.data


def test_download_all_saves_skips_and_counts_failures(tmp_path) -> None:
    calls: list[str] = []

    def fake_url_open(request, timeout):
        calls.append(request.full_url)
        if "boom" in request.full_url:
            raise TimeoutError("nope")
        return FakeResponse(b"JPEGDATA")

    deputies = [
        {"id": 1, "photo_url": "https://host/1.jpg"},
        {"id": 2, "photo_url": "https://host/boom.jpg"},  # fails every retry
        {"id": 3, "photo_url": None},  # missing url -> failure, no request
    ]

    stats = download_all(
        deputies,
        tmp_path,
        url_open=fake_url_open,
        sleep=lambda seconds: None,
    )

    assert stats == {"saved": 1, "skipped": 0, "failed": 2, "total": 3}
    assert (tmp_path / "1.jpg").read_bytes() == b"JPEGDATA"
    assert not (tmp_path / "2.jpg").exists()


def test_download_all_skips_existing(tmp_path) -> None:
    (tmp_path / "1.jpg").write_bytes(b"already")

    def fake_url_open(request, timeout):
        raise AssertionError("should not be called for existing file")

    stats = download_all(
        [{"id": 1, "photo_url": "https://host/1.jpg"}],
        tmp_path,
        url_open=fake_url_open,
        sleep=lambda seconds: None,
    )
    assert stats["skipped"] == 1
    assert stats["saved"] == 0


def test_fetch_bytes_retries_then_succeeds() -> None:
    attempts = {"n": 0}

    def flaky(request, timeout):
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise TimeoutError("slow")
        return FakeResponse(b"OK")

    assert fetch_bytes("https://host/x.jpg", url_open=flaky, sleep=lambda s: None) == b"OK"
    assert attempts["n"] == 2
