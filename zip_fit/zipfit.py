"""ZIP-FIT: Embedding-Free Data Selection via Compression-Based Alignment."""

import gzip
import importlib
import json
import lzma
from multiprocessing import Pool, cpu_count
import os
from pathlib import Path
import tempfile
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
import warnings
import zlib

import lz4.block
import lz4.frame
import numpy as np

SUPPORTED_ALGORITHMS = ("gzip", "lz4", "lz4_block", "zstd", "brotli", "lzma")
SUPPORTED_SCORING_MODES = ("ncd", "zdict")
MAX_ZLIB_DICT_BYTES = 32768

_DEFAULT_COMPRESS_LEVELS: Dict[str, Optional[int]] = {
    "gzip": 1,
    "lz4": 0,
    "lz4_block": 0,
    "zstd": 1,
    "brotli": None,
    "lzma": None,
}
_COMPRESS_LEVEL_BOUNDS: Dict[str, Tuple[int, int]] = {
    "gzip": (0, 9),
    "lz4": (0, 16),
    "lz4_block": (0, 12),
    "zstd": (-131072, 22),
    "brotli": (0, 11),
    "lzma": (0, 9),
}
_ZDICT_LEVEL_BOUNDS: Tuple[int, int] = (1, 9)
_OPTIONAL_MODULES: Dict[str, str] = {
    "zstd": "zstandard",
    "brotli": "brotli",
}


def _import_optional(module_name: str, algorithm: str) -> Any:
    try:
        return importlib.import_module(module_name)
    except ImportError as exc:
        raise ImportError(
            f"{module_name} is required for compression_algorithm='{algorithm}'. "
            "Install it with `pip install zip-fit[compression]`."
        ) from exc


def _compress_brotli(encoded: bytes, level: Optional[int]) -> bytes:
    brotli = _import_optional("brotli", "brotli")
    return (
        brotli.compress(encoded)
        if level is None
        else brotli.compress(encoded, quality=level)
    )


def _compress_lzma(encoded: bytes, level: Optional[int]) -> bytes:
    return (
        lzma.compress(encoded)
        if level is None
        else lzma.compress(encoded, preset=level)
    )


def _compress_lz4_block(encoded: bytes, level: Optional[int]) -> bytes:
    if not level:
        return lz4.block.compress(encoded, mode="default", store_size=False)
    return lz4.block.compress(
        encoded, mode="high_compression", compression=level, store_size=False
    )


_COMPRESSORS: Dict[str, Callable[[bytes, Optional[int]], bytes]] = {
    "gzip": lambda encoded, level: gzip.compress(encoded, compresslevel=level),
    "lz4": lambda encoded, level: lz4.frame.compress(encoded, compression_level=level),
    "lz4_block": _compress_lz4_block,
    "zstd": lambda encoded, level: _import_optional("zstandard", "zstd")
    .ZstdCompressor(level=level)
    .compress(encoded),
    "brotli": _compress_brotli,
    "lzma": _compress_lzma,
}


def _validate_int(
    name: str,
    value: Any,
    *,
    non_negative: bool = False,
    positive: bool = False,
) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an int, got {type(value).__name__}")
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    if non_negative and value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    return value


def _validate_bool(name: str, value: Any) -> bool:
    if not isinstance(value, bool):
        raise TypeError(f"{name} must be a bool, got {type(value).__name__}")
    return value


def _validate_str(name: str, value: Any) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a str, got {type(value).__name__}")
    return value


def _parse_jsonl_text(line: str, line_num: int) -> str:
    try:
        record = json.loads(line)
    except json.JSONDecodeError as exc:
        wrapped = json.JSONDecodeError(
            f"Line {line_num}: {exc.msg}", exc.doc, exc.pos
        )
        wrapped.lineno = line_num
        raise wrapped from exc
    if not isinstance(record, dict) or not isinstance(record.get("text"), str):
        raise ValueError(
            f"Invalid JSONL record on line {line_num}: "
            "expected a JSON object with a string 'text' key."
        )
    return record["text"]


def _resolve_compress_level(
    compression_algorithm: str, compress_level: Optional[int]
) -> Optional[int]:
    if compression_algorithm == "zdict":
        raise ValueError(
            "zdict is an asymmetric O(N) target-dictionary gain score, not a pairwise "
            "NCD compressor; pass scoring_mode='zdict' on ZIPFIT or call "
            "compute_zdict_gain(...)."
        )
    if compression_algorithm not in SUPPORTED_ALGORITHMS:
        raise ValueError(f"Unsupported compression algorithm: {compression_algorithm}")
    if compression_algorithm in _OPTIONAL_MODULES:
        _import_optional(
            _OPTIONAL_MODULES[compression_algorithm], compression_algorithm
        )
    if compress_level is None:
        return _DEFAULT_COMPRESS_LEVELS[compression_algorithm]
    if isinstance(compress_level, bool) or not isinstance(compress_level, int):
        raise TypeError(
            f"compress_level must be an int or None, got {type(compress_level).__name__}"
        )
    lo, hi = _COMPRESS_LEVEL_BOUNDS[compression_algorithm]
    if not lo <= compress_level <= hi:
        raise ValueError(
            f"{compression_algorithm} compress_level must be in {lo}..{hi}, got {compress_level}"
        )
    if compression_algorithm == "gzip" and compress_level == 0:
        warnings.warn(
            "gzip compress_level=0 disables compression (store mode); "
            "use compress_level>=1 (default 1) for meaningful alignment scores.",
            UserWarning,
            stacklevel=3,
        )
    return compress_level


def _resolve_zdict_level(compress_level: Optional[int]) -> int:
    if compress_level is None:
        return 1
    if isinstance(compress_level, bool) or not isinstance(compress_level, int):
        raise TypeError(
            f"compress_level must be an int or None, got {type(compress_level).__name__}"
        )
    lo, hi = _ZDICT_LEVEL_BOUNDS
    if not lo <= compress_level <= hi:
        raise ValueError(
            f"zdict compress_level must be in {lo}..{hi} (raw DEFLATE store level 0 "
            f"ignores dictionaries), got {compress_level}"
        )
    return compress_level


def _resolve_num_workers(max_workers: Optional[int]) -> int:
    if max_workers is None:
        return max(1, cpu_count())
    return _validate_int("max_workers", max_workers, positive=True)


def _compress_bytes(
    data: str, compression_algorithm: str, compress_level: Optional[int]
) -> int:
    _validate_str("data", data)
    compressor = _COMPRESSORS.get(compression_algorithm)
    if compressor is None:
        raise ValueError(f"Unsupported compression algorithm: {compression_algorithm}")
    level = (
        _DEFAULT_COMPRESS_LEVELS[compression_algorithm]
        if compress_level is None
        else compress_level
    )
    return len(compressor(data.encode("utf-8"), level))


def _pool_chunksize(total_items: int, num_workers: int, max_chunk: int = 2000) -> int:
    return max(1, min(max_chunk, total_items // max(1, num_workers * 4)))


def _compress_worker(args: Tuple[str, str, Optional[int]]) -> int:
    text, compression_algorithm, compress_level = args
    return _compress_bytes(text, compression_algorithm, compress_level)


def _similarity_worker(
    args: Tuple[str, str, int, int, int, str, Optional[int]],
) -> Tuple[int, float]:
    s1, s2, c1, c2, source_idx, compression_algorithm, compress_level = args
    if not s1 or not s2:
        return (source_idx, 1.0 if s1 == s2 else 0.0)
    c12 = _compress_bytes(s1 + s2, compression_algorithm, compress_level)
    return (source_idx, 1.0 - ZIPFIT.normalized_compression_distance(c1, c2, c12))


def _zdict_score_one(
    text: str, zdict_bytes: bytes, level: int, filter_empty: bool = True
) -> float:
    _validate_str("candidate", text)
    if (filter_empty and not text.strip()) or not text or not zdict_bytes:
        return 0.0
    xb = text.encode("utf-8")
    if not xb:
        return 0.0
    raw_obj = zlib.compressobj(level=level, wbits=-15)
    c_raw = len(raw_obj.compress(xb) + raw_obj.flush())
    dict_obj = zlib.compressobj(level=level, wbits=-15, zdict=zdict_bytes)
    c_dict = len(dict_obj.compress(xb) + dict_obj.flush())
    return (c_raw - c_dict) / len(xb)


def _zdict_worker(args: Tuple[str, bytes, int, bool]) -> float:
    text, zdict_bytes, level, filter_empty = args
    return _zdict_score_one(text, zdict_bytes, level, filter_empty)


def build_target_zdict(
    targets: Sequence[str],
    *,
    max_dict_bytes: int = MAX_ZLIB_DICT_BYTES,
    separator: str = "\n",
    filter_empty: bool = True,
) -> bytes:
    """Build a deterministic raw-DEFLATE target dictionary of up to ``max_dict_bytes``.

    Targets are validated as strings, optionally filtered to drop empty or
    whitespace-only entries, joined in order with ``separator``, encoded in
    UTF-8, and truncated from the left to keep the trailing ``max_dict_bytes``
    bytes (which receive highest LZ77 lookup priority in ``zlib``).
    """
    _validate_int("max_dict_bytes", max_dict_bytes, positive=True)
    if max_dict_bytes > MAX_ZLIB_DICT_BYTES:
        raise ValueError(
            f"max_dict_bytes must be <= {MAX_ZLIB_DICT_BYTES} (32 KiB DEFLATE window), "
            f"got {max_dict_bytes}"
        )
    _validate_str("separator", separator)
    _validate_bool("filter_empty", filter_empty)

    cleaned: List[str] = []
    for item in targets:
        _validate_str("target", item)
        if filter_empty and not item.strip():
            continue
        if not filter_empty and item == "":
            continue
        cleaned.append(item)
    if not cleaned:
        return b""

    joined = separator.join(cleaned).encode("utf-8")
    if len(joined) > max_dict_bytes:
        return joined[-max_dict_bytes:]
    return joined


def compute_zdict_gain(
    candidates: Sequence[str],
    targets: Sequence[str],
    *,
    compress_level: Optional[int] = None,
    max_dict_bytes: int = MAX_ZLIB_DICT_BYTES,
    separator: str = "\n",
    filter_empty: bool = True,
    max_workers: Optional[int] = None,
) -> List[float]:
    """Compute asymmetric O(N) per-byte target-dictionary compression gain.

    Unlike pairwise Normalized Compression Distance (``1 - NCD``), this score
    prebuilds a single raw-DEFLATE dictionary ``D_T`` from ``targets`` (up to
    ``max_dict_bytes``, default 32,768 bytes) and measures bytes saved per
    UTF-8 candidate byte: ``(C_raw(x) - C_{D_T}(x)) / |x|``. Scores can be
    negative when ``D_T`` increases Huffman code lengths on off-domain text;
    empty candidates or empty dictionaries return ``0.0``.
    """
    level = _resolve_zdict_level(compress_level)
    num_workers = _resolve_num_workers(max_workers)
    candidate_list = [_validate_str("candidate", c) for c in candidates]
    zdict_bytes = build_target_zdict(
        targets,
        max_dict_bytes=max_dict_bytes,
        separator=separator,
        filter_empty=filter_empty,
    )
    if not candidate_list:
        return []
    if not zdict_bytes:
        return [0.0] * len(candidate_list)

    if num_workers == 1 or len(candidate_list) < 256:
        return [
            _zdict_score_one(c, zdict_bytes, level, filter_empty)
            for c in candidate_list
        ]

    chunksize = _pool_chunksize(len(candidate_list), num_workers)
    worker_args = [(c, zdict_bytes, level, filter_empty) for c in candidate_list]
    with Pool(num_workers) as pool:
        return pool.map(_zdict_worker, worker_args, chunksize=chunksize)


class ZIPFIT:
    """Compression-based data selection framework.

    Supports two explicitly separated scoring modes:
    - ``scoring_mode='ncd'`` (default): ranks ``source_dataset`` by mean
      pairwise similarity ``1 - NCD(s, t)`` across ``target_dataset`` using
      ``compression_algorithm`` (``'lz4'``, ``'lz4_block'``, ``'gzip'``,
      ``'zstd'``, ``'brotli'``, or ``'lzma'``).
    - ``scoring_mode='zdict'``: scores ``source_dataset`` in O(N) time by
      asymmetric raw-DEFLATE target-dictionary per-byte compression gain
      ``(C_raw(s) - C_dict(s)) / |s|`` (followed by O(N log N) sorting).
    """

    def __init__(
        self,
        source_dataset: Any,
        target_dataset: Any,
        k: int,
        source_load_fn: Optional[Callable[[Any], List[Any]]] = None,
        source_parse_fn: Optional[Callable[[Any], str]] = None,
        target_load_fn: Optional[Callable[[Any], List[Any]]] = None,
        target_parse_fn: Optional[Callable[[Any], str]] = None,
        output_file: Union[str, os.PathLike] = "top_k_sequences.jsonl",
        compression_algorithm: Optional[str] = None,
        compress_level: Optional[int] = None,
        cache_size: int = 100000,
        *,
        scoring_mode: str = "ncd",
        max_dict_bytes: int = MAX_ZLIB_DICT_BYTES,
        filter_empty: bool = True,
        max_workers: Optional[int] = None,
        token_budget: Optional[int] = None,
        tokenizer_fn: Optional[Callable[[str], int]] = None,
        include_scores: bool = False,
    ):
        if (source_load_fn is None) != (source_parse_fn is None) or (
            target_load_fn is None
        ) != (target_parse_fn is None):
            raise ValueError(
                "Invalid input: Both load_fn and parse_fn must be provided together."
            )
        if scoring_mode not in SUPPORTED_SCORING_MODES:
            raise ValueError(
                f"scoring_mode must be one of {SUPPORTED_SCORING_MODES}, got {scoring_mode!r}"
            )
        _validate_int("max_dict_bytes", max_dict_bytes, positive=True)
        if max_dict_bytes > MAX_ZLIB_DICT_BYTES:
            raise ValueError(
                f"max_dict_bytes must be <= {MAX_ZLIB_DICT_BYTES}, got {max_dict_bytes}"
            )
        if max_workers is not None:
            _validate_int("max_workers", max_workers, positive=True)
        if token_budget is not None:
            _validate_int("token_budget", token_budget, positive=True)
        if tokenizer_fn is not None and not callable(tokenizer_fn):
            raise TypeError("tokenizer_fn must be callable when provided")

        self.source_dataset = source_dataset
        self.target_dataset = target_dataset
        self.source_load_fn = source_load_fn
        self.source_parse_fn = source_parse_fn
        self.target_load_fn = target_load_fn
        self.target_parse_fn = target_parse_fn
        self.output_file = output_file
        self.compress_cache: Dict[str, int] = {}
        self._cache_size = _validate_int("cache_size", cache_size)
        self.k = _validate_int("k", k, non_negative=True)

        self._scoring_mode = scoring_mode
        self._max_dict_bytes = max_dict_bytes
        self._filter_empty = _validate_bool("filter_empty", filter_empty)
        self._max_workers = max_workers
        self._token_budget = token_budget
        self._tokenizer_fn = tokenizer_fn
        self._include_scores = _validate_bool("include_scores", include_scores)

        if scoring_mode == "zdict":
            if compression_algorithm is not None and compression_algorithm != "zdict":
                raise ValueError(
                    "scoring_mode='zdict' uses stdlib zlib raw-DEFLATE target dictionaries "
                    f"and is incompatible with compression_algorithm={compression_algorithm!r}; "
                    "omit compression_algorithm or pass compression_algorithm='zdict'."
                )
            self._compression_algorithm = "zdict"
            self._compress_level: Optional[int] = _resolve_zdict_level(compress_level)
        else:
            resolved_algo = "lz4" if compression_algorithm is None else compression_algorithm
            _validate_str("compression_algorithm", resolved_algo)
            self._compression_algorithm = resolved_algo
            self._compress_level = _resolve_compress_level(
                resolved_algo, compress_level
            )
        self._cache_config: Tuple[str, Optional[int], str] = (
            self._compression_algorithm,
            self._compress_level,
            self._scoring_mode,
        )

    @property
    def compression_algorithm(self) -> str:
        """Configured compression backend (immutable after initialization)."""
        return self._compression_algorithm

    @property
    def compress_level(self) -> Optional[int]:
        """Resolved compression level (immutable after initialization)."""
        return self._compress_level

    @property
    def scoring_mode(self) -> str:
        """Configured scoring mode: ``'ncd'`` or ``'zdict'`` (immutable)."""
        return self._scoring_mode

    @property
    def max_dict_bytes(self) -> int:
        """Maximum raw-DEFLATE dictionary byte length in ``'zdict'`` mode."""
        return self._max_dict_bytes

    @property
    def filter_empty(self) -> bool:
        """Whether empty/whitespace-only records are filtered during selection."""
        return self._filter_empty

    @property
    def max_workers(self) -> Optional[int]:
        """Optional multiprocessing worker cap (``1`` runs serially in-process)."""
        return self._max_workers

    @property
    def token_budget(self) -> Optional[int]:
        """Optional cumulative token budget applied after top-k ranking.

        If the top-ranked item alone exceeds ``token_budget``, it is skipped so
        shorter subsequent items can fit; once at least one item is selected,
        accumulation stops at the first item that would exceed ``token_budget``.
        """
        return self._token_budget

    @property
    def include_scores(self) -> bool:
        """Whether ``run()`` writes ``id`` and ``score`` alongside ``text``."""
        return self._include_scores

    @property
    def cache_size(self) -> int:
        """Maximum number of cached single-string compressed byte sizes."""
        return self._cache_size

    @cache_size.setter
    def cache_size(self, value: int) -> None:
        validated = _validate_int("cache_size", value)
        self._cache_size = validated
        if validated <= 0:
            self.compress_cache.clear()
        elif len(self.compress_cache) > validated:
            excess = len(self.compress_cache) - validated
            for key in list(self.compress_cache)[:excess]:
                del self.compress_cache[key]

    def load_jsonl(self, file_path: Union[str, os.PathLike]) -> List[str]:
        """Load text strings from a JSONL file expecting a ``'text'`` key per line.

        Fails fast by propagating ``FileNotFoundError`` / ``OSError`` on
        unreadable paths and raising ``UnicodeDecodeError``, ``json.JSONDecodeError``
        (with ``.lineno`` set to the physical 1-indexed line), or ``ValueError``
        with the 1-indexed physical line number on malformed records.
        """
        records: List[str] = []
        with open(file_path, "rb") as f:
            for line_num, raw_line in enumerate(f, start=1):
                try:
                    line = raw_line.decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise UnicodeDecodeError(
                        exc.encoding,
                        exc.object,
                        exc.start,
                        exc.end,
                        f"Line {line_num}: {exc.reason}",
                    ) from exc
                if line.strip():
                    records.append(_parse_jsonl_text(line, line_num))
        return records

    def load_and_process_datasets(
        self,
        file_path: Any,
        load_fn: Optional[Callable],
        parse_fn: Optional[Callable],
    ) -> List[str]:
        """Load and parse a dataset using custom callables or a ``.jsonl`` path."""
        if (load_fn is None) != (parse_fn is None):
            raise ValueError(
                "Invalid input: Both load_fn and parse_fn must be provided together."
            )
        if load_fn is not None and parse_fn is not None:
            return [_validate_str("parsed_text", parse_fn(ex)) for ex in load_fn(file_path)]
        if isinstance(file_path, (str, os.PathLike)):
            path_str = os.fspath(file_path)
            if isinstance(path_str, str) and path_str.endswith(".jsonl"):
                return self.load_jsonl(path_str)
        raise ValueError(
            "Invalid input: Provide a JSONL file path or valid loading/parsing functions."
        )

    def compress(self, data: str) -> int:
        """Compress ``data`` and return its compressed byte length, using cache."""
        _validate_str("data", data)
        if self._scoring_mode == "zdict":
            raise ValueError(
                "ZIPFIT.compress() is only defined for scoring_mode='ncd'; "
                "use compute_zdict_gain() or rank_sequences_by_alignment() for 'zdict'."
            )
        current_config = (
            self._compression_algorithm,
            self._compress_level,
            self._scoring_mode,
        )
        if self._cache_config != current_config:
            self.compress_cache.clear()
            self._cache_config = current_config

        if self._cache_size > 0 and data in self.compress_cache:
            return self.compress_cache[data]

        compressed_size = _compress_bytes(
            data, self._compression_algorithm, self._compress_level
        )
        if self._cache_size <= 0:
            return compressed_size

        if len(self.compress_cache) >= self._cache_size:
            evict_count = max(
                len(self.compress_cache) - self._cache_size + 1,
                self._cache_size // 2,
            )
            for key in list(self.compress_cache)[:evict_count]:
                del self.compress_cache[key]
        self.compress_cache[data] = compressed_size
        return compressed_size

    @staticmethod
    def normalized_compression_distance(c1: int, c2: int, c12: int) -> float:
        """Compute Normalized Compression Distance from compressed lengths."""
        denom = max(c1, c2)
        if denom == 0:
            return 0.0
        return (c12 - min(c1, c2)) / denom

    def similarity(self, args: Tuple[str, str, int, int, int]) -> Tuple[int, float]:
        """Return ``(source_idx, 1 - NCD)`` for a single source/target pair."""
        if self._scoring_mode == "zdict":
            raise ValueError(
                "ZIPFIT.similarity() is only defined for scoring_mode='ncd'; "
                "use compute_zdict_gain() or rank_sequences_by_alignment() for 'zdict'."
            )
        s1, s2, c1, c2, source_idx = args
        _validate_str("source_text", s1)
        _validate_str("target_text", s2)
        if not s1 or not s2:
            return (source_idx, 1.0 if s1 == s2 else 0.0)
        c12 = self.compress(s1 + s2)
        return (source_idx, 1.0 - self.normalized_compression_distance(c1, c2, c12))

    def precompute_gzip_sizes(self, data: List[str]) -> List[int]:
        """Precompute compressed byte sizes for a list of strings."""
        if self._scoring_mode == "zdict":
            raise ValueError(
                "ZIPFIT.precompute_gzip_sizes() is only defined for scoring_mode='ncd'."
            )
        if not data:
            return []
        for item in data:
            _validate_str("text", item)
        num_workers = _resolve_num_workers(self._max_workers)
        if num_workers == 1 or len(data) < 64:
            return [
                _compress_bytes(text, self._compression_algorithm, self._compress_level)
                for text in data
            ]
        chunksize = _pool_chunksize(len(data), num_workers)
        worker_args = [
            (text, self._compression_algorithm, self._compress_level) for text in data
        ]
        with Pool(num_workers) as pool:
            return pool.map(_compress_worker, worker_args, chunksize=chunksize)

    def _apply_budget_and_top_k(
        self, ranked_items: List[Tuple[int, str, float]]
    ) -> List[Tuple[int, str, float]]:
        selected = ranked_items[: self.k]
        if self._token_budget is None:
            return selected
        tok_fn = self._tokenizer_fn or (lambda s: len(s.split()))
        budgeted: List[Tuple[int, str, float]] = []
        used_tokens = 0
        for orig_idx, text, score in selected:
            n_tok = _validate_int("token_count", tok_fn(text), non_negative=True)
            if used_tokens + n_tok > self._token_budget:
                if budgeted:
                    break
                continue
            budgeted.append((orig_idx, text, score))
            used_tokens += n_tok
        return budgeted

    def _rank_with_indices(
        self, source_data: Sequence[str], target_data: Sequence[str]
    ) -> List[Tuple[int, str, float]]:
        if not source_data or not target_data or self.k <= 0:
            return []

        filtered_sources: List[Tuple[int, str]] = []
        for orig_idx, text in enumerate(source_data):
            _validate_str("source_text", text)
            if self._filter_empty and not text.strip():
                continue
            filtered_sources.append((orig_idx, text))

        filtered_targets: List[str] = []
        for text in target_data:
            _validate_str("target_text", text)
            if self._filter_empty and not text.strip():
                continue
            filtered_targets.append(text)

        if not filtered_sources or not filtered_targets:
            return []

        if self._scoring_mode == "zdict":
            scores = compute_zdict_gain(
                [text for _, text in filtered_sources],
                filtered_targets,
                compress_level=self._compress_level,
                max_dict_bytes=self._max_dict_bytes,
                filter_empty=self._filter_empty,
                max_workers=self._max_workers,
            )
            ranked = sorted(
                [
                    (orig_idx, text, float(score))
                    for (orig_idx, text), score in zip(filtered_sources, scores)
                ],
                key=lambda x: x[2],
                reverse=True,
            )
            return self._apply_budget_and_top_k(ranked)

        source_texts = [text for _, text in filtered_sources]
        print("Precomputing compression sizes...")
        source_compressed = self.precompute_gzip_sizes(source_texts)
        target_compressed = self.precompute_gzip_sizes(filtered_targets)

        print("Computing similarities...")
        n_sources = len(source_texts)
        n_targets = len(filtered_targets)
        total_pairs = n_sources * n_targets
        num_workers = _resolve_num_workers(self._max_workers)
        score_sums = np.zeros(n_sources, dtype=np.float64)

        if num_workers == 1 or total_pairs < 128:
            for i, seq in enumerate(source_texts):
                c1 = source_compressed[i]
                row_sum = 0.0
                for j, ref in enumerate(filtered_targets):
                    if not seq or not ref:
                        row_sum += 1.0 if seq == ref else 0.0
                    else:
                        c12 = _compress_bytes(
                            seq + ref,
                            self._compression_algorithm,
                            self._compress_level,
                        )
                        row_sum += 1.0 - self.normalized_compression_distance(
                            c1, target_compressed[j], c12
                        )
                score_sums[i] = row_sum
        else:
            chunksize = _pool_chunksize(total_pairs, num_workers)
            args_iter = (
                (
                    seq,
                    ref,
                    source_compressed[i],
                    target_compressed[j],
                    i,
                    self._compression_algorithm,
                    self._compress_level,
                )
                for i, seq in enumerate(source_texts)
                for j, ref in enumerate(filtered_targets)
            )
            with Pool(num_workers) as pool:
                for source_idx, similarity in pool.imap(
                    _similarity_worker, args_iter, chunksize=chunksize
                ):
                    score_sums[source_idx] += similarity

        avg_similarities = [
            (
                filtered_sources[idx][0],
                filtered_sources[idx][1],
                float(score_sums[idx] / n_targets),
            )
            for idx in range(n_sources)
        ]
        ranked = sorted(avg_similarities, key=lambda x: x[2], reverse=True)
        return self._apply_budget_and_top_k(ranked)

    def rank_sequences_by_alignment(
        self, source_data: List[str], target_data: List[str]
    ) -> List[Tuple[str, float]]:
        """Rank source sequences by alignment to ``target_data`` and return top-k."""
        return [
            (text, score)
            for _orig_idx, text, score in self._rank_with_indices(
                source_data, target_data
            )
        ]

    def compute_zipfit_alignment(
        self, texts_a: List[str], texts_b: List[str]
    ) -> float:
        """Compute average pairwise compression-based similarity between two text sets."""
        if not texts_a or not texts_b:
            return 0.0
        for item in texts_a:
            _validate_str("text_a", item)
        for item in texts_b:
            _validate_str("text_b", item)

        if self._scoring_mode == "zdict":
            gains = compute_zdict_gain(
                texts_a,
                texts_b,
                compress_level=self._compress_level,
                max_dict_bytes=self._max_dict_bytes,
                filter_empty=self._filter_empty,
                max_workers=self._max_workers,
            )
            return float(np.mean(gains)) if gains else 0.0

        compressed_a = [self.compress(text) for text in texts_a]
        compressed_b = [self.compress(text) for text in texts_b]

        total_alignment = 0.0
        for i, text_a in enumerate(texts_a):
            for j, text_b in enumerate(texts_b):
                _, similarity = self.similarity(
                    (text_a, text_b, compressed_a[i], compressed_b[j], i)
                )
                total_alignment += similarity

        return total_alignment / (len(texts_a) * len(texts_b))

    def run(self) -> None:
        """Load datasets, rank sequences, and atomically write top-k to ``output_file``."""
        print("Loading datasets...")
        source_data = self.load_and_process_datasets(
            self.source_dataset, self.source_load_fn, self.source_parse_fn
        )
        target_data = self.load_and_process_datasets(
            self.target_dataset, self.target_load_fn, self.target_parse_fn
        )
        print(
            f"Loaded {len(source_data)} source sequences and {len(target_data)} target sequences"
        )

        top_k = self._rank_with_indices(source_data, target_data)

        out_path = Path(self.output_file)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Writing top {len(top_k)} sequences to {self.output_file}")
        fd, tmp_name = tempfile.mkstemp(
            prefix=f".{out_path.name}.", suffix=".tmp", dir=str(out_path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                for orig_idx, text, score in top_k:
                    if self._include_scores:
                        record: Dict[str, Any] = {
                            "id": orig_idx,
                            "text": text,
                            "score": score,
                        }
                    else:
                        record = {"text": text}
                    f.write(json.dumps(record) + "\n")
            os.replace(tmp_name, out_path)
        except BaseException:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
            raise
