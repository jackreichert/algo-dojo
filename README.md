# Algo Dojo

Coding katas for a job search. Each kata has a prompt, a blank `solution.py`, tests, and a walkthrough you open when you want the lesson.

The set follows the category map on [AlgoExpert](https://www.algoexpert.io/questions) and the pattern groups in the [Blind 75](https://neetcode.io/practice/practice/blind75). Prompts and tests here are original. The algorithms are the standard ones those lists use. Nothing in this repo is copied from those sites.

The practice method is the one in [AlgoExpert and Technical Interviews](../../websites/jackreichert.com/content/posts/2023-06-23-algoexpert-and-technical-interviews.md): about half an hour, walk the prompt, compare a slow solution and a better one by time and memory, then code. If you get stuck, take one hint. If you are still stuck, read the walkthrough, close it, and solve the worksheet again. That essay's working number was about 25 problems before the patterns started to show up in real interviews, and about 50 before they felt comfortable. Katas 01–25 are that first pass. Katas 26–33 are the next patterns. Fluency comes from the drill, timed or not, and from solving a kata again on a blank sheet.

## Practice one kata

From this directory:

```bash
uv sync
uv run dojo list
uv run dojo show 01
```

Edit `katas/01-pair-sum/solution.py`. Then:

```bash
uv run dojo test 01
```

A passing test marks the kata solved on this machine. That mark lives in `.dojo/`, which git ignores.

When the tests pass, or when you want the lesson anyway:

```bash
# read katas/01-pair-sum/walkthrough.md
uv run dojo next
```

`reference.py` is the executable copy of the solution in the walkthrough. `uv run dojo check` runs the tests against those references. Leave both closed while you solve.

`solution.py` starts as a copy of `stub.py`. After you solve, `stub.py` stays blank so you can restore it.

## Get sharp

```bash
uv run dojo drill
uv run dojo drill --untimed
uv run dojo drill --pair
uv run dojo drill --pair --untimed
uv run dojo grade
uv run dojo hint 04
uv run dojo hint 04 --all
uv run dojo redo 04
uv run dojo patterns
uv run dojo next --pattern "dynamic programming"
```

`drill` starts a round and prints a four-step talk track. One kata uses that kata's minute budget. `--pair` takes the next two open katas and caps a timed round at 45 minutes. `--untimed` keeps the same round and drops the clock and the budget. `grade` runs the tests. A timed round also reports the clock. An untimed round does not.

`hint` reveals one of three nudges. The walkthrough stays closed. `--all` opens the three nudges. `redo` archives `solution.py` under `.dojo/attempts/` when it differs from the stub, then copies `stub.py` back and closes the hints.

When one kata passes, the command prints the follow-up questions. Answer them out loud. Then open the lesson.

## Catalog

| Id | Kata | Pattern | Level | Minutes |
|---|---|---|---|---|
| 01 | Pair sum | hash map | easy | 15 |
| 02 | Unique window | sliding window | medium | 25 |
| 03 | Merge blocks | intervals | medium | 20 |
| 04 | Warmer span | monotonic stack | medium | 25 |
| 05 | Rotated search | binary search | medium | 25 |
| 06 | Common lead | binary tree | medium | 25 |
| 07 | Open wings | grid graph | medium | 25 |
| 08 | Rollout order | topological sort | medium | 30 |
| 09 | Frequent alerts | heap / top-k | medium | 25 |
| 10 | Recent cache | design / LRU | medium | 35 |
| 11 | Relay cycle | linked list | easy | 20 |
| 12 | Minimum rooms | sweep / heap | medium | 25 |
| 13 | Subsequence | two pointers | easy | 15 |
| 14 | Squared sorted | two pointers | easy | 15 |
| 15 | Fewest coins | dynamic programming | medium | 30 |
| 16 | Quiet sum | dynamic programming | medium | 25 |
| 17 | Best stretch | dynamic programming | medium | 20 |
| 18 | Bracket match | stack | easy | 15 |
| 19 | Reverse relay | linked list | easy | 20 |
| 20 | Closest value | binary search tree | easy | 20 |
| 21 | Grouped labels | hash map | medium | 25 |
| 22 | Plain search | binary search | easy | 15 |
| 23 | Products aside | arrays | medium | 25 |
| 24 | Unmakeable change | greedy | easy | 20 |
| 25 | First unique | hash map | easy | 15 |
| 26 | Three sum | two pointers | medium | 30 |
| 27 | Phrase palindrome | two pointers | easy | 15 |
| 28 | Merge relays | linked list | easy | 20 |
| 29 | Minimum stack | design / stack | medium | 25 |
| 30 | Power set | backtracking | medium | 30 |
| 31 | Grid distance | graph bfs | medium | 25 |
| 32 | Prefix tree | trie | medium | 30 |
| 33 | Kth largest | heap / top-k | medium | 20 |

Kata 11 is the short one. The walkthrough also covers the usual follow-up: where the cycle starts. Katas 13–25 fill the categories the first pass skipped. Katas 26–33 add the triplet scan, a phrase palindrome, a list merge, a minimum stack, subsets, a shortest grid walk, a prefix tree, and a size-k heap.

Say the slow version, then the cost, then the better version, before you write code. `uv run dojo drill --pair` is the 45-minute shape.

## Commands

```bash
uv run dojo list          # catalog and which katas you have solved here
uv run dojo next          # first kata not marked solved
uv run dojo show 04       # print the prompt
uv run dojo test 04       # pytest against your solution.py
uv run dojo test          # every worksheet, including the ones you have not started
uv run dojo check         # prove the reference solutions still pass
uv run dojo drill         # start a timed round
uv run dojo drill --untimed
uv run dojo grade         # test that round
uv run pytest             # layout checks only; stubs stay blank
```

## Layout

```text
katas/04-warmer-span/
  prompt.md         # the question
  solution.py       # you edit this
  stub.py           # the blank sheet, used by `dojo redo`
  hints.md          # three nudges, opened by `dojo hint`
  test_kata.py      # behavior tests
  walkthrough.md    # lesson, after you solve
  reference.py      # same solution, used by `dojo check`
  meta.json
```

Tests load `solution.py` unless `DOJO_REFERENCE=1`, in which case they load `reference.py`. The check command sets that for you.

## Requirements

Python 3.11 or newer. This repo pins 3.13 in `.python-version`. `uv sync` installs pytest and the `dojo` command.
