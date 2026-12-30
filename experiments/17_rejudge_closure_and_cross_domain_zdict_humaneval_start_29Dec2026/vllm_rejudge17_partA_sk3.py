#!/usr/bin/env python3
"""Experiment 17 (Part A — Native vLLM 0.34.0 Re-Judge on skampere3 when 1 B200 is empty):
Uses the exact same vLLM engine, bfloat16 weights, chat template (enable_thinking=False), and
temperature=0.0 decoding as Experiments 13 & 15, with max_tokens increased 4x from 512 to 2048,
logging exact prompt_token_ids length, output token_ids length, finish_reason, and parsed verdict
for all 120 parity controls + 434 unparsed items into a separate versioned cache.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from typing import Dict

VERDICT_RE = re.compile(r"VERDICT:\s*\**\s*(FAITHFUL|UNFAITHFUL)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--model_path",
        default="/lfs/skampere3/0/brando9/hf_cache/hub/models--Qwen--Qwen3.6-27B/snapshots/6a9e13bd6fc8f0983b9b99948120bc37f49c13e9",
    )
    ap.add_argument("--items_jsonl", required=True)
    ap.add_argument("--out_jsonl", required=True)
    ap.add_argument("--max_tokens", type=int, default=2048)
    ap.add_argument("--gpu_mem", type=float, default=0.55)
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out_jsonl)), exist_ok=True)
    done: Dict[str, dict] = {}
    if os.path.exists(args.out_jsonl):
        for line in open(args.out_jsonl, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                done[r["key"]] = r

    items = [json.loads(line) for line in open(args.items_jsonl, encoding="utf-8") if line.strip()]
    todo = [it for it in items if it["key"] not in done]
    print(f"[vllm_rejudge17] total={len(items)} done={len(done)} todo={len(todo)}", flush=True)
    if not todo:
        return

    from vllm import LLM, SamplingParams

    t0 = time.time()
    llm = LLM(
        model=args.model_path,
        dtype="bfloat16",
        tensor_parallel_size=1,
        max_model_len=4096,
        max_num_seqs=128,
        gpu_memory_utilization=args.gpu_mem,
        seed=0,
    )
    tok = llm.get_tokenizer()

    def build_prompt(content: str) -> str:
        msg = [{"role": "user", "content": content}]
        try:
            return tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        except TypeError:
            return tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    prompts = [build_prompt(it["user_content"]) for it in todo]
    sp = SamplingParams(temperature=0.0, max_tokens=args.max_tokens)
    gt0 = time.time()
    outs = llm.generate(prompts, sp)
    wall = time.time() - gt0

    with open(args.out_jsonl, "a", encoding="utf-8") as out_f:
        for it, o in zip(todo, outs):
            comp = o.outputs[0]
            txt = comp.text
            out_tok_len = len(comp.token_ids)
            in_tok_len = len(o.prompt_token_ids) if o.prompt_token_ids is not None else 0
            finish_reason = str(comp.finish_reason or "unknown")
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
                "input_tokens": int(in_tok_len),
                "output_tokens": int(out_tok_len),
                "exceeded_512_tokens": bool(out_tok_len > 512),
                "finish_reason": finish_reason,
                "parsed": parsed,
                "faithful": faithful_first,
                "faithful_last_match": faithful_last,
                "verdict_match_count": len(all_matches),
                "reply": txt[-600:],
                "engine": "vllm_bf16_same_as_exp13_15",
            }
            out_f.write(json.dumps(rec) + "\n")
            done[it["key"]] = rec

    par = [r for r in done.values() if r["role"] == "parity_120"]
    unp = [r for r in done.values() if r["role"] == "unparsed_434"]
    agree = sum(int(r["parsed"] and r["faithful"] == r["orig_faithful"]) for r in par)
    res_cnt = sum(int(r["parsed"]) for r in unp)
    gt512 = sum(int(r["exceeded_512_tokens"]) for r in unp)
    print(
        f"[vllm_rejudge17] DONE in {wall:.1f}s (total {time.time()-t0:.1f}s): parity={agree}/{len(par)}, resolved={res_cnt}/{len(unp)}, gt512={gt512}/{len(unp)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
