"""Where the neural models (embedding model, cross-encoder) run.

Default: the GPU if PyTorch can see one (CUDA build + NVIDIA card), otherwise the CPU.
Force a choice in .env with SHOPSENSE_DEVICE=cpu or SHOPSENSE_DEVICE=cuda.
The app and the evaluation give the same rankings on both; only the speed differs.
"""
from __future__ import annotations

import os


def pick_device() -> str:
    forced = os.getenv("SHOPSENSE_DEVICE", "").strip().lower()
    if forced:
        return forced
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except ImportError:
        return "cpu"
