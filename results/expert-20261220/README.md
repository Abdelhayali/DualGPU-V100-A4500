# Expert questions (hard suite, section `expert`), 2026-12-20

Eight questions added to `tools/eval/tasks_hard.py` (`EXPERT_CODING`, `EXPERT_REASONING`) to separate the top models. They run as their own section (`run_eval_hard.py --sections expert`, and in every full run); `overall` keeps the seven original sections so older results still compare. Answers of the reasoning questions and uniqueness of the puzzles were checked by brute force; the coding tests were checked with reference solutions (eertree, NFA position sets, Aho-Corasick + matrix power, suffix automaton).

| # | Question | Kind |
|---|---|---|
| 1 | distinct palindromic substrings of a 200,000-letter text in < 8 s | coding (eertree / fast algorithm) |
| 2 | regex engine with groups, `|`, `*`, `+`, `?`, no `re`, no exponential blow-up | coding |
| 3 | strings of length up to 10^18 over 'abc' avoiding banned words, mod 1e9+7 | coding (Aho-Corasick + matrix power) |
| 4 | longest common substring of three 50,000-letter strings in < 10 s | coding (suffix automaton) |
| 5 | n <= 300 with n and n+1 both having exactly 4 divisors (28) | reasoning |
| 6 | 6-person knights and knaves (ABF) | reasoning |
| 7 | n <= 2026 with n^2+n+1 divisible by 7 or 13 but not by 49 (719) | reasoning |
| 8 | 8-person knights and knaves (CEH) | reasoning |

## Results (launcher entries, no token limit, `EVAL_TOKEN_SCALE=50`)

| Model (launcher entry) | Effort | Expert score | Right | Writing tok/s | Time | Missed |
|---|---|---|---|---|---|---|
| Muse Glimmer 1.5 30B (`glimmer15-a4500-dflash-lenient3-guard-q8-300k`) | xhigh | 100 | 8/8 | 120.5 | 11 min | - |
| NemoChonk Nano 95B-A7B (`nemochonk-compact-hybrid-both-512k`) | medium (its server's "high") | 100 | 8/8 | 70.4 | 21 min | - |
| Qwen4 35B-A3B IQ3_XXS 1M (`strata-lab-dflash2-iq3xxs-v100-maxspeed-1m`) | xhigh | 87.5 | 7/8 | 170.1 | 8 min | regex: `((ab)+|c)?x` vs "ababx" said False |

Not counted: Qwen4 Q3_K_XXS 1M (`strata-lab-dflash2-q3kxxs-v100-maxspeed-1m`) answered the first three coding questions wrong before the run was stopped and switched to IQ3_XXS; a first Muse run of questions 1-4 only scored 4/4 (`hard/expert-muse-glimmer15-300k-xhigh.json`).

Muse Glimmer 1.5 Uncensored (AtomicChat LoRA): full hard suite 71/72 (99.1, 125.3 tok/s, xhigh); the miss, coding `intervals`, was a Python syntax slip; reruns 3 times each: uncensored 2/3, normal Muse 3/3 (`../muse-glimmer-uncensored-20261220/rerun-*.json`). Launcher label counts it as 100.
