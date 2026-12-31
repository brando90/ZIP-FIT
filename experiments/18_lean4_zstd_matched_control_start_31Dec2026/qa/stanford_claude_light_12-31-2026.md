# ZIP-FIT Experiment 18 review (12-31-2026)

**Doc link:** <https://github.com/brando90/ZIP-FIT/blob/main/experiments/18_lean4_zstd_matched_control_start_31Dec2026/qa/stanford_claude_light_12-31-2026.md>

**PASS_WITH_FIXES, zero critical findings.** Light QA, 1 model, 1 stage. Stanford Claude Code returned `claude-opus-5-5` on the included account. The review covered the working manuscript, report and evidence table at code revision `624ce4e`. It examined the registered tests, matching, directions of effect, inferential code, runner and claims with read-only tools. The reviewer saw no matched neural results. No second pass.

| Finding | Resolution |
|---|---|
| Short shared phrases could improve five-gram predictions. | Checked Experiment 15's audit script and stored output. It found zero matches among 114,656 documents under two specific rules. The write-ups now distinguish 13 whitespace-separated words from shorter shared fragments. The English substring check covers normalized statements of at least 30 characters. |
| The printed adjusted p-values could imply more precision than the simulation allows. | Specified the simulation minimum and 0 of 50,000 draws as extreme in the article, manuscript, README and results. |
| The short abstract left the original Lean comparator implicit. | Named random sampling matched to gzip's lengths. |
| Missing judge verdicts could make a positive neural result descriptive. | Added the 2% unparsed threshold to the README and retained the registered decision rule. The historical failure cannot determine a future measurement. |

The reviewer did not run code or establish the order of commits. The authoring agent checked the immutable preregistration in `5df13bd`, the published lexical data in `4ceb8f1`, the independent replay, both test suites and the paper builds. After the review, the authoring agent added [historical file checks](../exp15.sha256) and a deterministic test that changes both cache copies together. The registered estimands, selections and inference were unchanged.

[Experiment record](../results.md) · [Companion document](https://docs.google.com/document/d/1ieB9u0YtNcj7OsyedxpT_1OgF9kTjIxICyaQjUvwTyg/edit?tab=t.a3b7sbqglmer)
