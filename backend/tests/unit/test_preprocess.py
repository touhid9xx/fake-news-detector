"""Pure function tests for application/preprocess.py."""

from application.preprocess import (
    PAD_IDX,
    UNK_IDX,
    build_vocab,
    encode,
    tokenize,
)


def test_tokenize_lowercases_and_splits() -> None:
    assert tokenize("Hello, World!") == ["hello", "world"]


def test_tokenize_empty_returns_empty() -> None:
    assert tokenize("") == []


def test_build_vocab_includes_special_tokens() -> None:
    vocab = build_vocab(["apple banana apple"], max_size=10, min_freq=1)
    assert vocab["<pad>"] == PAD_IDX
    assert vocab["<unk>"] == UNK_IDX
    assert "apple" in vocab


def test_build_vocab_respects_min_freq() -> None:
    vocab = build_vocab(["apple apple banana"], max_size=10, min_freq=2)
    assert "apple" in vocab
    assert "banana" not in vocab


def test_encode_pads_short_sequence() -> None:
    vocab = {"<pad>": 0, "<unk>": 1, "hello": 2}
    ids = encode("hello", vocab, max_len=5)
    assert len(ids) == 5
    assert ids[0] == 2
    assert ids[1:] == [PAD_IDX] * 4


def test_encode_truncates_long_sequence() -> None:
    vocab = {"<pad>": 0, "<unk>": 1, "a": 2}
    ids = encode("a a a a a a", vocab, max_len=3)
    assert len(ids) == 3
    assert ids == [2, 2, 2]


def test_encode_unknown_word_uses_unk() -> None:
    vocab = {"<pad>": 0, "<unk>": 1}
    ids = encode("zzz", vocab, max_len=2)
    assert ids[0] == UNK_IDX
