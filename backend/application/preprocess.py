"""Pure text preprocessing functions. No torch, no I/O."""

from __future__ import annotations

import re
from collections import Counter

PAD_TOKEN = "<pad>"
UNK_TOKEN = "<unk>"
PAD_IDX = 0
UNK_IDX = 1

_TOKEN_RE = re.compile(r"\b\w+\b", re.UNICODE)


def tokenize(text: str) -> list[str]:
    """Lowercase and split into word tokens."""
    return _TOKEN_RE.findall(text.lower())


def build_vocab(texts: list[str], max_size: int = 20000, min_freq: int = 2) -> dict[str, int]:
    """Build vocabulary from tokenized texts. Index 0=pad, 1=unk."""
    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(tokenize(text))

    vocab: dict[str, int] = {PAD_TOKEN: PAD_IDX, UNK_TOKEN: UNK_IDX}
    for word, freq in counter.most_common(max_size):
        if freq < min_freq:
            break
        if word not in vocab:
            vocab[word] = len(vocab)
    return vocab


def encode(text: str, vocab: dict[str, int], max_len: int = 500) -> list[int]:
    """Encode text to integer IDs, truncated/padded to max_len."""
    tokens = tokenize(text)
    ids = [vocab.get(tok, UNK_IDX) for tok in tokens[:max_len]]
    if len(ids) < max_len:
        ids.extend([PAD_IDX] * (max_len - len(ids)))
    return ids
