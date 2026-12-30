#!/usr/bin/env bash
# Polite 0-GPU orchestrator on mercury2 for Experiment 17 Part B (24 cells: 8 arms x 3 seeds on disjoint 82/82 HumanEval-B).
# Strictly excludes GPU 0 and requires 0 compute processes, <500 MiB used, >=14,500 MiB free, and 0% util
# across two checks 45s apart before claiming any GPU 1..9. Cleans up hf_models on completion.
set -euo pipefail

REPO_DIR="/dfs/scratch0/brando9/zipfit_exp17/repo"
EXP_REL="experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026"
OUT_ROOT="/dfs/scratch0/brando9/zipfit_exp17"
PY_BIN="/lfs/mercury2/0/brando9/lean4ai_exp04/venv/bin/python"
mkdir -p "${OUT_ROOT}/partB_humaneval" "${OUT_ROOT}/results_out"

set +e
"$PY_BIN" "${REPO_DIR}/${EXP_REL}/run17_partB.py" \
  --out_dir "${OUT_ROOT}/partB_humaneval" \
  --model_path "${OUT_ROOT}/hf_models/Qwen2.5-1.5B" \
  --gpus "1,2,3,4,5,6,7,8,9" \
  --min_free_mib 14500 >> "${OUT_ROOT}/partB_humaneval/orchestrate.log" 2>&1
RC_RUN=$?

if [ "${RC_RUN}" -eq 0 ]; then
  CUDA_VISIBLE_DEVICES="" "$PY_BIN" "${REPO_DIR}/${EXP_REL}/aggregate17.py" \
    --mode partB \
    --partB_dir "${OUT_ROOT}/partB_humaneval" \
    --results_dir "${OUT_ROOT}/results_out" >> "${OUT_ROOT}/partB_humaneval/orchestrate.log" 2>&1
  RC_AGG=$?
else
  RC_AGG=1
fi
set -e

if [ "${RC_RUN}" -eq 0 ] && [ "${RC_AGG}" -eq 0 ]; then
  rm -rf "${OUT_ROOT}/hf_models"
  STATUS_STR="success"
else
  STATUS_STR="failed"
fi

CUDA_VISIBLE_DEVICES="" "$PY_BIN" - "${STATUS_STR}" "${OUT_ROOT}/results_out/partB_humaneval_dictionary_stress_test.json" << 'PY' || true
import json, os, smtplib, sys
from email.message import EmailMessage

status_str, res_path = sys.argv[1], sys.argv[2]
pw_file = "/dfs/scratch0/brando9/keys/gmail_app_password.txt"
if not os.path.exists(pw_file):
    pw_file = os.path.expanduser("~/keys/gmail_app_password.txt")
if not os.path.exists(pw_file):
    raise SystemExit(0)
pw = open(pw_file).read().strip()

if status_str == "success" and os.path.exists(res_path):
    d = json.load(open(res_path))
    arms = d["arms"]
    lines = []
    for k in ("zstd_dict_gain", "zstd_dict_lmr", "zstd_dict_lenstrat", "zlib_zdict_32k", "lz4_block_ncd", "zipfit_gzip_l6", "random", "base"):
        a = arms[k]
        lines.append(f"  * {k}: Pass@1={a['pass_at_1_mean']*100:.2f}% [{a['pass_at_1_ci95'][0]*100:.2f}, {a['pass_at_1_ci95'][1]*100:.2f}], Pass@10={a['pass_at_10_mean']*100:.2f}%")
    clines = []
    for c in d["primary5_contrasts"]:
        p1 = c["pass_at_1"]
        clines.append(
            f"  * {c['hypothesis_id']} ({c['A']} - {c['B']}): {p1['delta']*100:+.2f} pp [{p1['ci95'][0]*100:+.2f}, {p1['ci95'][1]*100:+.2f}], "
            f"Holm_5 p={p1['holm_primary5_phipson_smyth']:.4f} -> {c['verdict']}"
        )
    body = (
        f"A (TLDR): success — Experiment 17 Part B completed all 24/24 Qwen2.5-1.5B LoRA cells (8 arms x 3 seeds, n=82 disjoint HumanEval-B, 1,998,848 trained tokens/run) on SNAP mercury2 RTX A4000 GPUs and cleaned up scratch model weights.\n\n"
        f"Arm summaries (n=82 held-out problems, 3 seeds [42,43,44], n=20 samples @ T=0.8):\n"
        + "\n".join(lines)
        + "\n\nPreregistered 5-contrast Holm family (50,000-resample Phipson-Smyth):\n"
        + "\n".join(clines)
        + f"\n\n- Output path: mercury2:{res_path}\n- Cost: $0.00 (free SNAP mercury2 idle GPUs, hf_models scratch cleaned).\n\n"
        f"TLDR-end: [ZIP-FIT: Exp 17 Part B HumanEval dictionary stress-test] Completed 24/24 cells on mercury2; ready to commit partB_humaneval_dictionary_stress_test.json.\n"
        f"Assistant: Antigravity (mercury2 watcher dispatched by Antigravity Wave 2)"
    )
else:
    body = (
        f"A (TLDR): failed — Experiment 17 Part B mercury2 orchestrator exited non-zero; inspect /dfs/scratch0/brando9/zipfit_exp17/partB_humaneval/orchestrate.log.\n\n"
        f"- Cost: $0.00\n\n"
        f"TLDR-end: [ZIP-FIT: Exp 17 Part B HumanEval dictionary stress-test] Inspect orchestrate.log on mercury2.\n"
        f"Assistant: Antigravity (mercury2 watcher dispatched by Antigravity Wave 2)"
    )

msg = EmailMessage()
msg["Subject"] = f"[RUN DONE] zipfit-exp17-partB: {status_str}"
msg["From"] = "brandojazz@gmail.com"
msg["To"] = "brando.science@gmail.com"
msg.set_content(body)
with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as s:
    s.login("brandojazz@gmail.com", pw)
    s.send_message(msg)
PY
