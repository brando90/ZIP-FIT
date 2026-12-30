import importlib
import json
import sys
import warnings

import pytest

import zip_fit
import zip_fit.zipfit as zipfit_module
from zip_fit import (
    ZIPFIT,
    build_target_zdict,
    compute_zdict_gain,
    compute_zipfit_alignment,
)


PYTHON_SAMPLE_A = (
    "def merge_sort(items):\n"
    "    if len(items) <= 1:\n"
    "        return items\n"
    "    mid = len(items) // 2\n"
    "    left = merge_sort(items[:mid])\n"
    "    right = merge_sort(items[mid:])\n"
    "    return left + right\n"
)

PYTHON_SAMPLE_B = (
    "def quick_sort(items):\n"
    "    if len(items) <= 1:\n"
    "        return items\n"
    "    pivot = items[len(items) // 2]\n"
    "    left = [x for x in items if x < pivot]\n"
    "    mid = [x for x in items if x == pivot]\n"
    "    right = [x for x in items if x > pivot]\n"
    "    return quick_sort(left) + mid + quick_sort(right)\n"
)

PROSE_SAMPLE = (
    "The Mediterranean coastline features rocky cliffs, olive groves, and warm "
    "summer breezes blowing gently across ancient harbor towns at sunset."
)


def test_gzip_default_alignment_ordering():
    identical = compute_zipfit_alignment(
        [PYTHON_SAMPLE_A], [PYTHON_SAMPLE_A], compression_algorithm="gzip"
    )
    aligned = compute_zipfit_alignment(
        [PYTHON_SAMPLE_B], [PYTHON_SAMPLE_A], compression_algorithm="gzip"
    )
    misaligned = compute_zipfit_alignment(
        [PROSE_SAMPLE], [PYTHON_SAMPLE_A], compression_algorithm="gzip"
    )
    assert identical > aligned > misaligned
    assert 0.0 < misaligned < 1.0
    assert 0.0 < identical <= 1.0


def test_gzip_explicit_levels_and_level_zero_warning():
    with pytest.warns(UserWarning, match="compress_level=0 disables compression"):
        compute_zipfit_alignment(
            [PYTHON_SAMPLE_A],
            [PYTHON_SAMPLE_B],
            compression_algorithm="gzip",
            compress_level=0,
        )

    for level in (1, 6):
        aligned = compute_zipfit_alignment(
            [PYTHON_SAMPLE_B],
            [PYTHON_SAMPLE_A],
            compression_algorithm="gzip",
            compress_level=level,
        )
        misaligned = compute_zipfit_alignment(
            [PROSE_SAMPLE],
            [PYTHON_SAMPLE_A],
            compression_algorithm="gzip",
            compress_level=level,
        )
        assert aligned > misaligned


def test_empty_inputs_return_zero():
    assert compute_zipfit_alignment([], [PYTHON_SAMPLE_A]) == 0.0
    assert compute_zipfit_alignment([PYTHON_SAMPLE_A], []) == 0.0
    assert compute_zipfit_alignment([], []) == 0.0


@pytest.mark.parametrize("algorithm", ["lz4", "lz4_block", "lzma"])
def test_builtin_and_core_algorithms(algorithm):
    identical = compute_zipfit_alignment(
        [PYTHON_SAMPLE_A], [PYTHON_SAMPLE_A], compression_algorithm=algorithm
    )
    aligned = compute_zipfit_alignment(
        [PYTHON_SAMPLE_B], [PYTHON_SAMPLE_A], compression_algorithm=algorithm
    )
    misaligned = compute_zipfit_alignment(
        [PROSE_SAMPLE], [PYTHON_SAMPLE_A], compression_algorithm=algorithm
    )
    assert identical > aligned > misaligned


def test_optional_brotli_if_installed():
    try:
        importlib.import_module("brotli")
    except ImportError:
        pytest.skip("brotli not installed or incompatible in this environment")
    aligned = compute_zipfit_alignment(
        [PYTHON_SAMPLE_B], [PYTHON_SAMPLE_A], compression_algorithm="brotli"
    )
    misaligned = compute_zipfit_alignment(
        [PROSE_SAMPLE], [PYTHON_SAMPLE_A], compression_algorithm="brotli"
    )
    assert aligned > misaligned


def test_optional_zstd_if_installed():
    try:
        importlib.import_module("zstandard")
    except ImportError:
        pytest.skip("zstandard not installed or incompatible in this environment")
    aligned = compute_zipfit_alignment(
        [PYTHON_SAMPLE_B], [PYTHON_SAMPLE_A], compression_algorithm="zstd"
    )
    misaligned = compute_zipfit_alignment(
        [PROSE_SAMPLE], [PYTHON_SAMPLE_A], compression_algorithm="zstd"
    )
    assert aligned > misaligned


def test_unsupported_algorithm_raises_value_error():
    with pytest.raises(ValueError, match="Unsupported compression algorithm"):
        ZIPFIT(None, None, k=1, compression_algorithm="unknown_algo")


def test_zdict_rejected_as_ncd_algorithm():
    with pytest.raises(ValueError, match="scoring_mode='zdict'"):
        ZIPFIT(None, None, k=1, compression_algorithm="zdict")
    with pytest.raises(ValueError, match="scoring_mode='zdict'"):
        compute_zipfit_alignment([PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B], compression_algorithm="zdict")


def test_missing_optional_backend_raises_clear_importerror(monkeypatch):
    monkeypatch.setitem(sys.modules, "zstandard", None)
    with pytest.raises(ImportError, match=r"zip-fit\[compression\]"):
        compute_zipfit_alignment(
            [PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B], compression_algorithm="zstd"
        )

    monkeypatch.setitem(sys.modules, "brotli", None)
    with pytest.raises(ImportError, match=r"zip-fit\[compression\]"):
        compute_zipfit_alignment(
            [PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B], compression_algorithm="brotli"
        )


def test_cache_eviction_and_zero_cache():
    zf = ZIPFIT(None, None, k=1, compression_algorithm="gzip", cache_size=2)
    zf.compress("alpha")
    zf.compress("beta")
    assert len(zf.compress_cache) == 2
    zf.compress("gamma")
    assert len(zf.compress_cache) == 2
    assert "gamma" in zf.compress_cache

    zf_nocache = ZIPFIT(None, None, k=1, compression_algorithm="gzip", cache_size=0)
    assert zf_nocache.compress("alpha") > 0
    assert zf_nocache.compress_cache == {}


def test_immutable_config_and_cache_invalidation_guard():
    zf = ZIPFIT(None, None, k=1, compression_algorithm="gzip", compress_level=1)
    size_gzip = zf.compress(PYTHON_SAMPLE_A * 4)

    with pytest.raises(AttributeError):
        zf.compression_algorithm = "lz4"  # type: ignore[misc]
    with pytest.raises(AttributeError):
        zf.compress_level = 9  # type: ignore[misc]
    with pytest.raises(AttributeError):
        zf.scoring_mode = "zdict"  # type: ignore[misc]

    # Defense-in-depth: even if private attribute is forced, cache invalidates instead of serving stale sizes
    zf._compression_algorithm = "lz4"
    zf._compress_level = 0
    size_lz4 = zf.compress(PYTHON_SAMPLE_A * 4)
    assert size_lz4 != size_gzip


def test_ncd_and_similarity():
    zf = ZIPFIT(None, None, k=1, compression_algorithm="gzip")
    assert zf.normalized_compression_distance(0, 0, 0) == 0.0
    assert zf.normalized_compression_distance(10, 20, 20) == pytest.approx(0.5)
    c1 = zf.compress(PYTHON_SAMPLE_A)
    c2 = zf.compress(PYTHON_SAMPLE_B)
    idx, sim = zf.similarity((PYTHON_SAMPLE_A, PYTHON_SAMPLE_B, c1, c2, 3))
    assert idx == 3
    assert 0.0 < sim < 1.0


def test_load_jsonl_fail_fast_and_preserves_existing_output(tmp_path):
    jsonl_file = tmp_path / "data.jsonl"
    jsonl_file.write_text(
        json.dumps({"text": "first"}) + "\n\n" + json.dumps({"text": "second"}) + "\n",
        encoding="utf-8",
    )
    zf = ZIPFIT(None, None, k=1)
    assert zf.load_jsonl(str(jsonl_file)) == ["first", "second"]
    assert zf.load_and_process_datasets(str(jsonl_file), None, None) == [
        "first",
        "second",
    ]

    with pytest.raises(FileNotFoundError):
        zf.load_jsonl(str(tmp_path / "missing.jsonl"))

    bad_json = tmp_path / "bad.jsonl"
    bad_json.write_text("{not valid json}\n", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError, match="Line 1"):
        zf.load_jsonl(str(bad_json))

    # Ensure a failing run() never overwrites a pre-existing output file with empty data
    existing_out = tmp_path / "existing_out.jsonl"
    sentinel = json.dumps({"text": "keep_me"}) + "\n"
    existing_out.write_text(sentinel, encoding="utf-8")
    zf_bad_run = ZIPFIT(
        source_dataset=str(tmp_path / "missing_source.jsonl"),
        target_dataset=str(jsonl_file),
        k=1,
        output_file=str(existing_out),
    )
    with pytest.raises(FileNotFoundError):
        zf_bad_run.run()
    assert existing_out.read_text(encoding="utf-8") == sentinel

    with pytest.raises(ValueError, match="Invalid input"):
        zf.load_and_process_datasets("not_a_jsonl.txt", None, None)


def test_rank_sequences_empty_and_k_zero():
    zf = ZIPFIT(None, None, k=2, compression_algorithm="gzip")
    assert zf.rank_sequences_by_alignment([], [PYTHON_SAMPLE_A]) == []
    assert zf.rank_sequences_by_alignment([PYTHON_SAMPLE_A], []) == []

    zf_zero = ZIPFIT(None, None, k=0, compression_algorithm="gzip")
    assert zf_zero.rank_sequences_by_alignment([PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B]) == []


def test_run_end_to_end_jsonl_and_local_closures(tmp_path):
    source_path = tmp_path / "source.jsonl"
    target_path = tmp_path / "target.jsonl"
    out_path = tmp_path / "out.jsonl"

    source_texts = [PROSE_SAMPLE, PYTHON_SAMPLE_B]
    target_texts = [PYTHON_SAMPLE_A]

    source_path.write_text(
        "".join(json.dumps({"text": t}) + "\n" for t in source_texts), encoding="utf-8"
    )
    target_path.write_text(
        "".join(json.dumps({"text": t}) + "\n" for t in target_texts), encoding="utf-8"
    )

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        zf = ZIPFIT(
            source_dataset=str(source_path),
            target_dataset=str(target_path),
            k=1,
            output_file=str(out_path),
            compression_algorithm="gzip",
        )
        zf.run()

    selected = [
        json.loads(line)["text"]
        for line in out_path.read_text(encoding="utf-8").splitlines()
    ]
    assert selected == [PYTHON_SAMPLE_B]

    # Verify local unpicklable closures for load_fn/parse_fn do not break macOS spawn Pool
    closure_out = tmp_path / "closure_out.jsonl"

    def local_load(items):
        return [{"body": s} for s in items]

    def local_parse(ex):
        return ex["body"]

    zf_closure = ZIPFIT(
        source_dataset=source_texts,
        target_dataset=target_texts,
        k=1,
        source_load_fn=local_load,
        source_parse_fn=local_parse,
        target_load_fn=local_load,
        target_parse_fn=local_parse,
        output_file=str(closure_out),
        compression_algorithm="lz4",
    )
    zf_closure.run()
    closure_selected = [
        json.loads(line)["text"]
        for line in closure_out.read_text(encoding="utf-8").splitlines()
    ]
    assert closure_selected == [PYTHON_SAMPLE_B]


def test_example2_demo_runs():
    from pathlib import Path

    repo_root = str(Path(__file__).resolve().parent.parent)
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
    example2 = pytest.importorskip("example2")
    scores = example2.run_examples()
    assert scores["identical"] > scores["aligned"] > scores["misaligned"]
    assert scores["lz4_aligned"] > 0.0
    assert zipfit_module._DEFAULT_COMPRESS_LEVELS["gzip"] == 1


def test_edge_cases_validation_and_pathlike(tmp_path):
    jsonl_file = tmp_path / "pathlike.jsonl"
    jsonl_file.write_text(json.dumps({"text": "hello"}) + "\n", encoding="utf-8")
    zf = ZIPFIT(None, None, k=1)

    assert zf.load_and_process_datasets(jsonl_file, None, None) == ["hello"]

    with pytest.raises(ValueError, match="Invalid input"):
        zf.load_and_process_datasets(["hello"], None, None)

    with pytest.raises(ValueError, match="Both load_fn and parse_fn"):
        zf.load_and_process_datasets(str(jsonl_file), lambda p: ["x"], None)
    with pytest.raises(ValueError, match="Both load_fn and parse_fn"):
        zf.load_and_process_datasets(str(jsonl_file), None, lambda x: x)

    with pytest.raises(TypeError, match="compress_level must be an int"):
        ZIPFIT(None, None, k=1, compression_algorithm="gzip", compress_level=False)
    with pytest.raises(ValueError, match="gzip compress_level must be in 0..9"):
        ZIPFIT(None, None, k=1, compression_algorithm="gzip", compress_level=10)


def test_deterministic_tie_breaking_in_ranking():
    zf = ZIPFIT(None, None, k=2, compression_algorithm="gzip")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        zf_tie = ZIPFIT(None, None, k=1, compression_algorithm="gzip", compress_level=0)
    candidates = ["aaaa_first_candidate", "bbbb_equal_candidate"]
    targets = ["target_reference_1", "target_reference_2", "target_reference_3"]
    first_picks = [
        zf_tie.rank_sequences_by_alignment(candidates, targets)[0][0] for _ in range(2)
    ]
    assert first_picks == ["aaaa_first_candidate", "aaaa_first_candidate"]

    dup_ranked = zf.rank_sequences_by_alignment(
        [PYTHON_SAMPLE_B, PYTHON_SAMPLE_B], [PYTHON_SAMPLE_A, PROSE_SAMPLE]
    )
    assert dup_ranked[0][1] == dup_ranked[1][1]


def test_setup_py_and_pyproject_parity():
    import ast
    from pathlib import Path
    from setuptools import find_namespace_packages
    from setuptools.config.pyprojecttoml import read_configuration

    repo_root = Path(__file__).resolve().parent.parent
    if not (repo_root / "pyproject.toml").is_file() or not (repo_root / "setup.py").is_file():
        pytest.skip("pyproject.toml / setup.py only present in repo or sdist root")
    pyproject = read_configuration(str(repo_root / "pyproject.toml"))
    project = pyproject["project"]

    setup_tree = ast.parse((repo_root / "setup.py").read_text(encoding="utf-8"))
    setup_call = next(
        node
        for node in ast.walk(setup_tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "setup"
    )
    setup_kwargs = {kw.arg: kw.value for kw in setup_call.keywords if kw.arg}

    assert ast.literal_eval(setup_kwargs["version"]) == project["version"]
    assert zip_fit.__version__ == project["version"]
    assert ast.literal_eval(setup_kwargs["install_requires"]) == project["dependencies"]
    assert (
        ast.literal_eval(setup_kwargs["extras_require"])
        == project["optional-dependencies"]
    )
    assert ast.literal_eval(setup_kwargs["classifiers"]) == project["classifiers"]
    assert ast.literal_eval(setup_kwargs["project_urls"]) == project["urls"]
    assert ast.literal_eval(setup_kwargs["keywords"]) == project["keywords"]
    assert ast.literal_eval(setup_kwargs["python_requires"]) == project["requires-python"]

    assert set(pyproject["tool"]["setuptools"]["packages"]) == set(
        find_namespace_packages(
            where=str(repo_root),
            include=["zip_fit*"],
            exclude=["*.tests", "*.tests.*", "tests", "tests.*"],
        )
    )


def test_compress_level_bounds_and_zstd_validation(monkeypatch):
    import types

    for algo, bad_levels in [
        ("lz4", (-1, 17)),
        ("lz4_block", (-1, 13)),
        ("lzma", (-1, 10)),
    ]:
        for level in bad_levels:
            with pytest.raises(ValueError, match=f"{algo} compress_level must be in"):
                ZIPFIT(None, None, k=1, compression_algorithm=algo, compress_level=level)

    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lz4", compress_level=0) > 0.0
    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lz4", compress_level=16) > 0.0
    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lz4_block", compress_level=0) > 0.0
    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lz4_block", compress_level=9) > 0.0
    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lzma", compress_level=0) > 0.0
    assert compute_zipfit_alignment(["a" * 30], ["a" * 30], compression_algorithm="lzma", compress_level=9) > 0.0

    try:
        importlib.import_module("brotli")
    except ImportError:
        pass
    else:
        for level in (-1, 12):
            with pytest.raises(ValueError, match="brotli compress_level must be in"):
                ZIPFIT(None, None, k=1, compression_algorithm="brotli", compress_level=level)

    class _FakeZstdCompressor:
        def __init__(self, level=1):
            self.level = level

        def compress(self, data):
            return data

    fake_zstd = types.SimpleNamespace(ZstdCompressor=_FakeZstdCompressor)
    monkeypatch.setitem(sys.modules, "zstandard", fake_zstd)
    with pytest.raises(ValueError, match="zstd compress_level must be in"):
        ZIPFIT(None, None, k=1, compression_algorithm="zstd", compress_level=23)


def test_init_validation_and_cache_resize():
    with pytest.raises(ValueError, match="k must be non-negative"):
        ZIPFIT(None, None, k=-1)
    with pytest.raises(TypeError, match="k must be an int"):
        ZIPFIT(None, None, k=True)
    with pytest.raises(TypeError, match="k must be an int"):
        ZIPFIT(None, None, k=1.5)
    with pytest.raises(TypeError, match="cache_size must be an int"):
        ZIPFIT(None, None, k=1, cache_size=False)
    with pytest.raises(TypeError, match="cache_size must be an int"):
        ZIPFIT(None, None, k=1, cache_size=None)
    with pytest.raises(ValueError, match="Both load_fn and parse_fn"):
        ZIPFIT("s.jsonl", "t.jsonl", k=1, source_load_fn=lambda x: [])
    with pytest.raises(ValueError, match="Both load_fn and parse_fn"):
        ZIPFIT("s.jsonl", "t.jsonl", k=1, target_parse_fn=lambda x: "")

    zf_one = ZIPFIT(None, None, k=1, compression_algorithm="gzip", cache_size=1)
    zf_one.compress("alpha")
    zf_one.compress("beta")
    assert list(zf_one.compress_cache) == ["beta"]

    zf_shrink = ZIPFIT(None, None, k=1, compression_algorithm="gzip", cache_size=5)
    for item in ("a", "b", "c", "d"):
        zf_shrink.compress(item)
    zf_shrink.cache_size = 2
    assert len(zf_shrink.compress_cache) == 2
    zf_shrink.compress("e")
    assert len(zf_shrink.compress_cache) <= 2
    assert "e" in zf_shrink.compress_cache

    zf_shrink.cache_size = 0
    assert zf_shrink.compress_cache == {}


def test_load_jsonl_schema_and_midfile_decode_error(tmp_path):
    zf = ZIPFIT(None, None, k=1)

    non_dict = tmp_path / "non_dict.jsonl"
    non_dict.write_text("[1, 2, 3]\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid JSONL record on line 1"):
        zf.load_jsonl(non_dict)

    missing_key = tmp_path / "missing_key.jsonl"
    missing_key.write_text(json.dumps({"body": "x"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid JSONL record on line 1"):
        zf.load_jsonl(missing_key)

    non_str_text = tmp_path / "non_str.jsonl"
    non_str_text.write_text(json.dumps({"text": 123}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid JSONL record on line 1"):
        zf.load_jsonl(non_str_text)

    mid_bad = tmp_path / "mid_bad.jsonl"
    mid_bad.write_text(json.dumps({"text": "ok"}) + "\n{bad\n", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError, match="Line 2"):
        zf.load_jsonl(mid_bad)


def test_empty_and_whitespace_guard():
    for algo in ("gzip", "lz4", "lz4_block", "lzma"):
        assert compute_zipfit_alignment([""], [""], compression_algorithm=algo) == pytest.approx(1.0)
        assert compute_zipfit_alignment([""], ["hello"], compression_algorithm=algo) == 0.0
        assert compute_zipfit_alignment(["hello"], [""], compression_algorithm=algo) == 0.0
        assert compute_zipfit_alignment(["   "], ["   "], compression_algorithm=algo) > 0.0

    # Default filter_empty=True strips empty/whitespace records from selection completely
    zf_filtered = ZIPFIT(None, None, k=5, compression_algorithm="gzip")
    ranked = zf_filtered.rank_sequences_by_alignment(
        ["", "   ", "\n\t", PYTHON_SAMPLE_B], ["hello"]
    )
    assert len(ranked) == 1
    assert ranked[0][0] == PYTHON_SAMPLE_B

    # Even with filter_empty=False, "" scores 0.0 against non-empty targets (no 0.80 gzip-1 header artifact)
    zf_unfiltered = ZIPFIT(
        None, None, k=5, compression_algorithm="gzip", filter_empty=False
    )
    ranked_unfiltered = zf_unfiltered.rank_sequences_by_alignment(
        ["", PYTHON_SAMPLE_B], ["def short_target(x): return x + 1"]
    )
    assert ranked_unfiltered[0][0] == PYTHON_SAMPLE_B
    assert dict(ranked_unfiltered)[""] == 0.0


def test_lz4_block_and_zdict_cross_length_domain_separation():
    targets = [
        "theorem ring_comm_add (R : Type*) [CommRing R] (a b : R) : a + b = b + a := by ring",
        "theorem nat_le_succ_step (n m : Nat) (h : n ≤ m) : n ≤ Nat.succ m := Nat.le_step h",
        "theorem finset_sum_empty_zero (α : Type*) (s : Finset α) (h : s = ∅) : ∑ x ∈ s, (0 : Int) = 0 := by simp [h]",
        "theorem subgroup_inv_mem_iff (G : Type*) [Group G] (H : Subgroup G) (g : G) : g⁻¹ ∈ H ↔ g ∈ H := H.inv_mem_iff",
        "theorem continuous_comp_map (X Y Z : Type*) [TopologicalSpace X] [TopologicalSpace Y] [TopologicalSpace Z] (f : X → Y) (g : Y → Z) (hf : Continuous f) (hg : Continuous g) : Continuous (g ∘ f) := hg.comp hf",
    ]
    distinct_theorems = [
        "theorem prime_dvd_mul_left (p a b : Nat) (hp : Nat.Prime p) (h : p ∣ a * b) : p ∣ a ∨ p ∣ b := hp.dvd_mul.mp h",
        "theorem real_sq_nonneg_bound (x y : Real) : 0 ≤ (x - y) ^ 2 := sq_nonneg (x - y)",
        "theorem list_length_append_eq (α : Type*) (xs ys : List α) : (xs ++ ys).length = xs.length + ys.length := List.length_append xs ys",
        "theorem linear_map_ker_zero (K V W : Type*) [Field K] [AddCommGroup V] [Module K V] [AddCommGroup W] [Module K W] (T : V →ₗ[K] W) : (0 : V) ∈ LinearMap.ker T := T.map_zero",
        "theorem metric_dist_triangle_ineq (M : Type*) [MetricSpace M] (x y z : M) : dist x z ≤ dist x y + dist y z := dist_triangle x y z",
        "theorem zmod_val_lt_modulus (n : Nat) [NeZero n] (a : ZMod n) : a.val < n := a.val_lt",
        "theorem ideal_quotient_mk_surj (R : Type*) [CommRing R] (I : Ideal R) : Function.Surjective (Ideal.Quotient.mk I) := Ideal.Quotient.mk_surjective",
        "theorem polynomial_eval_add_hom (R : Type*) [CommSemiring R] (p q : Polynomial R) (x : R) : (p + q).eval x = p.eval x + q.eval x := Polynomial.eval_add",
        "theorem filter_tendsto_const_nhds (X Y : Type*) [TopologicalSpace Y] (c : Y) (l : Filter X) : Filter.Tendsto (fun _ => c) l (nhds c) := tendsto_const_nhds",
        "theorem matrix_transpose_involutive (m n R : Type*) (A : Matrix m n R) : Aᵀᵀ = A := Matrix.transpose_transpose A",
        "theorem equiv_symm_apply_eq (α β : Type*) (e : α ≃ β) (x : α) : e.symm (e x) = x := e.symm_apply_apply x",
        "theorem set_inter_subset_left_mem (α : Type*) (A B : Set α) (x : α) (hx : x ∈ A ∩ B) : x ∈ A := hx.1",
        "theorem order_iso_monotone_map (α β : Type*) [Preorder α] [Preorder β] (f : α ≃o β) : Monotone f := f.monotone",
        "theorem complex_norm_sq_eq_abs (z : Complex) : Complex.normSq z = z.re * z.re + z.im * z.im := rfl",
        "theorem measure_empty_set_zero (Ω : Type*) [MeasurableSpace Ω] (μ : MeasureTheory.Measure Ω) : μ ∅ = 0 := MeasureTheory.measure_empty",
    ]
    long_lean = "\n".join(distinct_theorems)
    short_prose = PROSE_SAMPLE

    # Framed gzip-1 suffers header+length collapse (short prose outscores 15-theorem Lean doc)
    framed_scores = dict(
        ZIPFIT(None, None, k=2, compression_algorithm="gzip").rank_sequences_by_alignment(
            [long_lean, short_prose], targets
        )
    )
    assert framed_scores[short_prose] > framed_scores[long_lean]

    # Headerless lz4_block restores domain ordering across length tiers
    block_ranked = ZIPFIT(
        None, None, k=2, compression_algorithm="lz4_block"
    ).rank_sequences_by_alignment([short_prose, long_lean], targets)
    assert block_ranked[0][0] == long_lean
    assert block_ranked[0][1] > block_ranked[1][1]

    # O(N) zdict gain also ranks long_lean above off-domain short_prose (which scores <= 0)
    zdict_scores = compute_zdict_gain([long_lean, short_prose], targets, max_workers=1)
    assert zdict_scores[0] > 0.0
    assert zdict_scores[0] > zdict_scores[1]

    zf_zdict = ZIPFIT(None, None, k=1, scoring_mode="zdict", max_workers=1)
    zdict_ranked = zf_zdict.rank_sequences_by_alignment([short_prose, long_lean], targets)
    assert zdict_ranked == [(long_lean, pytest.approx(zdict_scores[0]))]


def test_zdict_dictionary_truncation_and_validation():
    t1 = "alpha_" * 4000  # 24,000 B
    t2 = "omega_" * 3000  # 18,000 B
    d = build_target_zdict([t1, t2], max_dict_bytes=32768)
    assert len(d) == 32768
    assert d.endswith(t2.encode("utf-8"))

    assert build_target_zdict(["", "   "]) == b""
    assert compute_zdict_gain(["", PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B])[0] == 0.0
    assert compute_zdict_gain([PYTHON_SAMPLE_A], ["", "   "]) == [0.0]

    with pytest.raises(ValueError, match="zdict compress_level must be in 1..9"):
        compute_zdict_gain([PYTHON_SAMPLE_A], [PYTHON_SAMPLE_B], compress_level=0)
    with pytest.raises(ValueError, match="max_dict_bytes must be <= 32768"):
        build_target_zdict([PYTHON_SAMPLE_A], max_dict_bytes=40000)


def test_max_workers_token_budget_and_include_scores(tmp_path):
    src = tmp_path / "src.jsonl"
    tgt = tmp_path / "tgt.jsonl"
    out = tmp_path / "out.jsonl"
    candidates = [PROSE_SAMPLE, PYTHON_SAMPLE_B, PYTHON_SAMPLE_A]
    src.write_text("".join(json.dumps({"text": c}) + "\n" for c in candidates), encoding="utf-8")
    tgt.write_text(json.dumps({"text": PYTHON_SAMPLE_A}) + "\n", encoding="utf-8")

    # Token budget admitting only the top-1 Python function (~32 whitespace tokens)
    zf = ZIPFIT(
        source_dataset=src,
        target_dataset=tgt,
        k=3,
        output_file=out,
        scoring_mode="zdict",
        max_workers=1,
        token_budget=45,
        include_scores=True,
    )
    zf.run()
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    assert rows[0]["id"] == 2
    assert rows[0]["text"] == PYTHON_SAMPLE_A
    assert isinstance(rows[0]["score"], float) and rows[0]["score"] > 0.0


def test_lazy_import_without_optional_deps():
    import subprocess

    script = "\n".join([
        "import sys",
        "for m in ('zstandard', 'brotli', 'datasets', 'torch', 'transformers'):",
        "    sys.modules[m] = None",
        "import zip_fit",
        "score = zip_fit.compute_zipfit_alignment(['def f(): pass'], ['def g(): pass'], compression_algorithm='gzip')",
        "assert 0.0 <= score <= 1.0",
        "gain = zip_fit.compute_zdict_gain(['def f(): return 1'], ['def g(): return 1'])[0]",
        "assert isinstance(gain, float)",
    ])
    proc = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr


def test_post_qa_zdict_mode_guards_utf8_line_numbers_and_multiprocess_pools(tmp_path, monkeypatch):
    import os

    # 1. scoring_mode='zdict' rejects incompatible explicit NCD compression_algorithm values (e.g., 'zstd')
    for bad_algo in ("zstd", "gzip", "lz4", "lz4_block", "brotli", "lzma"):
        with pytest.raises(ValueError, match="incompatible with compression_algorithm"):
            ZIPFIT(None, None, k=1, compression_algorithm=bad_algo, scoring_mode="zdict")

    zf_zd = ZIPFIT(None, None, k=2, scoring_mode="zdict")
    assert zf_zd.compression_algorithm == "zdict"
    with pytest.raises(ValueError, match="scoring_mode='ncd'"):
        zf_zd.precompute_gzip_sizes(["hello"])
    with pytest.raises(ValueError, match="scoring_mode='ncd'"):
        zf_zd.similarity(("a", "b", 1, 1, 0))

    # 2. compute_zdict_gain validates targets/max_dict_bytes even on empty candidates, and filters whitespace candidates
    with pytest.raises(ValueError, match="max_dict_bytes"):
        compute_zdict_gain([], [PYTHON_SAMPLE_A], max_dict_bytes=40000)
    with pytest.raises(TypeError, match="target must be a str"):
        compute_zdict_gain([], [123])  # type: ignore[list-item]
    assert compute_zdict_gain(["   ", "\n\t"], [PYTHON_SAMPLE_A], filter_empty=True) == [0.0, 0.0]

    # 3. load_jsonl reports physical 1-indexed line numbers on both mid-file JSON errors (.lineno) and invalid UTF-8
    bad_mid = tmp_path / "bad_mid.jsonl"
    bad_mid.write_text(
        json.dumps({"text": "line1"}) + "\n\n\n{broken_line_4\n",
        encoding="utf-8",
    )
    with pytest.raises(json.JSONDecodeError) as exc_info:
        zf_zd.load_jsonl(bad_mid)
    assert exc_info.value.lineno == 4
    assert "Line 4" in str(exc_info.value)

    bad_utf8 = tmp_path / "bad_utf8.jsonl"
    bad_utf8.write_bytes(
        (json.dumps({"text": "ok1"}) + "\n" + json.dumps({"text": "ok2"}) + "\n").encode("utf-8")
        + b"\xff\xfe\xfd\n"
    )
    with pytest.raises(UnicodeDecodeError, match="Line 3"):
        zf_zd.load_jsonl(bad_utf8)

    # 4. Mid-write atomic replacement failure in run() cleans temp file and preserves sentinel output
    src_f = tmp_path / "src_atomic.jsonl"
    tgt_f = tmp_path / "tgt_atomic.jsonl"
    out_f = tmp_path / "out_atomic.jsonl"
    src_f.write_text(json.dumps({"text": PYTHON_SAMPLE_B}) + "\n", encoding="utf-8")
    tgt_f.write_text(json.dumps({"text": PYTHON_SAMPLE_A}) + "\n", encoding="utf-8")
    sentinel = json.dumps({"text": "original_preserved"}) + "\n"
    out_f.write_text(sentinel, encoding="utf-8")

    def boom_replace(_src, _dst):
        raise OSError("simulated os.replace failure")

    monkeypatch.setattr(os, "replace", boom_replace)
    zf_atomic = ZIPFIT(str(src_f), str(tgt_f), k=1, output_file=str(out_f), max_workers=1)
    with pytest.raises(OSError, match="simulated os.replace failure"):
        zf_atomic.run()
    assert out_f.read_text(encoding="utf-8") == sentinel
    assert [p.name for p in tmp_path.iterdir() if p.name.endswith(".tmp")] == []
    monkeypatch.undo()

    # 5. Exercise real multiprocessing Pool paths above all 3 thresholds (>=64 precompute, >=128 pairs, >=256 zdict)
    big_cands = [f"def fn_{i}(x): return x + {i}" for i in range(260)]
    big_tgts = [PYTHON_SAMPLE_A, PYTHON_SAMPLE_B]  # 260 * 2 = 520 pairs >= 128; 260 >= 64
    zf_mp_ncd = ZIPFIT(None, None, k=5, compression_algorithm="lz4_block", max_workers=2)
    zf_sp_ncd = ZIPFIT(None, None, k=5, compression_algorithm="lz4_block", max_workers=1)
    assert zf_mp_ncd.rank_sequences_by_alignment(big_cands, big_tgts) == zf_sp_ncd.rank_sequences_by_alignment(
        big_cands, big_tgts
    )

    mp_zd = compute_zdict_gain(big_cands, big_tgts, max_workers=2)
    sp_zd = compute_zdict_gain(big_cands, big_tgts, max_workers=1)
    assert mp_zd == pytest.approx(sp_zd)
