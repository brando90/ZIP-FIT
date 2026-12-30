#!/usr/bin/env python3
"""Experiment 17 (Part B — 24-Cell Cross-Domain Target-Dictionary & zip_fit v1.1.0 HumanEval Stress-Test):
Orchestrates 8 arms x 3 seeds [42, 43, 44] = 24 Qwen/Qwen2.5-1.5B cells on disjoint HumanEval-B (n=82)
across idle mercury2 RTX A4000 GPUs (strictly excluding GPU 0 and requiring >= 14,500 MiB free VRAM
before claiming any GPU, automatically scaling from GPUs 7..9 to GPUs 1..9 once Part A finishes).

Matches Experiment 11's train_and_eval.py protocol identically (SEQ=1024, LoRA r=64, alpha=128,
dropout=0.05, lr=2e-4, 122 steps = 1,998,848 tokens, n=20 samples at T=0.8, top_p=0.95, max_new=384)
with bs=4, ga=4 (bs*ga = 16, identical effective batch size) and model.config.use_cache=False during
gradient-checkpointed training on 16 GiB RTX A4000 GPUs.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
EXP11_DIR = REPO_ROOT / "experiments" / "11_tmlr_major_revision_phase1_start_29Nov2026"
sys.path.insert(0, str(EXP11_DIR))

ARMS = [
    "base",
    "random",
    "zipfit_gzip_l6",
    "zstd_dict_gain",
    "zstd_dict_lmr",
    "zstd_dict_lenstrat",
    "zlib_zdict_32k",
    "lz4_block_ncd",
]
SEEDS = [42, 43, 44]


def run_single_cell(out_dir: str, model_path: str, method: str, seed: int, bs: int = 4, ga: int = 4) -> None:
    import numpy as np
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import train_and_eval as te11

    run_dir = f"{out_dir}/runs/{method}_seed{seed}"
    os.makedirs(run_dir, exist_ok=True)
    res_path = f"{run_dir}/result.json"
    if os.path.exists(res_path):
        print(f"[cell] already done: {run_dir}", flush=True)
        return

    with open(f"{run_dir}/log.txt", "a", encoding="utf-8") as log:
        torch.manual_seed(seed)
        np.random.seed(seed)
        tok = AutoTokenizer.from_pretrained(model_path)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
        model = AutoModelForCausalLM.from_pretrained(model_path, dtype=dtype).to("cuda" if torch.cuda.is_available() else "cpu")
        budget_tokens = 2_000_000
        lr = 2e-4
        lora_r = 64
        n_samples = 20
        temperature = 0.8
        max_new_tokens = 384

        meta = {
            "method": method,
            "seed": seed,
            "model": "Qwen/Qwen2.5-1.5B",
            "model_local_path": model_path,
            "budget_tokens": budget_tokens,
            "seq": te11.SEQ,
            "bs": bs,
            "ga": ga,
            "lr": lr,
            "lora_r": lora_r,
            "n_samples": n_samples,
            "temperature": temperature,
            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
            "torch_version": torch.__version__,
            "harness": "Exp 11 train_and_eval.py protocol (bs=4, ga=4 = eff_bs 16 on RTX A4000, use_cache=False in train)",
        }
        t0 = time.time()
        if method != "base":
            from peft import LoraConfig, get_peft_model

            sf = te11.selection_file(out_dir, method, seed)
            sel = json.load(open(sf, encoding="utf-8"))
            pool = {d["id"]: d["text"] for d in te11.load_jsonl(f"{out_dir}/data/pool.jsonl")}
            blocks = te11.build_blocks(tok, [pool[i] for i in sel["ids"]])
            steps = budget_tokens // (te11.SEQ * bs * ga)
            assert steps == 122, f"Expected 122 steps, got {steps}"
            meta.update(
                {
                    "selection_file": os.path.basename(sf),
                    "n_docs": sel["n_docs"],
                    "selected_tokens": sel["tokens"],
                    "n_blocks": int(len(blocks)),
                    "steps": int(steps),
                    "trained_tokens": int(steps * te11.SEQ * bs * ga),
                }
            )
            model.config.use_cache = False
            model.gradient_checkpointing_enable()
            model.enable_input_require_grads()
            model = get_peft_model(
                model,
                LoraConfig(
                    r=lora_r,
                    lora_alpha=2 * lora_r,
                    lora_dropout=0.05,
                    task_type="CAUSAL_LM",
                    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
                ),
            )
            meta["final_train_loss"] = te11.train(model, tok, blocks, steps, bs, ga, lr, seed, log)
            model = model.merge_and_unload()
            model.gradient_checkpointing_disable()
        meta["train_s"] = time.time() - t0
        torch.cuda.empty_cache()
        model.eval()
        model.config.use_cache = True
        probs = te11.load_jsonl(f"{out_dir}/data/humaneval_B.jsonl")
        assert len(probs) == 82, f"Expected 82 HumanEval-B tasks, got {len(probs)}"
        agg, per, ex = te11.evaluate(model, tok, probs, n_samples, temperature, max_new_tokens, seed, log)
        tmp_path = f"{res_path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "metrics": agg, "per_problem": per, "examples": ex}, f, indent=1)
        os.replace(tmp_path, res_path)
        print(f"[done] {method} seed {seed}: pass@1={agg['pass@1']*100:.2f}% pass@10={agg['pass@10']*100:.2f}% train_s={meta['train_s']:.0f}s", file=log, flush=True)


def query_free_gpus_once(allowed_gpus: List[int], min_free_mib: int) -> List[int]:
    r_gpu = subprocess.run(
        ["nvidia-smi", "--query-gpu=index,uuid,memory.free,memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
        capture_output=True,
        text=True,
        check=True,
    )
    r_apps = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid", "--format=csv,noheader"],
        capture_output=True,
        text=True,
        check=True,
    )
    busy_uuids = {line.strip() for line in r_apps.stdout.strip().splitlines() if line.strip()}
    avail = []
    for line in r_gpu.stdout.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        idx, uuid, free_m, used_m, util_g = int(parts[0]), parts[1], int(parts[2]), int(parts[3]), int(parts[4])
        if idx in allowed_gpus and uuid not in busy_uuids and free_m >= min_free_mib and used_m < 500 and util_g == 0:
            avail.append(idx)
    return avail


def query_free_gpus(allowed_gpus: List[int], min_free_mib: int, confirm_gap_s: int = 45) -> List[int]:
    """Require a candidate GPU to have 0 compute processes, <500 MiB used, >=min_free_mib free, and 0%
    utilization across two checks `confirm_gap_s` apart so sibling queue transitions are never raced."""
    first = query_free_gpus_once(allowed_gpus, min_free_mib)
    if not first:
        return []
    time.sleep(confirm_gap_s)
    second = set(query_free_gpus_once(allowed_gpus, min_free_mib))
    return [g for g in first if g in second]


def orchestrate(out_dir: str, model_path: str, allowed_gpus: List[int], min_free_mib: int) -> None:
    cells: List[Tuple[str, int]] = [(m, s) for m in ARMS for s in SEEDS]
    pending = [c for c in cells if not os.path.exists(f"{out_dir}/runs/{c[0]}_seed{c[1]}/result.json")]
    running: Dict[int, Tuple[Tuple[str, int], subprocess.Popen, float]] = {}
    tries: Dict[Tuple[str, int], int] = {c: 0 for c in cells}
    status_file = f"{out_dir}/STATUS_PARTB.txt"

    def log_status(msg: str) -> None:
        line = f"{time.strftime('%m-%d-%Y %H:%M:%S %Z')} {msg}"
        print(line, flush=True)
        with open(status_file, "a", encoding="utf-8") as sf:
            sf.write(line + "\n")

    log_status(f"START orchestrate: pending={len(pending)}/{len(cells)} allowed_gpus={allowed_gpus}")
    script_path = os.path.abspath(__file__)

    while pending or running:
        for g, (cell, proc, t_start) in list(running.items()):
            rc = proc.poll()
            if rc is not None:
                del running[g]
                ok = os.path.exists(f"{out_dir}/runs/{cell[0]}_seed{cell[1]}/result.json")
                dt = time.time() - t_start
                if ok:
                    res = json.load(open(f"{out_dir}/runs/{cell[0]}_seed{cell[1]}/result.json", encoding="utf-8"))
                    p1 = res["metrics"]["pass@1"] * 100.0
                    log_status(f"DONE {cell[0]}_seed{cell[1]} on GPU {g} in {dt:.0f}s: pass@1={p1:.2f}%")
                else:
                    log_status(f"FAIL {cell[0]}_seed{cell[1]} on GPU {g} rc={rc} after {dt:.0f}s (try {tries[cell]})")
                    if tries[cell] < 2:
                        pending.append(cell)

        if pending:
            free_gpus = [g for g in query_free_gpus(allowed_gpus, min_free_mib) if g not in running]
            for g in free_gpus:
                if not pending:
                    break
                cell = pending.pop(0)
                tries[cell] += 1
                env = dict(
                    os.environ,
                    CUDA_VISIBLE_DEVICES=str(g),
                    PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True",
                    TOKENIZERS_PARALLELISM="false",
                )
                cmd = [
                    sys.executable,
                    script_path,
                    "--worker_cell",
                    "--out_dir",
                    out_dir,
                    "--model_path",
                    model_path,
                    "--method",
                    cell[0],
                    "--seed",
                    str(cell[1]),
                ]
                os.makedirs(f"{out_dir}/runs/{cell[0]}_seed{cell[1]}", exist_ok=True)
                err_f = open(f"{out_dir}/runs/{cell[0]}_seed{cell[1]}/worker_stderr.log", "a", encoding="utf-8")
                proc = subprocess.Popen(cmd, env=env, stdout=err_f, stderr=subprocess.STDOUT)
                running[g] = (cell, proc, time.time())
                log_status(f"LAUNCH {cell[0]}_seed{cell[1]} on GPU {g} (try {tries[cell]}, pid={proc.pid}, rem_pending={len(pending)})")
                time.sleep(2)

        if pending or running:
            time.sleep(15)

    done_cnt = sum(int(os.path.exists(f"{out_dir}/runs/{m}_seed{s}/result.json")) for m, s in cells)
    log_status(f"FINISHED orchestrate: {done_cnt}/{len(cells)} cells complete")
    if done_cnt != len(cells):
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker_cell", action="store_true")
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--model_path", required=True)
    ap.add_argument("--method", default="")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--gpus", default="1,2,3,4,5,6,7,8,9")
    ap.add_argument("--min_free_mib", type=int, default=14500)
    args = ap.parse_args()

    if args.worker_cell:
        run_single_cell(args.out_dir, args.model_path, args.method, args.seed)
    else:
        allowed = [int(x) for x in args.gpus.split(",") if x.strip()]
        assert 0 not in allowed, "GPU 0 must remain untouched for sibling job protection!"
        orchestrate(args.out_dir, args.model_path, allowed, args.min_free_mib)


if __name__ == "__main__":
    main()
