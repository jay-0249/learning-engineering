import hashlib

from servekit.config import MODELS
from servekit.fetch import sha256_of


def test_sha256_streams_large_files(tmp_path):
    p = tmp_path / "blob.bin"
    data = b"parcel" * 500_000           # 3 MB, read in 1 MiB chunks
    p.write_bytes(data)
    assert sha256_of(p) == hashlib.sha256(data).hexdigest()


def test_one_flipped_byte_changes_the_digest(tmp_path):
    p = tmp_path / "blob.bin"
    p.write_bytes(b"a" * 1000)
    good = sha256_of(p)
    p.write_bytes(b"a" * 999 + b"b")
    assert sha256_of(p) != good


def test_catalogue_is_well_formed():
    for m in MODELS.values():
        assert len(m.sha256) == 64 and m.size > 100 * 2**20
        assert m.url.startswith("https://huggingface.co/") and m.file.endswith(".gguf")
