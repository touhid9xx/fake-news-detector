"""ModelRegistry load + validation tests using tiny fixtures."""

from pathlib import Path

import pytest

from infrastructure.external.model_registry import ModelRegistry

FIXTURE_DIR = Path(__file__).parent.parent / "fixtures" / "tiny_artifacts"


def test_registry_loads_valid_artifacts() -> None:
    registry = ModelRegistry(FIXTURE_DIR, expected_version="1.0.0")
    registry.load()
    assert registry.is_loaded()
    model, vocab, metadata = registry.get()
    assert len(vocab) == 5
    assert metadata["version"] == "1.0.0"
    assert model.training is False  # eval() was called


def test_registry_rejects_version_mismatch() -> None:
    registry = ModelRegistry(FIXTURE_DIR, expected_version="9.9.9")
    with pytest.raises(ValueError, match="Version mismatch"):
        registry.load()
    assert not registry.is_loaded()


def test_registry_raises_on_missing_artifacts(tmp_path: Path) -> None:
    registry = ModelRegistry(tmp_path)
    with pytest.raises(FileNotFoundError):
        registry.load()
