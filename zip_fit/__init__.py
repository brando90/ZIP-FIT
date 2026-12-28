from typing import List, Optional

from .zipfit import (
    MAX_ZLIB_DICT_BYTES,
    SUPPORTED_ALGORITHMS,
    SUPPORTED_SCORING_MODES,
    ZIPFIT,
    build_target_zdict,
    compute_zdict_gain,
)

__version__ = "1.1.0"


def compute_zipfit_alignment(
    texts_a: List[str],
    texts_b: List[str],
    compression_algorithm: str = "gzip",
    compress_level: Optional[int] = None,
) -> float:
    """Compute the average compression-based alignment score between two text sets.

    Measures how well two collections of texts align using the ZIP-FIT
    Normalized Compression Distance (NCD) similarity metric (``1 - NCD``).
    Higher scores indicate stronger alignment.

    Args:
        texts_a: First collection of text strings.
        texts_b: Second collection of text strings.
        compression_algorithm: Compression backend to use
            (``'gzip'``, ``'lz4'``, ``'lz4_block'``, ``'zstd'``, ``'brotli'``,
            or ``'lzma'``). For asymmetric O(N) target-dictionary scoring, call
            ``compute_zdict_gain`` instead.
        compress_level: Optional compression level. Defaults to ``None``,
            which selects the algorithm's paper-aligned default (``1`` for
            ``gzip``/``zstd``, ``0`` for ``lz4``/``lz4_block``, library default
            for ``brotli``/``lzma``).

    Returns:
        Average alignment score (typically in ``[0, 1]``; ``0.0`` if either
        input collection is empty or compares an empty string against a
        non-empty string).
    """
    zipfit = ZIPFIT(
        None,
        None,
        k=1,
        compression_algorithm=compression_algorithm,
        compress_level=compress_level,
    )
    return zipfit.compute_zipfit_alignment(texts_a, texts_b)


__all__ = [
    "MAX_ZLIB_DICT_BYTES",
    "SUPPORTED_ALGORITHMS",
    "SUPPORTED_SCORING_MODES",
    "ZIPFIT",
    "__version__",
    "build_target_zdict",
    "compute_zdict_gain",
    "compute_zipfit_alignment",
]
