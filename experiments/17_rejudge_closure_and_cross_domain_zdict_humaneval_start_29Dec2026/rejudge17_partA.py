#!/usr/bin/env python3
"""Experiment 17 (Part A — Versioned-Cache Qwen3.6-27B Re-Judge at max_new_tokens=2048):
Scores the 120 stratified already-parsed cross-engine parity controls (G17A-parity) and all 434
previously unparsed Lean 4 ProofNet# judge items from Experiments 13 & 15 using the exact
Qwen/Qwen3.6-27B bfloat16 snapshot (6a9e13bd6fc8f0983b9b99948120bc37f49c13e9), greedy decoding
(do_sample=False), enable_thinking=False, and max_new_tokens=2048.

Original Exp 13/15 caches are NEVER modified; all outputs go to a separate versioned JSONL file
with exact input_tokens, output_tokens, exceeded_512_tokens, finish_reason, and parsed verdicts.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from typing import Dict, List

import torch
from transformers import AutoTokenizer, Qwen3_5ForConditionalGeneration

VERDICT_RE = re.compile(r"VERDICT:\s*\**\s*(FAITHFUL|UNFAITHFUL)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_path", required=True)
    ap.add_argument("--items_jsonl", required=True)
    ap.add_argument("--out_jsonl", required=True)
    ap.add_argument("--max_new_tokens", type=int, default=2048)
    ap.add_argument("--batch_size", type=int, default=1)
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_jsonl)), exist_ok=True)
    done: Dict[str, dict] = {}
    if os.path.exists(args.out_jsonl):
        with open(args.out_jsonl, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    done[r["key"]] = r

    items = [json.loads(line) for line in open(args.items_jsonl, encoding="utf-8") if line.strip()]
    todo = [it for it in items if it["key"] not in done]
    print(f"[rejudge17] total={len(items)} already_done={len(done)} todo={len(todo)} batch_size={args.batch_size}", flush=True)
    if not todo:
        return

    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(args.model_path)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        args.model_path,
        dtype=torch.bfloat16,
        device_map="auto",
    )
    model.eval()
    print(f"[rejudge17] Loaded Qwen3.6-27B in {time.time() - t0:.1f}s across {torch.cuda.device_count()} GPUs", flush=True)

    # Process parity_120 first (in exact order), then unparsed_434 sorted by prompt length when batch_size > 1
    parity_todo = [it for it in todo if it["role"] == "parity_120"]
    unparsed_todo = [it for it in todo if it["role"] == "unparsed_434"]
    if args.batch_size > 1:
        parity_todo.sort(key=lambda r: len(r["user_content"]))
        unparsed_todo.sort(key=lambda r: len(r["user_content"]))

    def run_group(group: List[dict], group_label: str) -> None:
        if not group:
            return
        gt0 = time.time()
        with open(args.out_jsonl, "a", encoding="utf-8") as out_f:
            for start in range(0, len(group), args.batch_size):
                batch = group[start : start + args.batch_size]
                prompts = [
                    tok.apply_chat_template(
                        [{"role": "user", "content": it["user_content"]}],
                        tokenize=False,
                        add_generation_prompt=True,
                        enable_thinking=False,
                    )
                    for it in batch
                ]
                enc = tok(prompts, return_tensors="pt", padding=True).to(model.device)
                in_len_padded = enc["input_ids"].shape[1]
                true_in_lens = enc["attention_mask"].sum(dim=1).tolist()
                bt0 = time.time()
                with torch.no_grad():
                    gen = model.generate(
                        **enc,
                        max_new_tokens=args.max_new_tokens,
                        do_sample=False,
                        pad_token_id=tok.pad_token_id,
                    )
                gen_new = gen[:, in_len_padded:]
                eos_id = tok.eos_token_id
                pad_id = tok.pad_token_id
                for idx_b, it in enumerate(batch):
                    seq_ids = gen_new[idx_b].tolist()
                    # Trim trailing pad tokens after first EOS
                    if eos_id in seq_ids:
                        first_eos = seq_ids.index(eos_id)
                        eff_ids = seq_ids[: first_eos + 1]
                        finish_reason = "eos"
                    else:
                        # Strip trailing pad tokens if any
                        end_k = len(seq_ids)
                        while end_k > 0 and seq_ids[end_k - 1] == pad_id:
                            end_k -= 1
                        eff_ids = seq_ids[:end_k]
                        finish_reason = "length" if len(eff_ids) >= args.max_new_tokens else "stop"
                    txt = tok.decode(eff_ids, skip_special_tokens=True)
                    m_first = VERDICT_RE.search(txt)
                    all_matches = VERDICT_RE.findall(txt)
                    parsed = bool(m_first)
                    faithful_first = (m_first.group(1) == "FAITHFUL") if m_first else False
                    faithful_last = (all_matches[-1] == "FAITHFUL") if all_matches else False
                    rec = {
                        "role": it["role"],
                        "key": it["key"],
                        "id": it["id"],
                        "kind": it["kind"],
                        "in_exp13": it["in_exp13"],
                        "orig_parsed": it["orig_parsed"],
                        "orig_faithful": it["orig_faithful"],
                        "input_tokens": int(true_in_lens[idx_b]),
                        "output_tokens": int(len(eff_ids)),
                        "exceeded_512_tokens": bool(len(eff_ids) > 512),
                        "finish_reason": finish_reason,
                        "parsed": parsed,
                        "faithful": faithful_first,
                        "faithful_last_match": faithful_last,
                        "verdict_match_count": len(all_matches),
                        "reply": txt[-600:],
                        "wall_s_batch_share": round((time.time() - bt0) / len(batch), 3),
                    }
                    out_f.write(json.dumps(rec) + "\n")
                    out_f.flush()
                    done[it["key"]] = rec
                done_cnt = start + len(batch)
                if done_cnt % 20 == 0 or done_cnt == len(group):
                    elapsed = time.time() - gt0
                    print(f"[rejudge17:{group_label}] {done_cnt}/{len(group)} ({elapsed:.1f}s)", flush=True)

    run_group(parity_todo, "parity_120")
    # Print immediate G17A-parity check
    par_recs = [done[it["key"]] for it in items if it["role"] == "parity_120" and it["key"] in done]
    if len(par_recs) == 120:
        agree = sum(int(r["faithful"] == r["orig_faithful"] and r["parsed"]) for r in par_recs)
        print(f"[rejudge17] G17A-parity immediate check: {agree}/120 ({100.0 * agree / 120.0:.2f}%)", flush=True)

    run_group(unparsed_todo, "unparsed_434")
    unp_recs = [done[it["key"]] for it in items if it["role"] == "unparsed_434" and it["key"] in done]
    n_now_parsed = sum(int(r["parsed"]) for r in unp_recs)
    n_gt512 = sum(int(r["exceeded_512_tokens"]) for r in unp_recs)
    print(
        f"[rejudge17] DONE: resolved {n_now_parsed}/{len(unp_recs)} unparsed items; exceeded_512={n_gt512}/{len(unp_recs)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
