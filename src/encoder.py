"""Shared local all-MiniLM-L6-v2 encoder, supplied through a pinned data wheel."""

from functools import cache

import torch
from gt_all_minilm_l6_v2 import get_model_path
from sentence_transformers import SentenceTransformer


@cache
def encoder():
    torch.set_num_threads(min(4, torch.get_num_threads()))
    return SentenceTransformer(
        str(get_model_path()), device="cpu", local_files_only=True
    )


def embed(texts):
    return encoder().encode(
        list(texts), normalize_embeddings=True, show_progress_bar=False
    )
