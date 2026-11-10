"""Reject forged, incomplete or corrupted scientific inputs."""

import hashlib
import json
import zipfile

import pytest

from trinity.viz.manifest import digest, read_source
from trinity.viz.models import SourceRef


@pytest.fixture
def scientific_source(tmp_path):
    report = {"protocol_id": "trinity-3q-entanglement-v0.1", "passed": True}
    (tmp_path / "report.json").write_text(json.dumps(report))
    with zipfile.ZipFile(tmp_path / "sources.zip", "w") as archive:
        archive.writestr("original.py", b"evidence")
    manifest = {
        "protocol_id": report["protocol_id"],
        "accepted": True,
        "complete": True,
        "artifacts_complete": True,
        "hashes_sha256": {"original.py": hashlib.sha256(b"evidence").hexdigest()},
        "artifacts_sha256": {n: digest(tmp_path / n) for n in ("report.json", "sources.zip")},
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    return tmp_path, manifest, path


def reference(path, manifest):
    return SourceRef(path.name, digest(path), manifest["protocol_id"])


def test_valid_source_and_tampered_artifact(scientific_source):
    root, manifest, path = scientific_source
    ref = reference(path, manifest)
    assert read_source(root, ref)[0]["passed"]
    (root / "report.json").write_text("{}")
    with pytest.raises(ValueError, match="Artifact hash"):
        read_source(root, ref)


def test_rejected_manifest_and_pin(scientific_source):
    root, manifest, path = scientific_source
    ref = reference(path, manifest)
    manifest["accepted"] = False
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Manifest hash"):
        read_source(root, ref)
    with pytest.raises(ValueError, match="not accepted"):
        read_source(root, reference(path, manifest))


def test_archived_source_is_checked(scientific_source):
    root, manifest, path = scientific_source
    manifest["hashes_sha256"]["original.py"] = "0" * 64
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="Archived scientific"):
        read_source(root, reference(path, manifest))
