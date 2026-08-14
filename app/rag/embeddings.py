"""
BGE-M3 embedding functions. 

Three implementations of embed_texts(), all with the same signatureL 
    embed_texts(texts: list[str]) -> list[list[float]]

    - sequential: single process, batched, CPU
    - multiprocessing: multiple CPU processes, each with its own model 
    - gpu: single process, batched, forces CUDA

Choose one at ingest time via CLI flag. Same output shape from all three

Study Notes: 
    - Batching (batch_size=32) is table stakes - enabled in every variant
    - Multiprocessing dodges the GIL for CPU-bound works, but pays for it in per-worker model load (~2GB RAM) and IPC overhead
    - GPU dominates because embedding is one big matrix multiplication
"""

from __future__ import annotations

import os 
from multiprocessing import Pool, cpu_count

from sentence_transformers import SentenceTransformer

DEFAULT_MODEL = "BAAI/bge-m3"

CPU_BATCH_SIZE = 32
GPU_BATCH_SIZE = 64

# ==============================================
# VARIANT 1: Sequential (Baseline)
# ==============================================

_sequential_model: SentenceTransformer | None = None

def _get_sequential_model(model_name: str, device:str ) -> SentenceTransformer: 
    """
    Lazily load the model once, reuse it across calls. 

    Loading BGE-M3 takes ~5-10 seconds. We cache it as a module-level global so repeated calls to embed_texts_sequential() 
    dont repay that call
    
    """
    global _sequential_model
    if _sequential_model is None: 
        print(f"[sequential] loading {model_name} on {device}...")
        _sequential_model = SentenceTransformer(model_name, device=device)
        print(f"[sequential] model ready")
    return _sequential_model

def embed_texts_sequential(
        texts: list[str], 
        model_name: str = DEFAULT_MODEL,
        device: str = "cpu",
        batch_size: int = CPU_BATCH_SIZE, 
) -> list[list[float]]: 
    """
    Baseline: One process, batched encoding. 

    Even though this is a "sequential", batching happens INSIDE model.encode()
    at batch_size chunks per forward pass. 
    """
    model = _get_sequential_model(model_name, device)
    vectors = model.encode(
        texts, 
        batch_size=batch_size, 
        show_progress_bar=True, 
        convert_to_numpy=True, 
        normalize_embeddings=True,   # cosine similarity works cleaner on normalized vectors 
    )
    return vectors.tolist()

# ===============================================
# Variant 2: Multiprocessing (Study exercise)
# ===============================================

# Global in each WORKER process. Set once by _init_worker
# _worker_model: SentenceTransformer | None = None

# def _init_worker(model_name:str) -> None: 
#     """
#     Runs ONCE when each worker process starts.

#     Critical details: Without this initializer, each task would re-load the 2GB model. 
#     With it, each worker loads the model exactly once and reuses it for every it gets. 
    
#     This trick is what makes multiprocessing worthwhile for ML workloads
#     """

#     global _worker_model
#     pid = os.getpid()
#     print(f"[worker {pid}] loading {model_name}...")
#     _worker_model = SentenceTransformer(model_name, device="cpu")
#     print(f"[worker {pid}] ready")

# def _embed_batch_in_worker(texts: list[str]) -> list[list[float]]: 
#     """
#     Runs inside a worker process. Uses that worker's loaded model
#     """
#     assert _worker_model is not None, "worker not installed"
#     vectors = _worker_model.encode(
#         texts, 
#         batch_size=CPU_BATCH_SIZE, 
#         show_progress_bar=False, 
#         convert_to_numpy=True,
#         normalize_embeddings=True,
#     )
#     return vectors.tolist()

# def embed_text_multiprocessing(
#         texts: list[str], 
#         model_name: str = DEFAULT_MODEL, 
#         num_workers: int | None = None, 
#         chunk_size: int = 64, 
# ) -> list[list[float]]: 
#     """
#     Multiple CPU processes, each with its own model

#     Args: 
#         texts: all chunks to embed
#         num_workers: parallel processes. Defaults to min(4, cpu_count - 1)
#                      to leave one core for the OS and cap RAM (~8 GB total for 4 BGE-M3 workers)
#         chunk_sizes: chunks per worker task. Larger = less IPC overhead but coarser parallel

#     Study Notes: expected speedup with 4 workers is 2-3x, not 4x. 
#     The gap is from process startup (~5s per worker) and IPC
#     """

#     if num_workers is None: 
#         num_workers = min(4, max(1, cpu_count() - 1))

#     # Divide the total work into chunks that workers will process
#     # imap preserves order - important because we return vectors in the
#     # same order as input texts so the caller can zip them back together

#     batches = [texts[i: i + chunk_size] for i in range(0, len(texts), chunk_size)]

#     print(
#         f"[multiprocessing] {len(texts)} texts across {num_workers} workers"
#         f"in {len(batches)} batches of ~{chunk_size}"
#     )

#     with Pool(
#         processes=num_workers, 
#         initializer=_init_worker, 
#         initargs=(model_name,),
#     ) as pool: 
#         batch_results = list(pool.imap(_embed_batch_in_worker, batches))

#     # Flatten: list[list[vector]] -> list[vector]
#     all_vectors: list[list[float]] = []
#     for br in batch_results:
#         all_vectors.extend(br)

#     return all_vectors


# # ==============================================
# # VARIANT 3: GPU
# # ==============================================

# def embed_texts_gpu(
#         texts: list[str], 
#         model_name: str = DEFAULT_MODEL,
#         batch_size: int = GPU_BATCH_SIZE,
# ) -> list[list[float]]: 
#     """
#     Single process, CUDA. Requires an NVIDIA-GPU + CUDA enabled torch.

#     Larger batch_size than CPU variants because GPU memory bandwidth
#     handles bigger matrix multiplications efficiently. 

#     Study Notes: GPU wins by 10-20x because embedding is fundamentally one big dense matmul, 
#     which is exactly what GPUs are built for. 
#     Multiprocessing can't compare - need N GPUs to do parallelizing 
#     """
#     import torch

#     if not torch.cuda.is_available(): 
#         raise RuntimeError(
#             "CUDA is not available. Ensure NVIDIA drivers + CUDA-enabled"
#             "PyTorch are installed. Run this variant OUTSIDE Docker (natively"
#             "on Windows) unless you have set up NVIDIA Container Toolkit"
#         )
#     device = "cuda"
#     print(f"[gpu] loading {model_name} on {device}")
#     print(f"[gpu] using {torch.cuda.get_device_name(0)}")
#     model = SentenceTransformer(model_name, device=device)

#     vectors = model.encode(
#         texts, 
#         batch_size=batch_size, 
#         show_progress_bar=True, 
#         convert_to_numpy=True, 
#         normalize_embeddings=True,
#     )
#     return vectors.tolist()

# ====================================================
# Dispatcher (used by run_ingest.py -- mode flag)
# ====================================================

Mode = "str" # "sequential" | "multiprocessing" | "gpu"

def embed_texts(texts: list[str], mode: Mode = "sequential") -> list[list[float]]: 
    """Dispatch to the requested variant. All three have the same signature"""
    if mode == "sequential": 
        return embed_texts_sequential(texts)
    # if mode == "multiprocessing": 
    #     return embed_text_multiprocessing(texts)
    # if mode == "gpu": 
    #     return embed_texts_gpu(texts)
    raise ValueError(f"Unknown embeddings mode: {mode!r}")