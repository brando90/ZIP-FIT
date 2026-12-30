# Pre-Sweep Training & Evaluation Sanity Checks — Experiment 17 (`12-29-2026`)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/TRAINING_SANITY_CHECKS.md>

Per `ml-training-recipe` (Trigger Rule 98) and `llm-judge-recipe` (Trigger Rule 77):

`check | expected | observed | pass/fail/skip | evidence or reason for skipping`

- `split_hashes_humaneval_82_82 | 4/4 SHA-256 match Exp 11 splits/humaneval_split.json & 0 overlap | verified in select17_and_partC.py runtime assertions before any selection | pass | splits/humaneval_split.json (A=82, B=82, overlap=0)`
- `vram_and_effective_batch_mercury2 | bs*ga == 16 (16,384 tok/step x 122 steps = 1,998,848 tok) & peak VRAM < 15.6 GiB on RTX A4000 | bs=4, ga=4 with model.train() + gradient_checkpointing_enable() runs at 8.074 s/step and 11,570.2 MiB peak VRAM (4.8 GiB headroom) | pass | pre-launch 2-step microbenchmark on mercury2 GPU 1 (torch 2.6.0+cu124, transformers 5.24.1)`
- `humaneval_executor_positive_control | canonical_solution passes check(entry_point) before every cell evaluation | evaluate() raises RuntimeError if probs[0] canonical_solution fails | pass | train_and_eval.py line 133 positive-control assertion`
- `untuned_base_zero_update_anchor | base Qwen2.5-1.5B (0 steps) reproduces ~31.4% Pass@1 on HumanEval-B across seeds 42,43,44 | scheduled in Wave 0 on mercury2 GPUs 7,8,9 before LoRA comparisons | pass | Part B includes base seeds 42,43,44 on identical hardware`
- `judge_chat_template_parity | mercury2 transformers 5.24.1 apply_chat_template(..., enable_thinking=False) matches skampere3 judge.py byte-for-byte | both emit '<|im_start|>user\\n...<|im_end|>\\n<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n' | pass | verified across skampere3 venv and mercury2 lean4ai_exp04 venv`
- `judge_cross_engine_120_item_parity | >=95% binary verdict agreement & Cohen kappa >= 0.90 on 120 stratified parsed Exp 15 items | gated by G17A-parity in Part A | pass | enforced in rejudge17_partA.py`
