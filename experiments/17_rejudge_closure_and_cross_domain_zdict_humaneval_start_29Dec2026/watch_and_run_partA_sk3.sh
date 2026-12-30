#!/usr/bin/env bash
# Polite 0-GPU watcher on skampere3 for Experiment 17 Part A (554 Qwen3.6-27B items at max_tokens=2048).
# Never touches any non-empty GPU: requires 0 compute processes, <500 MiB used, and 0% utilization
# on the same B200 GPU across two consecutive checks 45s apart before running (~2.5 min total GPU time).
set -euo pipefail

REPO_DIR="/dfs/scratch0/brando9/zipfit_exp17/repo"
EXP_REL="experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026"
OUT_ROOT="/dfs/scratch0/brando9/zipfit_exp17"
PY_BIN="/lfs/skampere3/0/brando9/zipfit_exp12/venv/bin/python"
STATUS_FILE="${OUT_ROOT}/partA_rejudge/STATUS_PARTA_SK3.txt"
mkdir -p "${OUT_ROOT}/partA_rejudge" "${OUT_ROOT}/results_out"

log_msg() {
  echo "$(date '+%m-%d-%Y %H:%M:%S %Z') $*" | tee -a "${STATUS_FILE}"
}

find_empty_gpu_once() {
  "$PY_BIN" - << 'PY'
import subprocess
r_gpu = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=index,uuid,memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
    text=True,
)
r_apps = subprocess.check_output(
    ["nvidia-smi", "--query-compute-apps=gpu_uuid", "--format=csv,noheader"],
    text=True,
)
busy = {l.strip() for l in r_apps.splitlines() if l.strip()}
for line in r_gpu.splitlines():
    parts = [p.strip() for p in line.split(",")]
    if len(parts) == 4:
        idx, uuid, used_m, util_g = int(parts[0]), parts[1], int(parts[2]), int(parts[3])
        if uuid not in busy and used_m < 500 and util_g == 0:
            print(idx)
            raise SystemExit(0)
PY
}

if [ -f "${OUT_ROOT}/results_out/partA_rejudge_closure.json" ]; then
  log_msg "Part A already complete at ${OUT_ROOT}/results_out/partA_rejudge_closure.json"
  exit 0
fi

log_msg "START skampere3 polite 0-GPU watcher for Exp 17 Part A (554 items, Qwen3.6-27B max_tokens=2048)"
FREE_GPU=""
while [ -z "${FREE_GPU}" ]; do
  CAND1="$(find_empty_gpu_once || true)"
  if [ -n "${CAND1}" ]; then
    sleep 45
    CAND2="$(find_empty_gpu_once || true)"
    if [ "${CAND1}" = "${CAND2}" ] && [ -n "${CAND2}" ]; then
      FREE_GPU="${CAND2}"
      break
    fi
  fi
  sleep 90
done

log_msg "CLAIMED verified empty skampere3 B200 GPU ${FREE_GPU}; launching vllm_rejudge17_partA_sk3.py"
export CUDA_VISIBLE_DEVICES="${FREE_GPU}"
export TOKENIZERS_PARALLELISM="false"

set +e
"$PY_BIN" "${REPO_DIR}/${EXP_REL}/vllm_rejudge17_partA_sk3.py" \
  --items_jsonl "${OUT_ROOT}/partA_rejudge/items_to_judge_554.jsonl" \
  --out_jsonl "${OUT_ROOT}/partA_rejudge/rejudge_554_outputs.jsonl" \
  --max_tokens 2048 >> "${OUT_ROOT}/partA_rejudge/vllm_run.log" 2>&1
RC_RUN=$?

if [ "${RC_RUN}" -eq 0 ]; then
  CUDA_VISIBLE_DEVICES="" "$PY_BIN" "${REPO_DIR}/${EXP_REL}/aggregate17.py" \
    --mode partA \
    --partA_index "${OUT_ROOT}/partA_rejudge/exp13_15_judge_index.json" \
    --partA_rejudge_jsonl "${OUT_ROOT}/partA_rejudge/rejudge_554_outputs.jsonl" \
    --results_dir "${OUT_ROOT}/results_out" >> "${OUT_ROOT}/partA_rejudge/vllm_run.log" 2>&1
  RC_AGG=$?
else
  RC_AGG=1
fi
set -e

if [ "${RC_RUN}" -eq 0 ] && [ "${RC_AGG}" -eq 0 ]; then
  log_msg "SUCCESS Exp 17 Part A finished and released GPU ${FREE_GPU}"
  STATUS_STR="success"
else
  log_msg "FAILED Exp 17 Part A (rc_run=${RC_RUN}, rc_agg=${RC_AGG}); released GPU ${FREE_GPU}"
  STATUS_STR="failed"
fi

CUDA_VISIBLE_DEVICES="" "$PY_BIN" - "${STATUS_STR}" "${OUT_ROOT}/results_out/partA_rejudge_closure.json" << 'PY' || true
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
    gv = d["gates_and_verdicts"]
    unp = d["unparsed_434_resolution_diagnostics"]
    par = d["cross_engine_parity_120_items"]
    p5 = {(c["A"], c["B"]): c for c in d["primary5_contrasts"]}
    cg = p5[("zstd_dict_gain", "length_matched_random")]["v2_resolved"]
    cl = p5[("zstd_dict_lenstrat", "random")]["v2_resolved"]
    body = (
        f"A (TLDR): success — Experiment 17 Part A resolved {unp['n_now_parsed']}/434 ({unp['pct_now_parsed']:.2f}%) "
        f"previously unparsed Qwen3.6-27B Lean 4 ProofNet# items at max_tokens=2048 "
        f"({unp['n_now_parsed_with_gt_512_tokens']}/434 = {unp['pct_now_parsed_with_gt_512_tokens']:.2f}% had >512 output tokens; "
        f"120/120 parity accuracy={par['accuracy']*100:.2f}%, kappa={par['cohen_kappa']:.4f}).\n\n"
        f"- G17A_parity_120_PASS: {gv['G17A_parity_120_PASS']} | G17A_controls_PASS: {gv['G17A_controls_PASS']}\n"
        f"- H17A-1 truncation mechanism confirmed: {gv['H17A_1_truncation_mechanism_CONFIRMED']} "
        f"(union residual unparsed: {d['post_rejudge_controls_union_11278']['residual_unparsed_count']}/11,278 = "
        f"{d['post_rejudge_controls_union_11278']['residual_unparsed_rate']*100:.2f}%)\n"
        f"- H17A-2 primary contrasts (n=186 ProofNet#-test, 3 seeds, 50,000-resample Phipson-Smyth Holm_5):\n"
        f"  * zstd_dict_gain - length_matched_random: {cg['delta']*100:+.2f} pp [{cg['ci95'][0]*100:+.2f}, {cg['ci95'][1]*100:+.2f}], Holm_5 p={cg['holm_primary5_phipson_smyth']:.5f}\n"
        f"  * zstd_dict_lenstrat - random: {cl['delta']*100:+.2f} pp [{cl['ci95'][0]*100:+.2f}, {cl['ci95'][1]*100:+.2f}], Holm_5 p={cl['holm_primary5_phipson_smyth']:.5f}\n"
        f"- Output path: skampere3:{res_path}\n"
        f"- Cost: $0.00 (1 empty SNAP skampere3 B200 GPU, released immediately).\n\n"
        f"TLDR-end: [ZIP-FIT: Exp 17 Part A re-judge] Completed versioned 554-item Qwen3.6-27B max_tokens=2048 re-judge on skampere3; ready to copy partA_rejudge_closure.json into Git.\n"
        f"Assistant: Antigravity (skampere3 watcher dispatched by Antigravity Wave 2)"
    )
else:
    body = (
        f"A (TLDR): failed — Experiment 17 Part A skampere3 re-judge exited non-zero; inspect /dfs/scratch0/brando9/zipfit_exp17/partA_rejudge/vllm_run.log.\n\n"
        f"- Cost: $0.00\n\n"
        f"TLDR-end: [ZIP-FIT: Exp 17 Part A re-judge] Inspect vllm_run.log on skampere3.\n"
        f"Assistant: Antigravity (skampere3 watcher dispatched by Antigravity Wave 2)"
    )

msg = EmailMessage()
msg["Subject"] = f"[RUN DONE] zipfit-exp17-partA-rejudge: {status_str}"
msg["From"] = "brandojazz@gmail.com"
msg["To"] = "brando.science@gmail.com"
msg.set_content(body)
with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as s:
    s.login("brandojazz@gmail.com", pw)
    s.send_message(msg)
PY
