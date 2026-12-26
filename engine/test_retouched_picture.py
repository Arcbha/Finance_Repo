"""a bought picture cleaned by hand stays a verified source while the bought one stands beside it (E-581)"""
import json
from hashlib import sha256

import pytest

import seedream


@pytest.fixture
def cleaned(tmp_path):
    path = tmp_path / "post-s3.png"
    path.write_bytes(b"cleaned")
    (tmp_path / "post-s3-bought.png").write_bytes(b"bought")
    meta = {"model": seedream.FLASH, "sha256": sha256(b"bought").hexdigest(), "retouched": {"sha256": sha256(b"cleaned").hexdigest(), "what": "a stray bar painted out"}}

    def write(**change):
        path.with_suffix(".seedream.json").write_text(json.dumps({**meta, **change}))
        return path
    return write


def test_a_recorded_retouch_is_verified(cleaned):
    assert seedream.verified(cleaned())


def test_anything_less_is_refused(cleaned, tmp_path):
    assert not seedream.verified(cleaned(retouched=None))
    assert not seedream.verified(cleaned(retouched={"sha256": sha256(b"cleaned").hexdigest()}))              # it does not say what was done
    assert not seedream.verified(cleaned(retouched={"sha256": "0" * 64, "what": "a stray bar painted out"}))
    path = cleaned()
    (tmp_path / "post-s3-bought.png").write_bytes(b"another picture")
    assert not seedream.verified(path)
    (tmp_path / "post-s3-bought.png").unlink()
    assert not seedream.verified(path)
