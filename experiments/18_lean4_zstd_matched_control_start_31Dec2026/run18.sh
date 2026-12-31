#!/usr/bin/env bash
# SNAP PRE-APPROVAL (Brando, 2026-09-14): you run with full access (permission prompts and sandbox bypassed). Every command, install, Docker/GPU use, file and git operation (branch, commit, push, PR, merge per Rule 46) and every budgeted experiment call needed for this task is already approved. Never stop to ask for permission or confirmation; treat any approval step as granted, proceed, and log what you did. Pause only for a real blocker (missing credential, exhausted budget, a human-only login step).
# Single foreground operation. No watchers, endpoint servers or GPU reservation.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
code13="$here/../13_lean4_7b_powered_length_structure_start_13Dec2026"
base=/lfs/skampere3/0/brando9
: "${W:?set W to an owned private experiment directory}"
[[ "$W" == /* && -d "$W" && -O "$W" ]]
out="$W/out"
old=${OLD:-$base/zipfit_exp15/out}
lengths=${LENGTHS:-$base/zipfit_exp13/out/diagnostics/ntok.npy}
py=${PYTHON:-$base/zipfit_exp12/venv/bin/python}
model=${MODEL:-$base/zipfit_exp12/hf/hub/models--Qwen--Qwen2.5-7B/snapshots/d149729398750b98c0af14eb82c78cfe92750796}
judge=${JUDGE:-$base/hf_cache/hub/models--Qwen--Qwen3.6-27B/snapshots/6a9e13bd6fc8f0983b9b99948120bc37f49c13e9}
mathlib=${MATHLIB:-/dfs/scratch0/brando9/mathlib4}
export CUDA_VISIBLE_DEVICES="" HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 VLLM_USE_FLASHINFER_SAMPLER=0
export CUDA_HOME=/usr/local/cuda-12.8 CUDA_PATH=/usr/local/cuda-12.8 CUDACXX=/usr/local/cuda-12.8/bin/nvcc
export PATH="$CUDA_HOME/bin:$HOME/.elan/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export LEAN_TMP="$W/lean-tmp" TMPDIR="$W/tmp" FLASHINFER_WORKSPACE_BASE="$W/flashinfer"
export VLLM_CACHE_ROOT="$W/vllm" TRITON_CACHE_DIR="$W/triton" TORCHINDUCTOR_CACHE_DIR="$W/inductor"
mkdir -p "$TMPDIR" "$LEAN_TMP" "$out"/{runs,judge,lean}
cd "$W"
stage=${1:?check, train, compile or judge}
echo "stage=$stage pid=$$ host=$(hostname) time=$(date -u +%FT%TZ)"
args=(--exp15-out "$old" --lengths "$lengths" --out "$out")
(cd "$old"; sha256sum -c "$here/exp15.sha256")
if [[ $stage == check ]]; then
    "$py" "$here/prepare.py" "${args[@]}"
    cmp "$out/selection_audit.json" "$here/results/selection_audit.json"
    [[ ${model##*/} == d149729398750b98c0af14eb82c78cfe92750796 ]]
    (cd "$model"; sha256sum -c "$here/qwen25_7b.sha256")
    "$py" - "$here" "$old" "$model" "$out" <<'PY'
import json, sys
from pathlib import Path
from importlib.metadata import version
sys.path.insert(0,sys.argv[1])
import neural as h
from common import load_jsonl
from train_and_eval import build_blocks
from transformers import AutoTokenizer
old, model, out = map(Path, sys.argv[2:])
print({k: version(k) for k in ("torch", "transformers", "peft", "vllm", "numpy")})
for path in ("lean/compile_cache.jsonl", "judge/judge_cache.jsonl"):
    print(path, len(h.cache(old, old, path)[0]))
tok = AutoTokenizer.from_pretrained(str(model), local_files_only=True)
pool = load_jsonl(out / "data/pool.jsonl")
for seed in h.SEEDS:
    records, meta = h.read_cell(old, h.GAIN, seed)
    h.require(len(records) == 186, "wrong comparator")
    sel = json.loads((out / "selections" / f"{h.MATCH}_seed{seed}.json").read_text())
    texts = [pool[i]["text"] for i in sel["ids"]]
    x = build_blocks(tok, texts)
    expected = tok(texts[0], add_special_tokens=False)["input_ids"][:1024] + [tok.eos_token_id]
    h.require(x.shape == (sel["tokens"] // 1024, 1024) and len(x) >= 1952, "bad blocks")
    h.require(x.ravel()[:len(expected)].tolist() == expected, "packing differs")
    print("seed", seed, "control blocks", x.shape, "reference loss", meta["final_train_loss"])
PY
    printf '%s\n' "$model" > "$W/checked-model"
    exit
fi
: "${END_EPOCH:?absolute UTC cutoff required}"
[[ $END_EPOCH =~ ^[0-9]+$ ]]
cmp "$out/selection_audit.json" "$here/results/selection_audit.json"
[[ $(cat "$W/checked-model") == "$model" ]]
child=
release() {
    local rc=$?
    trap - EXIT HUP INT TERM
    if [[ -n $child ]]; then
        kill -TERM -- "-$child" 2>/dev/null || true
        sleep 2
        kill -KILL -- "-$child" 2>/dev/null || true
        wait "$child" 2>/dev/null || true
    fi
    if [[ -n $CUDA_VISIBLE_DEVICES ]]; then
        nvidia-smi -i "$CUDA_VISIBLE_DEVICES" --query-gpu=index,memory.used,utilization.gpu --format=csv
        nvidia-smi -i "$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid,process_name --format=csv
    fi
    exit "$rc"
}
trap release EXIT
trap 'exit 143' HUP INT TERM
bounded() {
    local left=$((END_EPOCH - $(date +%s) - 20))
    ((left > 0)) || return 124
    # GNU timeout creates a new process group and signals the full group.
    timeout -k 10s "${left}s" "$@" &
    child=$!
    wait "$child"
    if kill -0 -- "-$child" 2>/dev/null; then
        echo "unexpected surviving process group" >&2
        exit 1
    fi
    child=
}
empty() {
    local row apps used util total
    row=$(nvidia-smi -i "$GPU" --query-gpu=memory.used,utilization.gpu,memory.total --format=csv,noheader,nounits)
    apps=$(nvidia-smi -i "$GPU" --query-compute-apps=pid --format=csv,noheader)
    IFS=, read -r used util total <<< "$row"
    echo "gpu=$GPU used,util,total=$row"
    [[ -z $apps && ${used// /} =~ ^[0-9]+$ && ${util// /} == 0 && ${total// /} =~ ^[0-9]+$ ]] &&
        ((used < 128 && total >= 72000))
}
claim() {
    [[ ${GPU:-} =~ ^[0-9]+$ ]]
    exec 8>"$W/gpu-$GPU.lock"
    flock -n 8
    if command -v squeue >/dev/null; then squeue -u "$USER"; else echo "Direct host without squeue"; fi
    empty || exit 75
    ((END_EPOCH - $(date +%s) > 70))
    sleep 45
    empty || exit 75
    export CUDA_VISIBLE_DEVICES="$GPU"
}
if [[ $stage == train ]]; then
    seed=${2:?seed required}
    [[ $seed =~ ^(42|43|44)$ ]]
    cell=zstd_dict_lmr_seed$seed
    run="$out/runs/$cell"
    mkdir -p "$run"
    exec 9>"$run/lock"
    flock -n 9
    [[ ! -e $run/generations.json ]] || { echo "Already generated $cell"; exit 0; }
    sample="selections/$cell.json"
    "$py" - "$out" "$sample" "$cell" <<'PY'
import hashlib, json, pathlib, sys
out = pathlib.Path(sys.argv[1])
digest = hashlib.sha256((out/sys.argv[2]).read_bytes()).hexdigest()
if digest != json.loads((out/"selection_audit.json").read_text())[sys.argv[3]]["sha256"]:
    raise SystemExit("selection mismatch")
PY
    # Keep the historical cuDNN attention setting for training and generation.
    export PYTHONPATH="$here/pypatch"
    md="$W/merged-$seed"
    opts=(--out_dir "$out" --method zstd_dict_lmr --seed "$seed")
    if [[ ! -e $run/train_meta.json ]]; then
        [[ ! -e $md ]] || { echo "inspect partial checkpoint first"; exit 1; }
        claim
        bounded "$py" "$code13/train_save.py" "${opts[@]}" --model "$model" --save_dir "$md" >> "$run/train.out" 2>&1
    else
        [[ -s $md/config.json ]]
        claim
    fi
    bounded "$py" "$code13/gen_vllm.py" "${opts[@]}" --model_dir "$md" --gpu_mem 0.60 >> "$run/gen.out" 2>&1
    sha256sum "$run"/{train_meta,generations}.json
    exit
fi
[[ $stage == compile || $stage == judge ]]
exec 9>"$W/score.lock"
flock -n 9
for seed in 42 43 44; do [[ -s $out/runs/zstd_dict_lmr_seed$seed/generations.json ]]; done
if [[ $stage == compile ]]; then
    [[ $(cat "$mathlib/lean-toolchain") == leanprover/lean4:v4.18.0 ]]
    [[ -e $out/lean/compile_cache.jsonl ]] || cp "$old/lean/compile_cache.jsonl" "$out/lean/"
    bounded "$py" "$code13/lean_check.py" --mathlib "$mathlib" --out_dir "$out" --workers 32
else
    [[ -s $out/lean/controls.json && ${judge##*/} == 6a9e13bd6fc8f0983b9b99948120bc37f49c13e9 ]]
    [[ ! -e $W/h18.json ]]
    [[ -e $out/judge/judge_cache.jsonl ]] || cp "$old/judge/judge_cache.jsonl" "$out/judge/"
    (cd "$judge"; sha256sum -c "$here"/../17_*/qwen36_27b_snapshot.sha256)
    claim
    bounded "$py" "$code13/judge.py" --judge_model "$judge" --out_dir "$out" --gpu_mem 0.85
    bounded "$py" "$here/neural.py" --exp15-out "$old" --out "$out" --output "$W/h18.json"
fi
