"""Training script. Writes model.pt + vocab.pkl + training_metadata.json."""

from __future__ import annotations

import json
import pickle
import random
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Dataset
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent))

from application.preprocess import build_vocab, encode  # noqa: E402
from infrastructure.external.model_registry import LSTMClassifier  # noqa: E402

SEED = 42
MAX_LEN = 500
EMBEDDING_DIM = 128
HIDDEN_DIM = 128
NUM_LAYERS = 1
DROPOUT = 0.3
BATCH_SIZE = 64
EPOCHS = 3
LR = 1e-3


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_isot(data_dir: Path) -> tuple[list[str], list[int]]:
    """Load True.csv (label=1 real) and Fake.csv (label=0 fake)."""
    import csv

    texts: list[str] = []
    labels: list[int] = []

    true_path = data_dir / "True.csv"
    fake_path = data_dir / "Fake.csv"

    if not true_path.exists() or not fake_path.exists():
        raise FileNotFoundError(f"Missing True.csv or Fake.csv in {data_dir}")

    for path, label in [(true_path, 1), (fake_path, 0)]:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f)
            for row in reader:
                text = f"{row.get('title', '')} {row.get('text', '')}".strip()
                if text:
                    texts.append(text)
                    labels.append(label)

    return texts, labels


class ISOTDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    def __init__(self, texts: list[str], labels: list[int], vocab: dict[str, int]):
        self.encoded = [encode(t, vocab, MAX_LEN) for t in texts]
        self.labels = labels

    def __len__(self) -> int:
        return len(self.labels)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, torch.Tensor]:
        return (
            torch.tensor(self.encoded[idx], dtype=torch.long),
            torch.tensor(self.labels[idx], dtype=torch.float32),
        )


def evaluate(
    model: nn.Module, loader: DataLoader[tuple[torch.Tensor, torch.Tensor]]
) -> dict[str, float]:
    model.eval()
    all_preds: list[int] = []
    all_labels: list[int] = []
    with torch.no_grad():
        for x, y in loader:
            logits = model(x)
            preds = (torch.sigmoid(logits) > 0.5).int().tolist()
            all_preds.extend(preds)
            all_labels.extend(y.int().tolist())
    return {
        "accuracy": float(accuracy_score(all_labels, all_preds)),
        "precision": float(precision_score(all_labels, all_preds, zero_division=0)),
        "recall": float(recall_score(all_labels, all_preds, zero_division=0)),
        "f1": float(f1_score(all_labels, all_preds, zero_division=0)),
    }


def main() -> None:
    set_seed(SEED)
    data_dir = Path(__file__).parent / "data"
    artifacts_dir = Path(__file__).parent / "artifacts"
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    print("Loading ISOT dataset...")
    texts, labels = load_isot(data_dir)
    print(f"Loaded {len(texts)} articles ({sum(labels)} real, {len(labels) - sum(labels)} fake)")

    train_texts, val_texts, train_labels, val_labels = train_test_split(
        texts, labels, test_size=0.2, random_state=SEED, stratify=labels
    )
    val_texts, test_texts, val_labels, test_labels = train_test_split(
        val_texts, val_labels, test_size=0.5, random_state=SEED, stratify=val_labels
    )

    print("Building vocabulary...")
    vocab = build_vocab(train_texts, max_size=20000, min_freq=2)
    print(f"Vocabulary size: {len(vocab)}")

    train_ds = ISOTDataset(train_texts, train_labels, vocab)
    val_ds = ISOTDataset(val_texts, val_labels, vocab)
    test_ds = ISOTDataset(test_texts, test_labels, vocab)

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE)
    test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE)

    model = LSTMClassifier(len(vocab), EMBEDDING_DIM, HIDDEN_DIM, NUM_LAYERS, DROPOUT)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    criterion = nn.BCEWithLogitsLoss()

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0.0
        for x, y in tqdm(train_loader, desc=f"Epoch {epoch + 1}/{EPOCHS}"):
            optimizer.zero_grad()
            loss = criterion(model(x), y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        print(f"Epoch {epoch + 1} loss: {total_loss / len(train_loader):.4f}")

    val_metrics = evaluate(model, val_loader)
    test_metrics = evaluate(model, test_loader)
    print(f"Val: {val_metrics}")
    print(f"Test: {test_metrics}")

    torch.save(model.state_dict(), artifacts_dir / "model.pt")
    with (artifacts_dir / "vocab.pkl").open("wb") as f:
        pickle.dump(vocab, f)

    metadata = {
        "version": "1.0.0",
        "seed": SEED,
        "max_len": MAX_LEN,
        "embedding_dim": EMBEDDING_DIM,
        "hidden_dim": HIDDEN_DIM,
        "num_layers": NUM_LAYERS,
        "dropout": DROPOUT,
        "vocab_size": len(vocab),
        "val_metrics": val_metrics,
        "test_metrics": test_metrics,
    }
    with (artifacts_dir / "training_metadata.json").open("w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Artifacts written to {artifacts_dir}")


if __name__ == "__main__":
    main()
