# Benchmark v3: separating close models

Two item sets, one runner, one scorer. Every item is made by a program from a seed (so it is in no training set) and every
answer is checked by a program. Reasoning is on at effort xhigh and each answer has room for 100,000 tokens, so no answer
is cut off.

## The 20-minute separating benchmark

```powershell
python run.py --port 8900 --label MODEL-NAME --items items20.jsonl --minutes 20
python score.py MODEL-A MODEL-B
python score.py --compare MODEL-A MODEL-B
```

- `--port`: the port of the running server (launcher slot 0 is 8900).
- `--minutes 20`: after 20 minutes no new item is asked. The item in progress is finished, never cut. Loading the model is
  not counted.
- Run it once per model, with a different `--label` each time. Results go to `results/<label>.jsonl`. A stopped run can be
  started again with the same label: finished items are skipped.

**What it asks** (`gen20.py`, 240 items: 8 families x 5 levels x 6):

| Family | Task | What grows with the level |
|---|---|---|
| copy | reorder or rewrite a list of random 4-character codes | 16 to 120 codes |
| chars | reverse, count, shift or delete letters in a random string | 14 to 80 letters |
| state | follow swaps and moves in a row of people | 12 to 100 steps |
| trace | what a Python program prints | 10 to 56 loop steps |
| arith | exact sums, products, long operation chains | up to 45 numbers, 22 digits, 80 steps |
| table | a question over a CSV table | 60 to 420 rows |
| lookup | follow links through records | 6 to 24 hops in 150 to 800 records |
| code | write a function with a tricky rule, 24 hidden tests | 16 different functions |

**Why it can separate models.** With reasoning on, this model class solves ordinary puzzles and arithmetic almost every
time (96.7% in our run of 2026-12-17), so those cannot tell two models apart. A model that is slightly worse per token
fails more often the longer the exact work is, so every family has five lengths, from "passes almost always" to "fails
often". Some levels are in the useful zone for any model.

**The asking order is fixed and mixed**: one item of every family per round, levels 3, 4, 2, 5, 1 in turn. A run that the
clock stops has answered a balanced mix, and two models have answered the same items in the same order.

## Reading the result

`score.py A B` prints one line per model: items answered, score, the 95% interval, answers cut off (0 is the aim), average
tok/s, and the score of each family.

`score.py --compare A B` uses only the items both models answered. It counts the items only A got right and only B got
right, and gives the chance that such a split comes from two equal models (exact sign test):

- p below 0.05: a real difference.
- p above 0.05: this run cannot tell them apart. Their intervals overlap; a longer run (`--minutes 40`) can narrow it.

## Limits

- **Not piloted.** The five levels were set from our earlier runs, not measured on a model. Look at the family scores of the
  first run: a family at 100% or at 0% on every model adds nothing and its levels should be moved in `gen20.py`.
- **How many items fit in 20 minutes is not measured.** At 6 to 15 seconds an item it is 80 to 200 items. With 100 items the
  interval on one score is about 9 points wide each way; the paired test is sharper than that.
- A faster setup answers more items in the same time. The comparison uses the shared items, so speed does not change it.
- It measures exactness and care, not knowledge or taste. A model can be better at writing and worse here.

## The first item set (`gen.py`, `items.jsonl`)

246 easier items in eight families (trace, arith, code, table, logic, format, lookup, tool), three levels. With reasoning
at xhigh the model scored 96.7% on it in 20 minutes for 121 items, so it does not separate close models. Kept for reference.

## Files

`gen20.py` / `items20.jsonl` the 20-minute set · `gen.py` / `items.jsonl` the first set · `run.py` runner and graders ·
`score.py` scores, intervals, paired test · `results/` one file per label (`results/pilots/` our early trial runs).
