# ZIP-FIT Wave 3 review and corrections (12-30-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/17_rejudge_closure_and_cross_domain_zdict_humaneval_start_29Dec2026/qa/stanford_claude_light_12-30-2026.md>

**Light QA, 1 model, 1 stage.** Stanford Claude Opus 5.5 (`claude-opus-5-5`) reviewed the current manuscript and experiment sources in read-only mode. The review covered the 120-item agreement checkpoint. It did not cover the subsequently completed batches of previously unparsed items. Codex handled deterministic testing and the changes below. No second model pass.

**Verdict.** GO with corrections before upload. The reviewer matched the five HumanEval contrasts, the 19/38/25 problem split, the secondary resampling intervals, the agreement table and the Lean 4 missing-verdict counts to the primary artifacts. This was a source review. It did not authorize an upload.

| Finding | Action and evidence |
|---|---|
| Wrong Python encoder in the response and historical assessment | Corrected to `all-MiniLM-L6-v2` after checking [the actual constructor](../../11_tmlr_major_revision_phase1_start_29Nov2026/select_and_diagnose.py#L177) and the frozen design. The 7B Lean 4 study used BGE. |
| The response conflated the leakage and short-document audits | Attributed the 48,600-document reconstruction to Experiment 14 and the 47,072-document pool to Experiment 17 C1. Stratified Zstandard used only 9.91% of the short pool and still lost. |
| The limitations recommended code too broadly and the conclusion paired different controls | Limited the positive evidence to the Lean 4 setting. Named the gzip-matched Lean 4 comparator and the Zstandard-matched Python comparator explicitly. |
| Editorial comments and folder names identified the working project | Removed course comments and repository paths, stripped full-line comments from anonymous manuscript sources and expanded identity checks. Citations to prior publications are retained. |
| A single heap reduction was attributed to two scorers | Reported 28.19× for headerless LZ4 and 24.68× for the raw DEFLATE dictionary. |
| Additional checks | Distinguished the ordinary and length-matched embedding selectors (53.30 vs 56.43 effective targets), standardized the run times to Central time, and made incomplete parsing fail the agreement check explicitly. All 120 actual responses parsed. |

See [results and verification](../results.md) for the replay instructions and limitations.
