"""Local multilingual sentence embeddings (ONNX, no PyTorch).

Model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (Apache-2.0), its ONNX export, pinned to
one revision. `download()` fetches it once into ERI_MODELS (default data/models, gitignored); after that
nothing goes over the network. Embeddings are mean-pooled over tokens and L2-normalised, as the model's
sentence-transformers config does.

ERI_EMBED_VARIANT picks the file: `full` (default, onnx/model.onnx, about 470 MB, the one the published numbers
were measured with) or `int8` (onnx/model_quint8_avx2.onnx, about 120 MB, the model's own 8-bit export from the
same revision, small enough for a small server). Both use the same thresholds, so measure `int8` with
`python -m eval.run_claims_eval` before relying on it.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

MODEL_REPO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODEL_REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
VARIANTS = {"full": "onnx/model.onnx", "int8": "onnx/model_quint8_avx2.onnx"}
TOKENIZER = "tokenizer.json"
MAX_TOKENS = 128


def variant() -> str:
    v = os.getenv("ERI_EMBED_VARIANT", "full").strip().lower() or "full"
    if v not in VARIANTS:
        raise ValueError(f"ERI_EMBED_VARIANT must be one of {', '.join(VARIANTS)}, not {v!r}")
    return v


def model_files(v: str | None = None) -> tuple[str, str]:
    return VARIANTS[v or variant()], TOKENIZER


def model_dir() -> Path:
    return Path(os.getenv("ERI_MODELS", "data/models")) / MODEL_REPO.split("/")[-1]


def is_downloaded(path: Path | None = None, v: str | None = None) -> bool:
    path = path or model_dir()
    return all((path / f).is_file() for f in model_files(v))


def download(path: Path | None = None, v: str | None = None) -> Path:
    """One-time download (about 470 MB full, 120 MB int8). The only network call this package makes."""
    from huggingface_hub import hf_hub_download

    path = path or model_dir()
    for f in model_files(v):
        hf_hub_download(MODEL_REPO, f, revision=MODEL_REVISION, local_dir=path)
    return path


def load_tokenizer(file: Path):
    """The model's tokenizer, cut to MAX_TOKENS and padded per batch."""
    from tokenizers import Tokenizer

    tok = Tokenizer.from_file(str(file))
    tok.enable_truncation(MAX_TOKENS)
    tok.enable_padding()
    return tok


class OnnxEmbedder:
    def __init__(self, path: Path | None = None, v: str | None = None):
        import onnxruntime as ort

        path = path or model_dir()
        v = v or variant()
        # The name keys the cache of known-claim embeddings, so the two variants never share one.
        self.name = "paraphrase-multilingual-MiniLM-L12-v2 (ONNX)" + ("" if v == "full" else f" [{v}]")
        if not is_downloaded(path, v):
            raise FileNotFoundError(f"embedding model ({v}) not found in {path} (run: python -m eri.claims download)")
        self.tok = load_tokenizer(path / TOKENIZER)
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        self.session = ort.InferenceSession(str(path / VARIANTS[v]), opts,
                                            providers=["CPUExecutionProvider"])
        self._inputs = {i.name for i in self.session.get_inputs()}

    def encode(self, texts: list[str], batch: int = 64) -> np.ndarray:
        out = []
        for i in range(0, len(texts), batch):
            enc = self.tok.encode_batch(texts[i:i + batch])
            ids = np.array([e.ids for e in enc], dtype=np.int64)
            mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
            feed = {"input_ids": ids, "attention_mask": mask}
            if "token_type_ids" in self._inputs:
                feed["token_type_ids"] = np.zeros_like(ids)
            tokens = self.session.run(None, feed)[0]                      # (batch, seq, dim)
            m = mask[..., None].astype(np.float32)
            pooled = (tokens * m).sum(1) / np.clip(m.sum(1), 1e-9, None)
            out.append(pooled)
        vecs = np.vstack(out) if out else np.zeros((0, 384), np.float32)
        return vecs / np.clip(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12, None)
