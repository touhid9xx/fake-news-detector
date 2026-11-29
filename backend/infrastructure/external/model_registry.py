"""ModelRegistry: the ONLY module that calls torch.load."""

from __future__ import annotations

import json
import logging
import pickle
from pathlib import Path
from typing import Any, cast

import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


class LSTMClassifier(nn.Module):
    """Embedding + LSTM binary classifier. Must match training architecture."""

    def __init__(
        self,
        vocab_size: int,
        embedding_dim: int = 128,
        hidden_dim: int = 128,
        num_layers: int = 1,
        dropout: float = 0.3,
    ) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(x)
        _, (hidden, _) = self.lstm(embedded)
        hidden_t = cast(torch.Tensor, hidden)
        out = self.fc(self.dropout(hidden_t[-1])).squeeze(-1)
        return cast(torch.Tensor, out)


class ModelRegistry:
    """Loads and holds model + vocab + metadata from artifacts dir."""

    def __init__(self, artifacts_dir: str | Path, expected_version: str | None = None) -> None:
        self._artifacts_dir = Path(artifacts_dir)
        self._expected_version = expected_version
        self._model: LSTMClassifier | None = None
        self._vocab: dict[str, int] | None = None
        self._metadata: dict[str, Any] | None = None

    def load(self) -> None:
        """Load artifacts. Raises FileNotFoundError or ValueError on failure."""
        model_path = self._artifacts_dir / "model.pt"
        vocab_path = self._artifacts_dir / "vocab.pkl"
        meta_path = self._artifacts_dir / "training_metadata.json"

        if not model_path.exists() or not vocab_path.exists() or not meta_path.exists():
            raise FileNotFoundError(f"Missing artifacts in {self._artifacts_dir}")

        with meta_path.open("r", encoding="utf-8") as f:
            metadata = json.load(f)

        version = metadata.get("version", "")
        if self._expected_version and version != self._expected_version:
            raise ValueError(
                f"Version mismatch: expected {self._expected_version}, artifact has {version}"
            )

        with vocab_path.open("rb") as f:
            vocab = pickle.load(f)

        model = LSTMClassifier(
            vocab_size=len(vocab),
            embedding_dim=metadata.get("embedding_dim", 128),
            hidden_dim=metadata.get("hidden_dim", 128),
            num_layers=metadata.get("num_layers", 1),
            dropout=metadata.get("dropout", 0.3),
        )
        state = torch.load(model_path, map_location="cpu", weights_only=True)
        model.load_state_dict(state)
        model.eval()

        self._model = model
        self._vocab = vocab
        self._metadata = metadata
        logger.info("model_registry_loaded", extra={"version": version, "vocab_size": len(vocab)})

    def get(self) -> tuple[LSTMClassifier, dict[str, int], dict[str, Any]]:
        if self._model is None or self._vocab is None or self._metadata is None:
            raise RuntimeError("ModelRegistry not loaded. Call load() first.")
        return self._model, self._vocab, self._metadata

    def is_loaded(self) -> bool:
        return self._model is not None
