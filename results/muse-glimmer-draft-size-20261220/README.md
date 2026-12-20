# Muse Glimmer 1.5: DFlash draft size vs stories and code (2026-12-20)

Setup: `glimmer15-a4500-dflash-lenient3-guard-q8-300k` (A4500, DFlash 15 drafts, q8 cache, 300K), only
`--spec-draft-n-max` changed (loaded through the Launcher with the preset's own parameters). Temperature 1.0
(preset default), thinking on, up to 900 tokens. Story = "hi, write a story" (3 runs); story + 13K prompt = the
same after ~13K tokens of plain project notes as system prompt, like OpenCode's (2 runs); code = a CSV-averaging
function (1 run). Writing speed from llama-server timings; "kept" = accepted / drafted tokens.

| Drafts | Story | Story + 13K prompt | Code |
|---|---|---|---|
| **15 (preset)** | 61.1 tok/s (17% kept) | 52.1 tok/s (15%) | **100.2 tok/s** (33%) |
| 8 | 63.4 tok/s (32%) | **58.7 tok/s** (31%) | 97.8 tok/s (58%) |
| 6 | **65.2 tok/s** (40%) | 55.8 tok/s (34%) | 93.1 tok/s (64%) |
| 4 | 59.3 tok/s (50%) | 55.7 tok/s (50%) | 80.3 tok/s (79%) |

Fewer drafts are kept more often but each is shorter: free prose stays at ~55-65 tok/s whatever the draft size,
while code falls from 100 to 80 tok/s. The preset keeps 15.

Also measured (same setup, single runs): code and reasoning hold 98-111 tok/s from 1.8K to 11.6K-token prompts;
a puzzle with long thinking 115.5 tok/s; tool definitions in the request 72.9 vs 98-112 tok/s without.
An OpenCode story request (13.7K-token prompt) measured 33.0 tok/s with 7% of drafts kept.
Per-request `speculative.n_max` is ignored by this build (draft counts stayed at 15 per step).

Script: `drafttest.py` (needs the Launcher service on 7860 and the model on 8900).

## Fix: tools in the request turned off lenient acceptance (OpenCode 33 -> 55 tok/s)

OpenCode sends tool definitions with every request, so the server sets up a lazy tool-call grammar. The lenient
acceptance skipped every request with a grammar, also while the lazy grammar still waits for its trigger (plain
text), so the drafts were checked exactly: 7% kept. Patch `kernel/patches/llama-79513e8-lenient-lazy-grammar.patch`
(new `llama_sampler_grammar_is_waiting()`): lenient stays on until a tool call starts, then exact acceptance.
Same 13K-token system prompt, "hi, write a story", 900 tokens, 9 OpenCode-like tools:

| Request | Before | After |
|---|---|---|
| story, no tools | 61.8 / 55.7 tok/s (19% / 17% kept) | 54.0 / 53.1 tok/s (16% / 15%) |
| **story + tools** | **33.2 / 34.8 tok/s (7% / 8%)** | **55.2 / 54.3 tok/s (16% / 16%)** |
| code + tools | 72.9 tok/s (earlier, shorter prompt) | 97.3 tok/s (34%) |
| tool calls (5 different asks) | - | 5/5 valid JSON, 116-165 tok/s |
